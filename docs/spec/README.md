# Walking skeleton: build-ready spec

This is the plan an implementer builds from. It holds no new decisions: every decision was made in a ticket on the [map](https://github.com/UrielZyx/ShoppingList/issues/1) and is linked where it is used. If something here disagrees with a ticket, the ticket wins and this file is wrong: fix it.

**The skeleton:** sign in with Google, create and delete a private list from both the web app and the CLI, deployed through CI/CD to the real VM, with traces and a dashboard for application health and free-tier limits.

Vocabulary: [`GLOSSARY.md`](../../GLOSSARY.md). Interface wording, API names and test steps use the glossary terms (List, Item, Purchased, User, Owner, Editor, Comment, Activity).

## Slices, in order

Risk first: the infrastructure surprises (A1 capacity, Google consent screen, the deploy pipeline) appear in slice 2, not after the app is built. Each slice is thin, vertical and demonstrable, and ends with "Done when".

| # | Slice | Proves |
|---|---|---|
| 1 | [Repository and CI](slices/01-repository-and-ci.md) | A pull request runs green end to end; the rules protect `main` |
| 2 | [Deploy a "hello"](slices/02-deploy-a-hello.md) | A merge reaches the real VM and a bad deploy rolls back |
| 3 | [Sign-in](slices/03-sign-in.md) | A seeded person signs in on the live site; a stranger is refused |
| 4 | [Lists API](slices/04-lists-api.md) | Lists work through the API, tested by scenarios in CI |
| 5 | [CLI](slices/05-cli.md) | The same, from a signed-in command line, shipped as release binaries |
| 6 | [Web lists](slices/06-web-lists.md) | The same, from the installable web app, in both text directions |
| 7 | [Observability](slices/07-observability.md) | Traces, dashboards, alerts to Telegram, a one-minute probe |
| 8 | [Backups and recovery](slices/08-backups-and-recovery.md) | Daily encrypted backups, a rehearsed restore, an automatic VM replacement |
| 9 | [Nightly and mutation runs](slices/09-nightly-and-mutation.md) | The full suite and mutation testing run on a schedule |

Also: [hands-on checks and manual steps](hands-on-checks.md) (everything only the owner can do, or that must be verified on first contact with a service), and [what stays fog](fog.md).

Standards that apply to every slice live at the repository root: [`AGENTS.md`](../../AGENTS.md) and [`TESTING.md`](../../TESTING.md), plus the [secrets and rotation runbook](../runbooks/secrets-and-rotation.md).

## Decisions by area

| Area | Ticket |
|---|---|
| Hosting and database providers, budget | [#9](https://github.com/UrielZyx/ShoppingList/issues/9), [#2](https://github.com/UrielZyx/ShoppingList/issues/2) to [#6](https://github.com/UrielZyx/ShoppingList/issues/6), [#15](https://github.com/UrielZyx/ShoppingList/issues/15) |
| Repository layout, CLI language, contract-first | [#12](https://github.com/UrielZyx/ShoppingList/issues/12), [#8](https://github.com/UrielZyx/ShoppingList/issues/8), [#23](https://github.com/UrielZyx/ShoppingList/issues/23), [#24](https://github.com/UrielZyx/ShoppingList/issues/24) |
| Identity and sessions | [#10](https://github.com/UrielZyx/ShoppingList/issues/10), [#7](https://github.com/UrielZyx/ShoppingList/issues/7) |
| List ownership and access | [#11](https://github.com/UrielZyx/ShoppingList/issues/11) (refined in [#31](https://github.com/UrielZyx/ShoppingList/issues/31)) |
| API, backend structure, data, migrations | [#31](https://github.com/UrielZyx/ShoppingList/issues/31), [#30](https://github.com/UrielZyx/ShoppingList/issues/30) |
| Web app | [#32](https://github.com/UrielZyx/ShoppingList/issues/32) |
| Testing | [#16](https://github.com/UrielZyx/ShoppingList/issues/16), [#17](https://github.com/UrielZyx/ShoppingList/issues/17) |
| Code review tools | [#19](https://github.com/UrielZyx/ShoppingList/issues/19), [#18](https://github.com/UrielZyx/ShoppingList/issues/18) |
| Secrets | [#22](https://github.com/UrielZyx/ShoppingList/issues/22) |
| Backups | [#21](https://github.com/UrielZyx/ShoppingList/issues/21), [#20](https://github.com/UrielZyx/ShoppingList/issues/20) |
| CI/CD, deploy, versioning, recovery | [#13](https://github.com/UrielZyx/ShoppingList/issues/13) |
| Observability and free-tier tracking | [#14](https://github.com/UrielZyx/ShoppingList/issues/14), [#29](https://github.com/UrielZyx/ShoppingList/issues/29) |

Research findings are on the `research/*` branches (`docs/research/`).

## Repository layout

```
contract/                OpenAPI 3.0.3 contract (hand-written) and its lint rules
src/backend/             ShoppingList.Api, .Contracts (generated), .Core, .Data
src/client/              ShoppingList.Client (generated C# client; used by the CLI and the end-to-end harness)
src/cli/                 ShoppingList.Cli (C# self-contained single-file binary)
src/web/                 React, TypeScript, Vite single-page app and PWA
tests/e2e/               black-box scenario suite (C#, no application assembly references)
tests/ui/                web UI layer (Playwright, TypeScript)
infra/                   OpenTofu, cloud-init, Compose files, deploy and recovery scripts, dashboards and alerts as code
docs/                    spec, runbooks, handoffs, research
GLOSSARY.md  AGENTS.md  TESTING.md
```

`src/client` is the one addition to the layout of ticket #12 (decided in #31). Unit test projects sit beside the code they test.

## Rules that cut across slices

- **Nothing generated is committed.** `ShoppingList.Contracts`, `ShoppingList.Client` and the TypeScript client are generated from `contract/` at build time. (Fallback if NSwag's build integration fails on .NET 11: commit the generated server stubs and add a freshness check in CI. Decide in slice 1.)
- **Additive only**, for the API and for database migrations. A CI check fails a migration that drops or renames a column or table or narrows a type, unless it carries an explicit marker.
- **Pull requests:** each carries one label `release:major`, `release:minor`, `release:patch` or `release:none`; squash merge; one required check `all-green`; merging is manual by the owner (or on an explicit command). PR workflows never receive secrets and never run `pull_request_target` on PR code.
- **Versions:** one version for backend, web and CLI together, computed on merge from the highest label among pull requests merged since the last tag (`none` ignored); the tag and GitHub Release are created only after a successful deploy and smoke test.
- **Errors:** every 4xx and 5xx is `application/problem+json` with a stable `code` and a `traceId`. A list the caller cannot access is always 404 `not-found`, never 403.
- **No secrets in logs, traces, images or the repository; no email addresses in logs.**

Code snippets in the slices illustrate the step vocabulary; the final method names settle at implementation, as long as they follow the glossary.

## Assumptions I introduced (not decided in a ticket: confirm or change at implementation)

- The CLI prints human-readable output by default and a stable machine-readable form with `--json` (the CLI is meant as a first-class client). 
- `lists delete` takes a list id (names are not unique); `lists` prints ids.
- The numbers marked "first guess" (rate limits, list limits, thresholds) are starting points to tune against real data.
- The skeleton's migration deploy step skips the pre-migration dump until slice 8 delivers the backup tooling; this is tracked as a task in slice 3.
