# Slice 1: Repository and CI

**Goal:** a pull request runs green end to end, and the repository's rules protect `main`. Nothing is deployed yet.

**Relies on:** [#12](https://github.com/UrielZyx/ShoppingList/issues/12) layout, [#31](https://github.com/UrielZyx/ShoppingList/issues/31) structure, [#32](https://github.com/UrielZyx/ShoppingList/issues/32) web stack, [#13](https://github.com/UrielZyx/ShoppingList/issues/13) gate, [#16](https://github.com/UrielZyx/ShoppingList/issues/16) and [#17](https://github.com/UrielZyx/ShoppingList/issues/17) testing, [#19](https://github.com/UrielZyx/ShoppingList/issues/19) review tools, [#22](https://github.com/UrielZyx/ShoppingList/issues/22) secrets.

## Scope

1. **Solution and projects**, empty but building: `ShoppingList.Api`, `.Contracts`, `.Core`, `.Data`, `.Client`, `.Cli`, `tests/e2e`, and a unit test project beside each of Core, Data and Api. Pin the .NET SDK version (`global.json`) and use the latest .NET (net11.0).
2. **Contract:** `contract/openapi.yaml` (OpenAPI 3.0.3) with `GET /api/health` (shallow, no database call) and the shared `application/problem+json` error schema. Spectral ruleset in `contract/`.
3. **Generation at build time:** `ShoppingList.Contracts` generates the abstract controllers and types with NSwag's build integration; `ShoppingList.Client` generates the C# client; `src/web` generates the TypeScript client with hey-api (exact version pinned). **First task: prove NSwag's build step works with .NET 11.** If it does not, switch to committed server stubs plus a CI freshness check, and record the change on [#31](https://github.com/UrielZyx/ShoppingList/issues/31).
4. **Backend:** `ShoppingList.Api` implements `GET /api/health` by inheriting the generated base controller. ASP.NET Core problem details configured as the default error shape.
5. **Web scaffold:** `src/web` with React, TypeScript (strict), Vite, React Router, TanStack Query, Tailwind, an i18n library with English strings (no Hebrew yet), logical CSS properties only, one page that calls `/api/health`. pnpm with lockfile committed, Node version pinned. ESLint (`typescript-eslint` strict, `jsx-a11y`) and Prettier. Vitest with Testing Library and axe.
6. **CLI scaffold:** `shoppinglist --version` prints the version; builds as a self-contained single-file binary for win-x64, linux-x64 and linux-arm64.
7. **CI workflows** (GitHub Actions, standard runners, third-party actions pinned by commit SHA and limited to a small reviewed set: checkout, setup-dotnet, setup-node, pnpm, buildx and login, plus the review and scanning actions below):
   - Path-filtered jobs per component: build, unit tests, lint and format.
   - Contract job: Spectral lint (`DO_NOT_TRACK=1`), oasdiff against the base branch's contract, generation succeeds.
   - Migration check job (script that fails destructive operations in new migrations unless marked); a no-op until slice 3.
   - A PR label check: exactly one `release:*` label.
   - One final `all-green` job that depends on everything relevant and passes when skipped jobs were legitimately skipped. It is the only required status check.
   - Read-only default workflow permissions. No secrets in PR workflows; no `pull_request_target` on PR code.
8. **Repository settings** (owner, see hands-on checks): ruleset on `main` (changes only through a pull request, no force pushes, no deletion, required check `all-green`, squash merge only, no required approval); secret scanning and push protection on; the `production` environment limited to the `main` branch; Dependabot weekly grouped updates for NuGet, npm, GitHub Actions and Docker base images; CodeQL default setup, non-blocking.
9. **Review tools** ([#19](https://github.com/UrielZyx/ShoppingList/issues/19)): CodeRabbit and Sourcery installed on this repository only, request-only where possible; the Copilot-off checklist done; a throwaway **canary** PR with a deliberate anti-pattern test, recording what each tool does and does not catch.
10. `AGENTS.md`, `TESTING.md` and the secrets runbook are already at the paths in the README (separate pull request); the repository's `.gitignore`, `.editorconfig` and a short root `README.md` (how to build and run each part) are added here.

## Out of scope

Deploy, authentication, lists, the CI test stack with Postgres and the test OIDC provider (slice 3), the browser driver (slice 6).

## Done when

- A pull request that touches only `src/web` runs only web jobs plus `all-green`, and `all-green` passes; one that touches `contract/` also runs the contract job.
- A pull request without exactly one `release:*` label fails `all-green` with a clear message.
- A breaking change to the contract (for example removing a response field) fails the contract job.
- `dotnet build` and `pnpm build` produce the backend, the generated clients, the web app and the three CLI binaries; `shoppinglist --version` runs on each OS in CI (Windows, Linux x64, Linux arm64 runners).
- A direct push to `main` and a merge without a green `all-green` are refused by the ruleset (verified once by the owner).
- Secret scanning and push protection are on; the canary PR has been reviewed by both tools and the findings noted on [#19](https://github.com/UrielZyx/ShoppingList/issues/19).
