# Slice 6: Web lists

**Goal:** the same list operations from the installable web app, ready for Hebrew and right-to-left, with its UI test layer.

**Relies on:** [#32](https://github.com/UrielZyx/ShoppingList/issues/32), [#16](https://github.com/UrielZyx/ShoppingList/issues/16), [#31](https://github.com/UrielZyx/ShoppingList/issues/31).

## Scope

1. **Screens:** sign-in (one "Continue with Google" button, navigating to `/api/auth/login?returnTo=/lists`); **my lists** (the lists, a create form, delete from a menu with a confirmation dialog, no undo); a signed-in header with the person's name and sign-out. Mobile-first single column, touch targets of at least 44 px, a centred wider column on desktop; system light or dark theme; explicit loading states.
2. **Session handling:** call `GET /api/me` at start; any 401 goes to sign-in and back to where the person was; every request sends `X-Client: web/<version>` (version baked in at build) and a generated `traceparent`.
3. **Errors:** the problem details `code` maps to a friendly message in one place; an unreachable server shows a plain "can't reach the server" banner (the real offline mode is [#28](https://github.com/UrielZyx/ShoppingList/issues/28)).
4. **Ready for Hebrew and right-to-left:** all interface text through the i18n library; layout uses only logical properties (`ms-`, `ps-`, `start-` and so on); the page direction follows the chosen language; user text (list names) uses `dir="auto"`; a name embedded in other-direction text is isolated; dates and numbers through `Intl`. Hebrew itself arrives right after the skeleton; this slice makes it a translation, not a refactor.
5. **Components:** Tailwind with accessible headless primitives (Radix UI or React Aria Components) copied into the repository. Interface wording uses the glossary terms.
6. **PWA:** `vite-plugin-pwa` (Workbox); manifest (name, standalone display, theme colour) and icons; precache only the hashed app shell, **no API responses cached**; prompt-based updates (an "Update available, reload" banner).
7. **Tests:** Vitest with Testing Library (acting through roles, labels and visible text) and axe for component accessibility. A separate **UI layer** in `tests/ui` (Playwright, TypeScript) against the built app on the test stack: layout and accessibility at mobile and desktop widths **in both directions** (a pseudo-RTL run is enough until real Hebrew exists), and PWA installability.
8. **Browser driver** in `tests/e2e`: implements `IDriver` with Playwright for .NET, acting only through accessible roles, labels and visible text, on a mobile viewport by default; it never mentions scrolling. In pull requests a small **smoke subset** of the scenarios runs through it; the full suite runs nightly (slice 9).
9. **Build:** Vite output goes into the `web` image (Caddy) in a multi-stage build; the Vite dev server proxies `/api` to a local backend so cookies stay same-origin.

## Scenarios (acceptance)

The slice 4 scenarios run through the browser driver (smoke subset in pull requests). Additionally, in the UI layer: the sign-in and lists screens have no serious axe violations at 360 px and 1280 px wide, in left-to-right and right-to-left; the manifest passes the installability check; a new deploy shows the update banner to a user running the old version.

## Out of scope

Hebrew translation, offline mode, items, sharing.

## Done when

- On the live site, the owner signs in, creates a list, sees it, deletes it, and signs out, from a phone and a desktop browser; the app installs to the home screen.
- A second client (the CLI) sees the same lists; neither needs live updates in the skeleton (a refresh shows the change).
- The browser-driver smoke subset and the UI layer pass in CI within the five-minute budget.
