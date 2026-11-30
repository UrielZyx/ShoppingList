# Secrets and rotation

Decisions: [#22](https://github.com/UrielZyx/ShoppingList/issues/22), with additions from [#13](https://github.com/UrielZyx/ShoppingList/issues/13) and [#14](https://github.com/UrielZyx/ShoppingList/issues/14). This repository is **public**: nothing sensitive is ever committed.

## Principles

- **No vault.** GitHub environment secrets (the `production` environment, released only to workflows on `main`) are the source of truth for what CI and deploys need.
- Each deploy renders a **root-only (mode 600) env file** on the VM from those secrets, sent over the SSH session's standard input. A rebuilt VM gets everything back on the next deploy. Secrets never go into images, the repository, logs or cloud-init.
- **One credential per job**, scoped as narrowly as the provider allows.
- Everything except the backup private key is **re-created from the provider's console**, so GitHub is the only copy needed.
- Pull request workflows (including forks) get **no secrets**; no `pull_request_target` runs PR code; default workflow permissions are read-only; secret scanning and push protection are on.

## Inventory

| Secret | Used by | Scope and notes | Regenerate at |
|---|---|---|---|
| Neon connection string (application) | VM at runtime, migrations | Owner-level role for the skeleton; direct host. A split migration role is later hardening | Neon console |
| Neon connection string (backup) | Backup job, usage job | **Read-only** role | Neon console |
| Google client secret | VM at runtime | The only sign-in secret; there are no signing keys (sessions are opaque and hashed) | Google Cloud console |
| People to admit (seed emails) | Deploy step | Private deployment configuration, rendered into the env file; never in the repository | You (edit and redeploy) |
| New Relic **license key** | Collector on the VM | Ingest only, not a user key | New Relic |
| New Relic **ingest key** | Daily usage job | Ingest only | New Relic |
| New Relic **user API key** | Infrastructure workflow | Only if the free plan allows defining dashboards and alerts as code | New Relic |
| R2 token (backups) | Backup job | Limited to the one backup bucket | Cloudflare |
| R2 token (state) | Infrastructure workflow | Limited to the OpenTofu state bucket | Cloudflare |
| R2 analytics token | Usage job | Read only | Cloudflare |
| age **public** key | Backup job | Not secret | n/a |
| age **private** key | Nothing automated | **Never in GitHub**; see key custody | Cannot be regenerated |
| OpenTofu state encryption key | Infrastructure workflow | A lost key makes the state unreadable (the infrastructure can be re-imported) | Generate a new one |
| Deploy SSH key | CI | Dedicated; its public half is a forced-command key (it can only run `deploy.sh`) | Generate a new pair |
| OCI API signing key | Provisioning and recovery workflows | Dedicated OCI user and group, policy limited to one compartment (instances, networking, monitoring read) | OCI console |
| DuckDNS token | CI (recovery and provisioning) | The VM never holds it | DuckDNS |
| Telegram bot token | GitHub workflows, alert relay | Posts only where the bot is added | BotFather |
| GitHub fine-grained token for the Worker | Cloudflare Worker | Actions write on this repository only; **renew yearly** | GitHub |
| Web Push keys | later | Not yet | n/a |

Your personal OCI provisioning key (`oci_shoppinglist`) stays on your machine and **never** goes into GitHub.

## The backup private key (the one secret that cannot be regenerated)

Backups are encrypted with age to a **public** key, so the VM and CI can encrypt but never decrypt. The private key is wrapped with a passphrase you remember and kept in **three independent places**: a personal Bitwarden vault (not Chrome's manager, not an employer's), a physical copy at home, and a copy your wife can find. The passphrase is in your head and written down with the paper copy. This note says where the copies are, never what they contain: fill in below.

- Bitwarden: _(item name)_
- Physical copy: _(where)_
- Shared copy: _(where)_

## Rotating a secret

On suspicion, on a leak alert, or when someone leaves your circle (for example a removed friend). Not on a calendar for now; a rotation drill later will prove this flow works.

1. Create the new credential at the provider (link in the table).
2. Update the GitHub `production` secret.
3. Redeploy (or re-run the affected workflow).
4. Revoke the old credential at the provider.
5. Confirm the app and the affected job work.

## If a secret leaks

Order: **revoke, redeploy, then clean history only if it matters.** GitHub's secret scanning and push protection are the first line; a leak alert means revoke first.

## Removing a person

Soft-delete their user row and hard-delete their sessions by hand (SQL); also remove their email from the seed secret (a soft-deleted user is not re-admitted by a redeploy either way). Re-admitting is clearing `deleted_at`.
