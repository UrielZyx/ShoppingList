# What stays fog

Not decided, deliberately. Each item says which decisions it will need. None of it blocks the skeleton.

| Item | Needs |
|---|---|
| **Items** (add, check off as Purchased, unpurchase, persistent properties such as brand preference or scheduled unchecking) | Item model; limit per list (500 proposed); live updates (SSE, designed in [#31](https://github.com/UrielZyx/ShoppingList/issues/31)) and the Caddy streaming path it proves |
| **Comments and photos** | Photo storage and image size limits (will come well before any purge policy); upload contract (multipart); the `deleted_at` rule already covers comments and attachments |
| **Sharing and the Editor role** | A `memberships` table (additive), how an Owner names an already-allowed user (probably by email, undecided); ownership transfer. **Invite links are dropped for now** ([#11](https://github.com/UrielZyx/ShoppingList/issues/11)) because the allow-list is the only way in |
| **Live updates** | The `GET /api/events` design is in [#31](https://github.com/UrielZyx/ShoppingList/issues/31); built with the first feature that needs it; hey-api's stream reconnection has an open bug, so the app adds its own reconnect |
| **Offline read-only view** of recent lists | [#28](https://github.com/UrielZyx/ShoppingList/issues/28): must clearly show offline mode; the service worker from slice 6 caches only the shell until then |
| **Hebrew interface** | Wanted in the first iteration after the skeleton; the skeleton is built ready (slice 6). Needs the translation and the Hebrew terms for the glossary vocabulary; the CLI stays English |
| **Push notifications** | Web Push keys (a later secret), a delivery path from the backend; the Telegram channels are for the operator, not for users |
| **Activity history, shopping trips, native apps** | Out of scope for this map |
| **Spend tracking** | Starts when something is paid for; each usage metric is already named so a cost column can be added |
| **Cloudflare in front of the app**, a purchased domain, a fallback on another cloud | Later efforts once the project spends money or wants the lock-in test; Cloudflare's free plan needs a full setup and SSE heartbeats every 15 to 30 seconds ([#5](https://github.com/UrielZyx/ShoppingList/issues/5)) |
| **Splitting the migration role** from the application role | Hardening once real data exists |
| **A purge policy** for soft-deleted rows | Not needed now ([#11](https://github.com/UrielZyx/ShoppingList/issues/11)); image storage will force the question earlier than purging |
| **Second backup vendor** (Backblaze B2), automated restore into production | When the data matters more |
| **A rotation drill** for secrets | After the skeleton works |
| **Code signing** of the CLI binaries | If Windows SmartScreen becomes a real problem |
