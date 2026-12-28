# Agent guide

A personal shopping-list app (web app and CLI), built as a walking skeleton first. Read this file first; it points to the rest.

- **Vocabulary:** [`GLOSSARY.md`](GLOSSARY.md). Use its terms in code, API names, interface text and tests (List, Item, Purchased, User, Owner, Editor, Comment, Activity). Never "bought", "checked" or "member" for what the glossary names.
- **How we test:** [`TESTING.md`](TESTING.md). It is the source of truth; the rules below are a summary.
- **The plan:** [`docs/spec/`](docs/spec/README.md) (slices, hands-on checks, what stays fog). Decisions live in the tickets linked from the [map](https://github.com/UrielZyx/ShoppingList/issues/1); if this repository disagrees with a ticket, the ticket wins and the file is wrong.
- **Secrets and rotation:** [`docs/runbooks/secrets-and-rotation.md`](docs/runbooks/secrets-and-rotation.md).

## Layout

`contract/` (OpenAPI 3.0.3, hand-written), `src/backend/` (Api, Contracts, Core, Data), `src/client/`, `src/cli/`, `src/web/`, `tests/e2e/` (black-box scenarios, C#), `tests/ui/` (Playwright), `infra/`, `docs/`. Nothing generated is committed: `ShoppingList.Contracts`, `ShoppingList.Client` and the TypeScript client are produced from `contract/` at build time.

## Testing rules (summary of `TESTING.md`)

- Test **behaviour a person or client can observe**, never implementation.
- Scenarios are written once in plain C# over the glossary step vocabulary and run through the API, CLI and browser drivers; **steps only, no hidden logic** (loops over generated values are fine; computing expectations in a loop is not); no mocks of our own code; fresh unique actors per scenario.
- Do **not** assert a stored database value to prove behaviour; run the operation that depends on it.
- Do **not** write parameterized tests that recompute the expectation with `if`; carry the expected result as data.
- No fixed sleeps: poll for the observable condition with a timeout.
- No skipped test without a link to its tracking issue. No automatic retries.
- Unit tests may mock, but still assert outcomes, not calls.

## Code and API rules

- **Additive only** for the API and for database migrations. Never drop or rename a column, table or response field; a CI check enforces it for migrations.
- Errors are `application/problem+json` with a stable `code` and `traceId`. A list the caller cannot access is **404 `not-found`, never 403**.
- Deletion is **soft** (`deleted_at`) and applied by a global query filter; all access to lists goes through the one access query in `ShoppingList.Data`.
- Users are keyed on (issuer, subject), never on email. No registration is open: people are admitted through the seed.
- **No secrets, tokens, session values or email addresses in logs, traces, images or the repository.** Log the internal user id.
- The web app is ready for Hebrew and right-to-left: all interface text through the i18n library, **logical CSS properties only** (no left or right), `dir="auto"` on user text.
- The backend never relies on frontend-only logic; the CLI and the web app are both first-class clients.

## Pull requests and review

- Each pull request carries exactly **one label**: `release:major`, `release:minor`, `release:patch` or `release:none`. The squash-merge title becomes the release note.
- **Merging to `main` is manual**: by the owner, or on an explicit command. Never merge on your own initiative.
- Pull request workflows never receive secrets and never use `pull_request_target` on PR code. Third-party Actions are pinned by commit SHA and kept to a small reviewed set.
- Automated reviewers (CodeRabbit, Sourcery) are **advisory**, never a required check; only CI blocks a merge. Do not re-trigger them on every push.
- When answering a review comment (from a person or a tool): assess whether it is valid, fix it if it is, and reply on the comment with the prefix **`🤖 Claude:`** so the owner's own replies are never confused with agent replies; then report the decision. Do not resolve threads the owner opened.
- Do not perform agent code reviews unless explicitly asked.

## Working in the tracker

Issues are the plan. Child tickets are sub-issues of the map and use native blocked-by links. In sessions where GraphQL is unavailable, use the GitHub REST API only.
