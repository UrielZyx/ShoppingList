# Slice 5: CLI

**Goal:** the same list operations from a signed-in command line, shipped as release binaries.

**Relies on:** [#12](https://github.com/UrielZyx/ShoppingList/issues/12) and [#24](https://github.com/UrielZyx/ShoppingList/issues/24) (C#, self-contained single file, update prompt), [#10](https://github.com/UrielZyx/ShoppingList/issues/10) (CLI sign-in), [#16](https://github.com/UrielZyx/ShoppingList/issues/16) (the `--no-browser` option and the CLI driver), [#13](https://github.com/UrielZyx/ShoppingList/issues/13) (release pipeline).

## Scope

1. **Sign-in:** `shoppinglist login`. The CLI starts a loopback listener, opens the browser to `GET /api/auth/cli/login` (loopback port, PKCE challenge, state), the backend runs the Google sign-in and redirects to `http://127.0.0.1:<port>/callback?code=<one-time code>`, and the CLI exchanges the code with the verifier at `POST /api/auth/cli/token` for a session token (kind `cli`, 90 days sliding, revocable). **`--no-browser`** prints the login URL instead of opening a browser (useful over SSH, and how the CLI driver signs in). `shoppinglist logout` revokes the token. The token is kept in the operating system's credential store, or in a file only the user can read.
2. **Commands:** `shoppinglist lists` (shows ids and names), `shoppinglist lists create <name>`, `shoppinglist lists delete <id>`, `shoppinglist whoami`, `shoppinglist upgrade`, `shoppinglist --version`. Human-readable output by default and a stable `--json` for scripts (assumption, see the README).
3. **Version header and upgrade:** every request sends `X-Client: cli/<version>`. A too-old CLI gets 426 `client-upgrade-required` with `minimumVersion` (a backend setting the owner raises by hand). Interactively the CLI asks "Upgrade now? [y/N]"; **never in scripts** (non-interactive use just fails with the message and a non-zero exit). The upgrade downloads from a fixed GitHub Releases address and verifies the checksum before replacing itself.
4. **Binaries:** one Linux runner cross-publishes win-x64, linux-x64 and linux-arm64 (self-contained single file, not NativeAOT), each smoke-run (`--version`, and a call to `/api/health`) on a native runner for its platform, including GitHub's free arm64 Linux runner. A `SHA256SUMS` file and GitHub's build-provenance attestation are attached to every release. No code signing (Windows may show a SmartScreen warning).
5. **Release pipeline:** every release (one per merge, as defined in the README and slice 2) attaches all three binaries and `SHA256SUMS`, even if the CLI did not change, so the upgrade always finds the newest version in one place.
6. **CLI driver** in `tests/e2e`: implements `IDriver` by running the real binary (fresh config directory per actor, `login --no-browser`, scripted login against the test provider following the printed URL to the loopback listener), so the same scenarios run through the CLI.
7. **Backend:** `GET /api/auth/cli/login` and `POST /api/auth/cli/token` in the contract and implementation; minimum-CLI-version setting.

## Scenarios (acceptance)

The slice 4 scenarios run unchanged through the CLI driver. Additionally (protocol and CLI level):

```csharp
// Too-old CLI is told to upgrade, non-interactively it just fails
await staleCli.RunsAnyCommand();            // 426, message names the minimum version, exit code non-zero
// Interactive upgrade: answering "y" replaces the binary after the checksum matches
```

## Out of scope

Shell completion, other platforms (macOS is not needed), `watch` (arrives with live updates).

## Done when

- A release page lists the three binaries and `SHA256SUMS`; downloading, verifying the checksum and running `shoppinglist login --no-browser` on a clean machine signs in and `shoppinglist lists create Groceries` followed by `shoppinglist lists` shows it.
- The slice 4 scenarios pass through the CLI driver in CI.
- A CLI older than `minimumVersion` is refused and offers the upgrade only when run interactively.
