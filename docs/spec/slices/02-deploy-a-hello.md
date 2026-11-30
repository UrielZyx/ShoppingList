# Slice 2: Deploy a "hello"

**Goal:** a merge to `main` reaches the real VM through the real pipeline, and a bad deploy rolls back. The application is still only the health endpoint and one page; what is proven here is the path.

**Relies on:** [#13](https://github.com/UrielZyx/ShoppingList/issues/13) (all of it), [#9](https://github.com/UrielZyx/ShoppingList/issues/9), [#15](https://github.com/UrielZyx/ShoppingList/issues/15), [#22](https://github.com/UrielZyx/ShoppingList/issues/22), [#14](https://github.com/UrielZyx/ShoppingList/issues/14) (shallow health, probe later).

## Scope

1. **Images:** `backend` and `web` (a Caddy image with the built single-page app and the Caddyfile baked in) built **multi-arch (linux/arm64 and linux/amd64)**, pushed to GitHub Container Registry as public images, tagged with the version and the commit SHA, and **deployed by digest**. A scheduled cleanup keeps the last 20 versions but **never removes the running image or the previous one**.
2. **Compose on the VM** (`infra/compose/compose.prod.yml`): `web` (Caddy: TLS, static files with single-page-app fallback, `/api/*` proxied to `backend`, stream responses unbuffered) and `backend`, both `restart: unless-stopped`, with memory limits and log rotation. The Collector is added in slice 7.
3. **Provisioning with OpenTofu** (`infra/tofu/`): VCN with a public subnet and internet gateway, security list, a public IP, the instance (A1.Flex 2 OCPU / 12 GB in the home region's availability domain, Oracle Linux, tagged for lookup by tag), and an AMD micro variant selectable by a variable (the accepted fallback). State in a private Cloudflare R2 bucket (its own bucket and scoped token) with OpenTofu's built-in state encryption; the key is a secret. No secrets are passed into resources.
4. **cloud-init (no secrets at all):** installs Docker and the Compose plugin; creates the deploy user with the **forced-command** public key (the key can run only `deploy.sh`); host firewall; automatic security updates; timezone `Asia/Jerusalem`; container log rotation; a weekly reboot **Saturday about 05:00 Israel time** that shares the deploy lock.
5. **`deploy.sh`** (forced command): receives the environment content over the SSH session's standard input (never as arguments) and writes a root-only (mode 600) env file; takes a lock shared with the reboot; pulls images by digest; `docker compose up -d`; waits for the readiness check; **restores the previous digests automatically if the health check fails**. (Migration steps are added in slice 3, and the pre-migration dump in slice 8.)
6. **Deploy workflow** on merge to `main` (serialized): compute the next version (the latest tag bumped by the highest `release:*` label among pull requests merged since that tag; `none` ignored, and a `none`-only change creates no version and no deploy); build; deploy over SSH; post-deploy smoke test against the live site; **only then** create the git tag `vX.Y.Z` and the GitHub Release (notes from the pull request titles). A failed deploy creates no tag. Plus a manual workflow that redeploys any earlier commit SHA.
7. **Infrastructure workflow:** when a merge changes `infra/`, run `tofu plan`; apply automatically if nothing would be destroyed or replaced; otherwise wait for the owner's approval through a GitHub environment (the owner is the required reviewer). A scheduled daily plan opens one issue if reality drifted from the code. Infra-only changes are labelled `release:none`.
8. **DNS and TLS:** a free DuckDNS subdomain pointing at the VM; Caddy obtains the certificate. The workflow that creates a VM updates DuckDNS itself with the token held in CI; the VM never holds the token.
9. **Secrets in CI** (`production` environment, main only): deploy SSH private key, OCI API key for the provisioning user, R2 token for the state bucket, the state encryption key, DuckDNS token. See the [secrets runbook](../../runbooks/secrets-and-rotation.md).

## Out of scope

Database and migrations (slice 3), backups (slice 8), the recovery workflow (slice 8), observability (slice 7).

## Done when

- A merge with a `release:patch` label builds the images, deploys, and `https://<subdomain>.duckdns.org/api/health` reports the new version within about five minutes; the tag and the GitHub Release exist afterwards.
- A deliberately broken backend (a startup crash) is rolled back automatically to the previous digests, the live site keeps answering, the workflow fails visibly, and **no tag is created**.
- A manual run of the redeploy workflow brings back an earlier SHA.
- Merging an `infra/`-only change plans and applies; a change that would replace the instance stops and waits for approval.
- The daily drift plan opens an issue when a resource is changed by hand in the console (verified once, then reverted).
- The VM contains no secrets except the root-only env file; cloud-init and the OpenTofu state contain none.
- Two merges in quick succession deploy one after the other, not in parallel.
- Weekly reboot timer is installed (checked with `systemctl list-timers`); not waiting for Saturday to verify.
