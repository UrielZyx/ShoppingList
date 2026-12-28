# Slice 9: Nightly and mutation runs

**Goal:** the full end-to-end suite and mutation testing run on a schedule.

**Relies on:** [#16](https://github.com/UrielZyx/ShoppingList/issues/16).

## Scope

1. **Nightly workflow** (GitHub Actions): brings up the same Compose stack as pull requests and runs **every scenario through all three drivers** (API, CLI, browser). Defined with **both a manual trigger and the schedule**; for the first iterations after the skeleton the owner **runs it by hand before merging a pull request** and the schedule is switched on later when the pace picks up. It also runs before a CLI release.
2. **Failure report:** on failure it opens or updates **one** issue titled "Nightly end-to-end failed" with a link to the run; browser traces and screenshots are kept as artifacts with the shortest retention (7 days). The issue also lists quarantined tests.
3. **Architecture coverage:** pull requests run the stack on native arm64 runners (the production architecture); the nightly run adds an **amd64 smoke** on a normal x86 runner (the stack starts, the health check passes, one scenario) so the AMD micro fallback stays healthy.
4. **Mutation testing:** Stryker.NET on the backend as a **weekly** scheduled workflow, **report only, never a gate**, running the unit tests (not the end-to-end suite). Reassess the cadence when a run approaches GitHub's six-hour job limit (standard runners are free on public repositories). TypeScript mutation testing waits until the web app has real logic.
5. **Flaky-test mechanics** (policy in [`TESTING.md`](../../../TESTING.md)): a lint rule rejects a skipped test without a link to its tracking issue; the nightly issue lists quarantined tests so they are not forgotten.
6. **Analyzers:** Roslyn analyzer rules for the mechanical smells where an off-the-shelf rule exists (for example `if` inside a parameterized test); a rule or review check that scenarios have no hidden logic (no `if` that picks what to assert, no helpers outside the step vocabulary, no loop that computes the expected result from its index; loops over generated values are allowed, see TESTING.md).

## Out of scope

A post-deploy smoke test (slice 2 already runs one), screenshot-diff tests.

## Done when

- A manual run of the nightly workflow passes on the skeleton and, when a scenario is deliberately broken, opens the issue with a link to the run and traces.
- The amd64 smoke passes.
- The first weekly Stryker.NET run produces a report and does not block anything.
