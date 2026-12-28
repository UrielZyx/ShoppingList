# Testing

How we test and how tests are reviewed. Tool-neutral: any reviewer, human or automated, can be pointed here. The reasoning lives in the [testing strategy ticket](https://github.com/UrielZyx/ShoppingList/issues/16) and the [scenario format ticket](https://github.com/UrielZyx/ShoppingList/issues/17).

**The one rule:** a test describes behaviour a person or client can observe. It never asserts on how something is implemented.

## Two tiers

### 1. The main suite: scenarios

End-to-end scenarios against a real, running system (the backend in Docker Compose with a real Postgres and a test OpenID Connect provider). Black box: the project `tests/e2e` references no application assemblies and cannot reach the database.

- Written **once**, run through swappable **drivers**: API, CLI and browser. A scenario never knows which driver runs it.
- Written as plain C# methods over a small **step vocabulary**: an `Actor` with methods named after the [glossary](GLOSSARY.md) (`HasList`, `Deletes`, `SeesNoLists`, later `MarksPurchased`, `Sees`). Every step method has an XML `<summary>` so hover documentation works.
- **Steps only, no hidden logic.** A scenario reads as a sequence of steps. It has no `if` that decides what gets checked and no helper logic outside the vocabulary; if you need logic, you are adding a step.
  - **Repetition is allowed when it is the point of the test**, e.g. "create 20 lists with random names". Such a loop may use randomly generated values and keep them in a plain collection to assert against what the product returned.
  - **Not allowed: a loop that computes the expectation.** Do not derive expected results from the loop index or re-implement the product's logic to predict the outcome. The expectation is what you recorded while acting (the values you generated and sent), never something recalculated.
  - Seed the random generator and log the seed, so a failure can be reproduced.
- **Strict:** mostly happy paths plus a few failure paths, only public observable behaviour, **no mocks of our own code**. Only external boundaries are faked (Google is replaced by the test OIDC provider).
- **Isolated:** every scenario uses fresh, uniquely named actors leased from a seeded pool; an alias such as "Dana" is scenario-scoped. Nothing is shared between scenarios, and nothing is cleaned up by reaching into the database.
- **Real sign-in everywhere:** all drivers sign in through the real flow against the test provider. There is no login bypass.

```csharp
public async Task OwnerDeletesAList()
{
    var dana = scenario.Actor("Dana");
    await dana.SignsIn();
    var groceries = await dana.HasList("Groceries");
    await dana.Deletes(groceries);
    await dana.SeesNoLists();
}
```

Protocol-level cases (426 rejection, authentication failures, malformed input, the stream heartbeat) use a raw `HttpClient` escape hatch next to the generated client.

**The browser driver** acts and asserts only through what a user perceives: accessible roles, labels and visible text, on a **mobile viewport by default**. It never mentions scrolling, selectors or test ids. Scroll behaviour and layout belong to the UI layer.

### 2. Unit tests

Not scenario-based. Mocking is allowed but not overdone. The behaviour rule still applies: assert on outcomes, not on calls and internals.

## The UI layer (separate from the scenario suite)

Component tests (Vitest and Testing Library, acting through roles, labels and visible text, plus axe), and Playwright checks against the built app: layout and accessibility at mobile and desktop widths **in both text directions**, and PWA installability. Screenshot-diff tests are not ruled out for later.

## Anti-patterns (reject these in review)

1. **Asserting a stored value instead of behaviour.** Do not read a database row or a private field to prove something worked. Run the operation that depends on it: to test that deletion hides a list, delete it and look for it; do not check that `deleted_at` is set.
2. **Parameterized tests that recompute the expectation.** A test case carries its expected result as data. An `if` or a calculation inside the test that re-derives the expectation repeats the code under test.
3. **Mocking our own code in the main suite.** Only external boundaries are faked.
4. **Fixed sleeps.** Wait by polling for the observable condition, with a timeout.
5. **Shared actors or shared state** between scenarios.
6. **Hidden logic in a scenario** (an `if` that picks what to assert, helpers outside the vocabulary, or a loop that computes the expected result from its index instead of from recorded values).
7. **Skipping a test without a link to its tracking issue.**
8. **Tests that pass because the assertion is missing or vacuous** (a scenario that never checks what the title promises).

## Flaky tests

- **No automatic retries on pull requests.** A red run is investigated, not rerun until green.
- A **flake** is a failure followed by a pass on an identical commit (including between two nightly runs with no changes).
- First confirmed flake: open an issue labelled `flaky` naming the test; the test stays in the suite and gets investigated.
- Second confirmed flake of the same test while that issue is open: **quarantine** it (skip with a link to the issue; a lint rule rejects a skip without one).
- A quarantined test is fixed or deleted within **30 days**. The nightly issue lists quarantined tests.
- Exception: a flake that blocks a merge the owner needs may be quarantined immediately with the issue link.

## CI and schedules

- **Pull requests (about five minutes):** unit tests; API and CLI scenarios on the Compose stack (native arm64 runners, the production architecture); a small browser smoke subset; the UI layer.
- **Nightly (manual first, scheduled later) and before a CLI release:** every scenario through all three drivers, plus an amd64 smoke on a normal x86 runner. A failure opens or updates one issue "Nightly end-to-end failed" with a link to the run; browser traces and screenshots are kept for 7 days.
- **Weekly:** Stryker.NET mutation testing on the backend's unit tests, **report only, never a gate**.
- Tests never run with real secrets: pull request workflows receive none.

## Enforcement

On write: the rules in [`AGENTS.md`](AGENTS.md); lint and Roslyn analyzer rules for the mechanical smells where an off-the-shelf rule exists (for example `if` inside a parameterized test, skipped tests without an issue link). On review: both automated reviewers (advisory) and the owner, using the anti-pattern list above.

## When you review a test, ask

- If I break the behaviour, does this test fail? If I only refactor, does it stay green?
- Does it read as something a user could say ("Dana deletes Groceries; Dana sees no lists")?
- Could a driver other than the one used here run it unchanged?
