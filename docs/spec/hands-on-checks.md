# Hands-on checks and manual steps

Things only the owner can do, or that must be verified on first contact with a service. Grouped by the slice that needs them first. Facts were researched from vendor documentation; "verify" means the documentation was silent or ambiguous. Record each result on the ticket named in brackets, and if one fails use the fallback written next to it.

## Before slice 1

- [ ] **GitHub: no payment method** on the account (confirmed on 2026-11-24: none), so Actions, Packages and Codespaces stop at their free allowance. Optionally add a $0 "stop usage" budget as a second layer (verify GitHub accepts $0). [#19]
- [ ] **Copilot off:** stay on Copilot Free, set *Show Copilot* to Disabled, create no ruleset with "Automatically request Copilot code review", leave the automatic-review toggle off. One checklist in `docs/`. [#19]
- [ ] **Repository settings:** ruleset on `main` (pull request required, no force pushes, no deletion, required check `all-green`, squash merge only); secret scanning and push protection on; default workflow permissions read-only; the `production` environment restricted to the `main` branch (and the optional reviewer environment for destructive infrastructure changes, with the owner as required reviewer); Dependabot enabled; CodeQL default setup. [#13, #22]
- [ ] **Install the review apps** (CodeRabbit, Sourcery) on **this repository only**. Check whether either asks for a card, which settings exist (request-only mode, instruction files) and where each processes data. Record the answers. [#19]
- [ ] **Verify NSwag's build integration works with .NET 11** (first task of slice 1); if not, use committed stubs plus a freshness check. [#31]

## Before slice 2

- [ ] **Oracle:** the instance created in the capacity check has no public IP (kept for reference). The provisioning code builds a public subnet and IP; confirm Oracle's public IP allowance for the A1 shape (unconfirmed). Create the dedicated **OCI user and group** limited to one compartment, and its API key. [#13, #15]
- [ ] **DuckDNS:** create the subdomain and keep the token as a `production` secret. [#9]
- [ ] **Cloudflare account** and an **R2 bucket for the OpenTofu state** with its own scoped token. Check whether enabling R2 asks for a payment card (the documentation only says an R2 subscription checkout is required) and read R2's inactivity terms. If R2 needs a card, revisit the destination: Backblaze B2 as primary if it does not need one. [#21]
- [ ] **State encryption key** and the **deploy SSH key pair** (dedicated, separate from the personal `oci_shoppinglist` provisioning key). [#22]
- [ ] **Verify** GitHub Container Registry terms for public images, native arm64 runner availability for public repositories, and Let's Encrypt's duplicate-certificate limit (about five a week, unverified). [#13]
- [ ] **Verify** whether Oracle's "reclaimed" means stopped or deleted (recovery handles both). [#13]

## Before slice 3

- [ ] **Neon:** create the project in Frankfurt; keep the connection string (direct host, not the pooler) as a secret. Look at what limit notifications Neon itself sends. [#3, #14]
- [ ] **Google OAuth client** in a Google Cloud project: redirect URI on the DuckDNS domain, only the `openid email profile` scopes. **Try the Production consent screen first** (a privacy policy and homepage may be required for the DuckDNS domain, unverified); basic scopes in Testing need no test-user list and no 7-day expiry per Google's documentation. Check before the first friend joins. [#7, #10]
- [ ] **Seed list:** the first emails to admit, as a private deployment secret (not in the repository). [#10, #11]
- [ ] **Test OIDC provider spike:** `navikt/mock-oauth2-server`: discovery, PKCE, ID token claims, an arbitrary username in the login form, startup time; fall back to Dex. Record on [#16].

## Before slice 5

- [ ] Nothing manual beyond slice 3. Verify the arm64 runner smoke works and that the self-upgrade download address is stable.

## Before slice 7

- [ ] **New Relic free account:** can it create a **user API key**, define a **webhook destination** with a templated JSON body, and how many dashboards and alert conditions are allowed? Choose the OTLP region (US or EU) and keep the license key and ingest key. If the free plan cannot: dashboards as JSON imported by hand, alerts created in the UI and listed in a doc, Telegram messages through the Worker relay. [#14, #29]
- [ ] **Telegram bot** through BotFather; two channels (urgent, weekly); check whether the bot needs admin rights to post to a channel (unverified). The bot token is a `production` secret. [#14]
- [ ] **Cloudflare Worker:** verify that cron every minute, calling GitHub and New Relic, works on the free plan and whether the free plan needs a payment method. Create the **fine-grained GitHub token** (Actions write, this repository only; renew yearly). [#14, #29]
- [ ] **R2 analytics token** (read only) for the usage job; verify the permission name. **OCI monitoring read** for the usage and recovery user; check the Cloud Agent monitoring plugin is enabled on the instance and whether the Usage API shows Always Free usage. [#29]
- [ ] **Neon monthly check:** compare the console's usage table with the backend's estimates (no API on the Free plan; scraping the console was rejected). [#14]

## Before slice 8

- [ ] **Age key pair:** generate, wrap the private key with a passphrase, store the three copies. [#21, #22]
- [ ] **First restore drill** right after the skeleton works, then a quarterly calendar reminder. [#21]
- [ ] **Controlled VM deletion** test, once, with the owner present. [#13]
- [ ] Verify that GitHub disables scheduled workflows after 60 days without repository activity and whether Dependabot activity counts (the Worker's weekly re-enable makes it moot). [#13, #14]

## Ongoing

- [ ] **Monthly:** log into the Oracle console (30-day idle-account rule), check Neon usage against the estimates, look at the backup bucket. (A reminder message arrives in the weekly Telegram channel.) [#9, #14]
- [ ] **Yearly:** renew the Worker's GitHub token.
- [ ] **Later:** a periodic secrets rotation drill, just to prove the flow works. [#22]
