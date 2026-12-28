# Slice 8: Backups and recovery

**Goal:** daily encrypted backups with a rehearsed restore, and automatic replacement of a lost VM.

**Relies on:** [#21](https://github.com/UrielZyx/ShoppingList/issues/21), [#20](https://github.com/UrielZyx/ShoppingList/issues/20), [#13](https://github.com/UrielZyx/ShoppingList/issues/13) (recovery), [#22](https://github.com/UrielZyx/ShoppingList/issues/22) (key custody), [#14](https://github.com/UrielZyx/ShoppingList/issues/14) (probe, alerts).

## Scope: backups

1. **Neon read-only role** for the backup job (and the usage job's storage query). The application keeps its owner-level role in the skeleton (splitting the migration role is a later hardening item).
2. **Backup workflow** (GitHub Actions, outside the VM): daily `pg_dump -Fc` from Neon's **direct** (not pooler) host with a client at least as new as the server; **encrypted with age to the public key** before upload; uploaded to Cloudflare R2 with a token scoped to the one bucket; a lifecycle rule expires objects after **30 days**. The job records its duration and dump size for the Neon estimates.
3. **Extra dump before every deploy that runs a migration:** add this step to `deploy.sh`'s caller (slice 3 skipped it). A failed dump stops the deploy.
4. **Weekly freshness check:** fails if the newest object in R2 is older than 36 hours, is not a valid age file addressed to our public key, or has a size outside a sane range. A failed run reports to the urgent channel; backup age and size feed the Operations dashboard.
5. **Key custody (one-time, with the owner):** generate an age key pair; the **private key is never in GitHub**, wrapped with a passphrase the owner remembers and kept in three independent places (a personal Bitwarden vault, a physical copy at home, a copy the owner's wife can find); the passphrase is in the owner's head and written down with the paper copy. A note in `docs/` says where the copies are, never what they contain.
6. **Restore script** (`infra/restore/`), run by the owner on their own machine about quarterly: download the latest dump, decrypt with the wrapped key, restore into a local Postgres container, and check that a known list exists. After a real disaster the same script restores into a fresh Neon project, then the connection-string secret is updated and the app redeployed. **The first drill happens right after the skeleton works**, then a calendar reminder.

## Scope: automatic VM recovery

7. **Recovery workflow** (`ensure-vm`), triggered by the Worker's probe (two failed checks) and by a GitHub 5-minute cron as a second opinion. It runs one fast loop in the same job, polling every 15 to 30 seconds, and asks the OCI API about the instance (found by tag):

   | OCI says | Action |
   |---|---|
   | stopped | start it |
   | definitely deleted (explicit not-found, confirmed twice a few seconds apart) | provision a new one from code: A1 first with capacity retries, then the AMD micro; update DuckDNS and the stored SSH host fingerprint; deploy the latest version |
   | starting, stopping or being created | wait and re-check |
   | running but unhealthy | redeploy the last good version after about 5 minutes of persistent failure |
   | the OCI call itself fails (timeout, authentication, server error) | **unknown: retry, never replace** |

   It records what it did in a GitHub issue (no paging). If it cannot recover (for example no capacity on either shape) it keeps retrying every 15 minutes.
8. **Circuit breaker:** at most **3 replacements in 24 hours**; after that it stops, opens one issue saying why and waits for the owner. A replacement never deletes a VM that is passing its health check. A manual run can override the breaker.
9. **OCI user for recovery:** a dedicated OCI user and group whose policy covers only this one compartment (instances, networking, and monitoring read); its API key is a `production` environment secret.
10. **Expected outage after a reclaim:** roughly 5 to 15 minutes (detection about 2 minutes plus start or provisioning).

## Out of scope

Automated restore into production, a second backup vendor (Backblaze B2 stays an option), a "replace the VM" drill on a schedule (manual only, because on A1 the old VM must be deleted before a new one can exist and capacity is not guaranteed).

## Done when

- A backup lands in R2 every day, encrypted, and the freshness check passes; breaking the schedule (disabling the workflow) is noticed by the weekly check.
- The owner has restored a backup into a local Postgres with the wrapped key and found a known list (the first drill is done and written down).
- A migration deploy takes a pre-migration dump first and stops if it fails.
- **Recovery tests:** stopping the instance in the console brings it back automatically with a note on the recovery issue; a controlled deletion of the instance (done once, with the owner present, accepting the A1 capacity risk, possibly rehearsed first with the AMD micro) results in a new VM, updated DNS and a successful deploy; an OCI API error injected into the lookup (a bad key on a test run) does **not** replace anything.
- The circuit breaker stops a third replacement in a day and opens the issue.
