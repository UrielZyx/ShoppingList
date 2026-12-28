# Slice 3: Sign-in

**Goal:** a person who has been allowed in signs in with Google on the live site; a stranger is refused. Introduces the database, the test stack and the end-to-end harness.

**Relies on:** [#10](https://github.com/UrielZyx/ShoppingList/issues/10) identity (as corrected by the admission change in [#31](https://github.com/UrielZyx/ShoppingList/issues/31)), [#31](https://github.com/UrielZyx/ShoppingList/issues/31) data and API, [#16](https://github.com/UrielZyx/ShoppingList/issues/16) testing, [#22](https://github.com/UrielZyx/ShoppingList/issues/22) secrets, [#13](https://github.com/UrielZyx/ShoppingList/issues/13) migration step.

## Scope

1. **Database:** Neon project in Frankfurt, one owner-level role for the application and migrations in the skeleton (the read-only backup role comes in slice 8). EF Core with Npgsql in `ShoppingList.Data`; snake_case names; a global query filter for `deleted_at`.
2. **First migration (tables only):**
   - `users`: id, `issuer` and `subject` (nullable until first sign-in; unique once set), `email` (the email the person was admitted with; never updated afterwards; a partial unique index applies only to unclaimed rows), display name (follows Google), created at, `deleted_at`.
   - `sessions`: token hash (SHA-256 of 256 random bits), user id, kind (web or cli), created, last used, expires.
   - **No data is inserted by the migration.**
3. **Seed:** a deploy step reads the people to admit from private deployment configuration (a GitHub secret) and creates an unclaimed `users` row for each email **only if no user with that email exists in any state**, including soft-deleted ones. Idempotent. Removing someone later is soft-deleting the user and deleting their sessions by hand; re-admitting is clearing `deleted_at`.
4. **Migration in the deploy:** a one-shot container running the EF **migration bundle** before the new backend starts. Add the destructive-change check (from slice 1) to CI for real now. The pre-migration dump step is added in slice 8; until then the deploy logs that it was skipped.
5. **Sign-in flow (web, backend as the confidential Google client):** `GET /api/auth/login?returnTo=` (relative path only), `GET /api/auth/callback`, `POST /api/auth/logout`, `GET /api/me`. The sign-in rule: a user found by (issuer, subject) is allowed if not deleted; otherwise look for an unclaimed row with the **verified** email and claim it (set issuer and subject); otherwise refuse. Google issuer `https://accounts.google.com`, subject the permanent `sub`; scopes only `openid email profile`; Google tokens are discarded.
6. **Sessions and cookie:** opaque, stored hashed, 90 days sliding with "last used" written at most once an hour, revocable; cookie `__Host-session` (HttpOnly, Secure, SameSite=Lax); every state-changing cookie request must carry `X-Client: web/<version>` or gets 403 `csrf`. Sessions are loaded together with their user, so a deleted user's session stops working immediately.
7. **Limits and protection:** ASP.NET rate limiter (first guess: about 10 requests a second per user, burst 50, tighter on sign-in endpoints); a request body limit of 64 KB.
8. **Readiness:** `GET /api/ready` (deep: touches the database), used by the deploy; `GET /api/health` stays shallow.
9. **Configuration:** typed options validated at startup (fail fast), environment variables only; secrets only through the env file.
10. **CI test stack (Docker Compose):** backend, a real Postgres, and a **test OpenID Connect provider** whose first task is a **spike**: try `navikt/mock-oauth2-server` for discovery, authorization code with PKCE, ID token claims, an arbitrary username in the login form and startup time; fall back to Dex (static users from a generated configuration). The stack seeds a **pool of test emails** (for example `actor-0001@e2e.test` up to `actor-2000@e2e.test`) through the same seed mechanism production uses; no test-only code path exists in the backend.
11. **End-to-end harness (`tests/e2e`, C#, black box):** scenarios are plain C# methods over a step vocabulary (an `Actor` with methods named after the glossary), steps only, every step with an XML `<summary>`. `Actor` talks to an `IDriver`; this slice delivers the **API driver**, which performs the real sign-in by scripting the redirects and posting the provider's login form, and uses the generated `ShoppingList.Client` plus a raw `HttpClient` escape hatch for protocol-level cases. Each scenario's actors are fresh users leased from the pool (never reused within a stack's life; running out fails loudly).
12. **Google OAuth client** and the consent screen: see hands-on checks (Production first, Testing as the fallback).

## Scenarios (acceptance)

```csharp
// Admitted person signs in
var dana = scenario.Actor("Dana");          // leased from the pool, already admitted by the seed
await dana.SignsIn();
await dana.SeesProfile();                   // GET /api/me returns the signed-in user

// Stranger is refused
var mallory = scenario.Stranger("Mallory"); // verified email not in the seed
await mallory.IsRefusedAtSignIn();

// Revoked person is refused (the harness cannot touch the database: the scenario uses an operator hook only available on the test stack)
```

The revoked-person case needs an operator action that the black-box harness cannot perform; cover it with a **unit test of the sign-in rule** in `ShoppingList.Core` (found and deleted: refused; unclaimed with an unverified email: refused; unclaimed with a verified email: claimed) and with a manual check on the live site.

Also covered by protocol-level scenarios (raw `HttpClient`): a cookie request without `X-Client` gets 403 `csrf`; an unauthenticated `GET /api/me` gets 401 `problem+json`; the session cookie is `__Host-session` with HttpOnly, Secure and SameSite=Lax.

## Out of scope

The CLI's sign-in endpoints (slice 5), lists, the web screens (slice 6).

## Done when

- The seeded owner signs in on the live site with Google and `GET /api/me` returns them; an unseeded Google account is refused with a clear problem response.
- Re-running the seed changes nothing; adding an email to the secret and redeploying admits that person; a soft-deleted person is not re-admitted by a redeploy.
- The first migration runs as a one-shot container in the deploy and creates only tables; a PR that adds a destructive migration fails CI.
- The scenarios above pass in CI on the Compose stack, and the test-provider spike result (and any fallback to Dex) is recorded on [#16](https://github.com/UrielZyx/ShoppingList/issues/16).
