# Slice 4: Lists API

**Goal:** private lists work through the API, tested by scenarios that run in CI.

**Relies on:** [#11](https://github.com/UrielZyx/ShoppingList/issues/11) access and soft delete (refined in [#31](https://github.com/UrielZyx/ShoppingList/issues/31)), [#31](https://github.com/UrielZyx/ShoppingList/issues/31) resources and limits, [#16](https://github.com/UrielZyx/ShoppingList/issues/16) and [#17](https://github.com/UrielZyx/ShoppingList/issues/17).

## Scope

1. **Contract:** `POST /api/lists` (201 with `Location`), `GET /api/lists`, `GET /api/lists/{listId}`, `DELETE /api/lists/{listId}` (204); the list schema (id, name, created at); problem details for every error response.
2. **Rules:** any signed-in user can create a list and becomes its Owner; only the Owner can view or delete it; `GET /api/lists` returns the lists you own that are not deleted; an inaccessible or deleted list is **404 `not-found`, never 403**; the name is required, trimmed, at most 100 characters; names are not unique; ids are random UUIDv4 strings.
3. **Data:** migration adding `lists` (id, name, `owner_user_id` NOT NULL, created at, `deleted_at`). Deletion is soft (`deleted_at`) and invisible everywhere through the global query filter; **all access goes through one query in `ShoppingList.Data`** (`AccessibleLists(userId)`: lists you own now, plus memberships later).
4. **Limits (first guesses, in configuration):** at most 100 active lists per user; at most 30 list creations an hour per user.
5. **Core:** the Lists slice in `ShoppingList.Core` behind a small interface, with unit tests of behaviour (access rule, name rules, limits).
6. **Scenarios in CI** on the Compose stack through the API driver.

## Scenarios (acceptance)

```csharp
// Owner deletes a list
var dana = scenario.Actor("Dana");
await dana.SignsIn();
var groceries = await dana.HasList("Groceries");
await dana.Deletes(groceries);
await dana.SeesNoLists();

// A deleted list is gone by id too
await dana.CannotOpen(groceries);           // 404 not-found

// Another person cannot see or delete it, and the answer does not reveal it exists
var eli = scenario.Actor("Eli");
await eli.SignsIn();
var plans = await dana.HasList("Plans");
await eli.SeesNoLists();
await eli.CannotOpen(plans);                // 404 not-found, never 403
await eli.CannotDelete(plans);              // 404 not-found

// Names are trimmed and not unique
await dana.HasList("  Groceries  ");
await dana.HasList("Groceries");
await dana.SeesLists("Groceries", "Groceries", "Plans");

// A blank name is rejected with a problem response and a validation error
await dana.CannotCreateList("   ");         // 400, problem+json, errors[] points at the name
```

Protocol-level scenarios (raw `HttpClient`): the 404 body is the same for a list that does not exist and a list someone else owns; the limit of 30 creations an hour returns 429 or 400 with a stable `code` (decided when the limiter is wired); unauthenticated requests get 401.

## Out of scope

Items, sharing and the memberships table, restore of a deleted list, purge of soft-deleted rows (no purge policy for now).

## Done when

- The scenarios pass in CI on every pull request that touches the backend, the contract or the harness, within the five-minute budget.
- A deleted list is invisible in every query that reads lists (unit tests of the access query), and no scenario inspects stored rows: behaviour only, as `TESTING.md` requires.
- `GET /api/lists` for a user who owns nothing returns an empty array, not an error.
