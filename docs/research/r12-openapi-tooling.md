# R12: OpenAPI tooling for ShoppingList (issue #30)

Researched 2026-11-29. Primary sources only (vendor docs, tool GitHub repos/issues, NuGet/npm registry pages, RFC editor). "UNVERIFIED" = not read or not confirmable from a primary source. GitHub releases pages show day+month only; years noted where the page or asset dates gave them. GitHub rate-limited several fetches (gh CLI access to those repos was denied for this session), so some pages could not be read (listed at the end). Complements r9-openapi-vs-protobuf.md; versions re-verified.

## 1. Versions and maintenance (current)

| Tool | Latest (source, date) | License | Cadence signal |
|---|---|---|---|
| NSwag | 14.8.0, 2026-11-11 (nuget.org NSwag.MSBuild); 14.7.1 2026-04-20; 14.7.0 2026-04-08 (marked "do not use"); 14.6.3 2025-11-20 | MIT (from r9) | Active; ~2 releases per half-year. README still says "Swagger/OpenAPI 2.0 and 3.0 toolchain" |
| Kiota | v1.35.0, 04 Sep 2026 (GitHub releases; 1.35.0-preview 10 Sep); runtime Microsoft.Kiota.Bundle 2.2.0, 2026-11-17 (nuget.org) | MIT | Active, frequent. Targets netstandard2.0/2.1, net8.0, net10.0 |
| openapi-generator | v7.26.0, 06 Oct (2026); 7.25.0 24 Aug; 7.24.0 20 Jul | Apache-2.0 (r9) | Monthly-ish |
| Microsoft.AspNetCore.OpenApi | 11.0.0 GA 2026-11-10; 10.0.15 2026-11-10 (nuget.org). Depends on Microsoft.OpenApi >= 3.11.0 (11.0) | MIT | First-party; Microsoft.OpenApi 3.11.1 2026-11-16 (README: "support for OpenAPI 3.2") |
| @hey-api/openapi-ts | 0.99.0, 2026-06-22 (GitHub releases); npm `latest` 0.99.0, `next` 0.0.0-next-20260930; Node >= 22.18 | MIT | Page says "initial development", pin exact version; no stable release since June in the data read |
| openapi-typescript | 7.13.0 (npm); **maintenance mode announced 2026-09-19, "won't be getting any more updates", no security fixes** (issue #2874) | MIT | Effectively unmaintained |
| orval | npm latest 8.50.0 (Node >= 22.18); issue #4608 cites 8.49.0 on 2026-11-26. (Releases page showed v8.40.0 04 Oct as newest: stale vs npm, discrepancy unresolved) | MIT | Very active |
| oasdiff | v1.35.0, 2026-10-28 (GitHub releases) | Apache-2.0 | Active |
| Spectral | @stoplight/spectral-cli 6.17.1 (npm, undated); Node ^22 or >=24 | Apache-2.0 | Repo has 199 open issues; no maintenance statement read. README sends anonymous startup ping unless `DO_NOT_TRACK=1` / `SCARF_NO_ANALYTICS=true` |

## 2. OpenAPI version support (Q1)

Spec context: OpenAPI 3.2.1 published 2026-09-10 (spec.openapis.org/oas/latest.html). 3.2 has dedicated sections for sequential media types, "Server-Sent Event Streams" and multipart encoding. I could not read the normative text of those sections (page truncated at 100k of 432k chars): UNVERIFIED in detail.

| Tool | 3.0.x | 3.1.x | 3.2.x | Evidence |
|---|---|---|---|---|
| NSwag | Yes | **UNCONFIRMED / likely no** | No evidence | README: "OpenAPI 2.0 and 3.0"; discussion #4599 (2021-2026): no maintainer confirmation, users report failures (enum oneOf, deserialization exception on NSwag.Core 14.0.8); NJsonSchema issue #1603 asks for JSON Schema 2020-12 support, no answer shown |
| Kiota | Yes | Partial, being extended: v1.35.0 notes mention 3.1 webhooks, `$dynamicRef`/`$dynamicAnchor`, collapsing `oneOf` nullable refs, numeric unions; v1.29.1 bumped Microsoft.OpenApi 2.12.0 | UNVERIFIED (Microsoft.OpenApi 3.x has 3.2) | kiota release notes |
| openapi-generator | Yes | Partial: 7.24-7.26 notes fix 3.1 type lists with "null", nullable allOf, typescript-axios nullable containers | UNVERIFIED | release notes. Generator pages for aspnetcore and csharp do not mention 3.1 |
| Microsoft.AspNetCore.OpenApi | Yes (selectable) | Yes (default in .NET 10) | Default in .NET 11; SSE (`SseItem<T>`) emitted with `itemSchema` in 3.2 docs | learn.microsoft.com openapi docs (ms.date 2026-10-16), minimal-apis responses (2026-10-26). Page is self-contradictory on defaults; set `options.OpenApiVersion` explicitly. Build-time YAML output not yet supported |
| hey-api/openapi-ts | Yes | Yes ("supports all valid OpenAPI versions"; example uses 3.1.1) | UNVERIFIED | heyapi.dev input docs |
| openapi-typescript | Yes | Yes | No (issue #2577 has no maintainer answer; project now unmaintained) | openapi-ts.dev |
| orval | Yes | Yes (v8.35.0 "close the OAS 3.1 nullable/binary gaps", removed internal 3.0 handling) | UNVERIFIED | releases page; README only says "OpenAPI v3 or Swagger v2" |
| oasdiff | Yes | Yes | Yes ("OpenAPI 3.1 and 3.2 support"; `upgrade` command converts 3.0 -> latest 3.x) | github.com/oasdiff/oasdiff |
| Spectral | Yes | Yes | README says v2, 3.0, 3.1 & 3.2; repo About omits 3.2 (unconfirmed) | github.com/stoplightio/spectral |

Known gaps by feature:

| Feature | NSwag | Kiota | openapi-generator | hey-api | orval | openapi-typescript |
|---|---|---|---|---|---|---|
| nullable | 14.7.0 regression dropped nullability on `required T?`, fixed 14.7.1 (release notes) | 3.1 nullable-oneOf collapse added 1.35.0 | aspnetcore/csharp pages: csharp `nullableReferenceTypes` default false (page contradicts itself) | not read | 3.1 nullable fixes v8.35.0 | 3.1 supported |
| oneOf/anyOf | NJsonSchema handles some; issue #3917 (anyOf with null, C#) exists (title only) | partial, improving | **csharp and aspnetcore pages: oneOf/anyOf/allOf "not supported"** in the feature table; 7.26 fixes oneOf/anyOf deserialization in httpclient lib | not read | not read | supported |
| file upload / multipart | not confirmed for server (UNVERIFIED); client has `FileParameter`-style handling (from memory, UNVERIFIED) and `FileResponse` for downloads (verified in template) | C# has MULTIPART serialization (README table) | aspnetcore and csharp: FormMultipart supported; `File` type marked **OAS2 only** | not read | not read | n/a (types) |
| text/event-stream responses | no SSE handling in client template (verified); falls through to generic text/object paths | **ignored when another content type exists for the same status** (issue #7215 closed as dup of #7147); no SSE in release notes | not read | **Generated as SSE streams since v0.81.0 (`for await`)** (migrating page) | **Not supported**: generated as plain GET awaiting full body (issue #4608, 2026-11-26, backlog, maintainer accepted) | no SSE |

## 3. Contract-first server stubs for ASP.NET Core (Q2)

| Option | What it produces | Regeneration safety | Minimal APIs | SSE | Multipart | Status |
|---|---|---|---|---|---|---|
| NSwag `openapi2cscontroller` / `CSharpControllerGenerator` | MVC controllers. `ControllerStyle` `Partial` (default) or `Abstract`. Partial: interface `I{X}Controller` + partial controller delegating to an injected `_implementation` (you write a class implementing the interface). Abstract: `public abstract class {X}ControllerBase` with one abstract method per operation carrying route/parameter attributes. `ControllerTarget` default AspNetCore. `UseCancellationToken` (default **false**) adds a trailing `CancellationToken` | Safe by construction: generated file holds only interface/abstract base; hand-written code lives in your own class | **No** (controllers only; no minimal-API template seen) | Not modelled; no event-stream handling seen. You'd hand-write the action returning `TypedResults.ServerSentEvents` outside generated code or implement against the abstract method (UNVERIFIED how the return type is generated for text/event-stream) | UNVERIFIED | 14.8.0, 2026-11-11 |
| openapi-generator `aspnetcore` | Stable SERVER generator, default target 10.0; options `classModifier=abstract`, `operationModifier=abstract|virtual (default virtual)`, `buildTarget=library` ("server abstract class library"), `generateBody`, `useNewtonsoft` default **true**, `useSwashbuckle` default true | Docs: `.openapi-generator-ignore` in the output root controls overwriting; default overwrite behaviour not stated on the page. Library mode + abstract controllers is the regeneration-safe shape | No (controllers) | Not modelled (UNVERIFIED) | `FormMultipart` listed, `File` OAS2 only | 7.26.0 adds .NET 10 support, 2026-10 |
| Microsoft.AspNetCore.OpenApi | Code-first only (document from endpoints), 3.0/3.1/3.2; build-time generation via `Microsoft.Extensions.ApiDescription.Server` | n/a | Yes (it describes minimal APIs) | `TypedResults.ServerSentEvents(IAsyncEnumerable<SseItem<T>>)` .NET 10+; 3.2 doc gets `itemSchema` | `[FromForm]` => `multipart/form-data` | First-party. Could be used as a drift check: generate the doc from the server and `oasdiff` it against `contract/` (my suggestion, not a source claim) |
| Kiota / hey-api / others | client generators only | | | | | Other contract-first .NET server generators: none read (UNVERIFIED that none exist) |

Notes: ASP.NET Core SSE API: handler must return `TypedResults.ServerSentEvents`; returning `IAsyncEnumerable<SseItem<T>>` directly serializes as JSON (learn.microsoft.com minimal-apis responses, 2026-10-26). `SseItem` carries event type, id, `ReconnectionInterval`.

## 4. C# client generation (Q3)

| | NSwag client | Kiota | openapi-generator csharp |
|---|---|---|---|
| Shape | One class per tag/controller; `InjectHttpClient` (ctor takes your `HttpClient`, not disposed) or per-call `new HttpClient`; `UseHttpClientCreationMethod` hook | Fluent request builders over `IRequestAdapter` (`new HttpClientRequestAdapter(authProvider)`), `client.Posts[5].GetAsync()` | Library `generichost` (default: HttpClient + Generic Host + System.Text.Json), `httpclient` (Newtonsoft, "experimental"), `restsharp` |
| Cancellation | Every `...Async` takes `CancellationToken`, plus overload without; sync wrappers use `Task.Run` (verified in template) | Quickstart page does not mention it (UNVERIFIED; commonly present, not read) | not read |
| Errors | Throws `ExceptionClass` (`ApiException`) with status, body text, headers; declared typed error schema => `ApiException<T>` with parsed `.Result`. Unexpected status => `ApiException` | `ApiException` for undeclared status; declared error types become exception classes. Issue #6023 / #5167: body not reachable on plain `ApiException`; maintainer says added for .NET (kiota-dotnet #482), version not verified. Array-of-errors unsupported (#3827 title) | not read |
| Customisation | `partial` hooks: `Initialize`, `PrepareRequest`/`ProcessResponse` (or async variants), `UpdateJsonSerializerSettings` | middleware handlers in `Http.HttpClientLibrary` | n/a |
| JSON | `UseSystemTextJson` flag selects STJ or Newtonsoft (default not read); no explicit reflection in template; `TypeNameHandling.Auto` only if `SerializeTypeInformation` | `Microsoft.Kiota.Serialization.Json` depends on System.Text.Json | STJ in generichost |
| Trimming/single-file | Single-file publish does not require trimming (learn.microsoft.com single-file overview, updated 2026-11-26). Only breaks on `Assembly.Location`-style APIs; none seen in the template. Newtonsoft path is reflection-heavy and unsafe if you later enable trimming (general .NET knowledge, not source-read) | Package pages and docs read say nothing about AOT/trimming: UNVERIFIED | UNVERIFIED |
| Raw HttpClient escape hatch | Yes, injected `HttpClient` is shared; ordinary `HttpClient` calls work alongside | Yes in principle (adapter wraps `HttpClient`); how to share one: UNVERIFIED | Yes (HttpClient based) |
| SSE | Not generated; use raw `HttpClient` + `HttpCompletionOption.ResponseHeadersRead` or `System.Net.ServerSentEvents` (the BCL parser: existence not verified here) | Not generated (issue #7215) | not read |
| Generated output committed? | Not required | Docs say the `kiota-lock.json` "is meant to be committed with the sources"; build-time-only generation is possible but tool-flow not verified (the quickstart shows CLI, no MSBuild) | not required |
| .NET SDK needs | NSwag.MSBuild runs at build; supports regeneration at build | Kiota tool needs .NET SDK 10 (quickstart) | Java/Docker/npm jar runner |

## 5. TypeScript client generation (Q4)

| | hey-api/openapi-ts | openapi-typescript + openapi-fetch | orval |
|---|---|---|---|
| Status | Active but pre-1.0 (0.99.0), "initial development", pin exact; breaking changes documented per release | **Maintenance mode / no updates incl. security (2026-09-19)** | Active, v8 |
| TanStack Query | Plugin for TanStack Query v5: React, Vue, Angular, Svelte, Solid, Preact; `*Options`, `*QueryKey`, `*InfiniteOptions`, `*Mutation` generators; `meta` option | `openapi-react-query` section exists in docs | Hooks for React/Vue/Svelte/Solid/Angular Query, SWR; MSW mocks; zod |
| SSE | **Yes**: `text/event-stream` responses generated as SSE streams (v0.81.0). Open bugs: #4490 normal stream end is not reopened (no `Last-Event-ID` resume, differs from EventSource), #4464 quadratic parsing for >100 MB events, #4469 CRLF split across reads. So heartbeats and own reconnect needed | No | **No** (#4608 backlog; planned typed async iterable with reconnect) |
| Bundle size | Docs read give no figures. "Bundling inside generated output" feature; tree-shaking not discussed | openapi-fetch "6 kb", "virtually zero runtime" (vendor, approximate); types-only generator | Not read (UNVERIFIED) |
| Client | Fetch client "thin wrapper on Fetch"; throwOnError/abort not described on the page read | `{data,error,response}`, no throw | fetch/axios |
| multipart/file | not read | n/a | not read |
| Node | >= 22.18 | none | >= 22.18 |

## 6. Linting and breaking-change checks (Q5)

- oasdiff (Apache-2.0): commands `breaking`, `changelog`, `diff`, `summary`, `validate`, `upgrade`, `flatten`, `breaking-files`; "hundreds of checks"; severities ERR / WARN (uncertain) / INFO; enum changes breaking unless `x-extensible-enum`; nullability judged per request/response direction; allOf changes reported WARN unless `--flatten-allof`; `.oasdiff.yaml` config. Install: go, brew, curl script, asdf, binaries, Docker `tufin/oasdiff`. https://github.com/oasdiff/oasdiff, docs/BREAKING-CHANGES.md.
- GitHub Action `oasdiff/oasdiff-action` (`breaking`, `changelog`, `diff`, `validate`, `pr-comment`), pin `@v0` or exact tag; example uses `base: origin/${{ github.base_ref }}:openapi.yaml`, `revision: HEAD:openapi.yaml`, `fail-on: WARN`, needs a base-ref git fetch; `fail-on` ERR or WARN. Hosted PR review is optional (oasdiff.com). Because the base is a git ref, a generated-not-committed contract is not a problem: the hand-written `contract/` file is committed.
- Gap (carried from r9): oasdiff vs semantics of SSE event payload changes not checked. It diffs the schemas in the document, so an SSE payload schema is covered only if modelled as a component schema (inference).
- Spectral (Apache-2.0): `spectral:oas` ruleset via `.spectral.yaml`; supports OpenAPI 2/3.0/3.1 (3.2 per README, unconfirmed); CI via CLI, Docker image, third-party `spectral-action`; custom rules in YAML/JS. The `spectral:oas` rule contents were not read. Use it for style (operationId, tags, descriptions) while oasdiff handles compatibility.
- `oasdiff validate` / `checks validate` also exist for spec validity (page lists them; depth not read).

## 7. Problem details (RFC 9457) (Q6)

- RFC 9457 (July 2023) obsoletes RFC 7807; media type `application/problem+json`; members `type` (default `about:blank`), `status`, `title`, `detail`, `instance`; extension members allowed and clients must ignore unknown ones (rfc-editor.org).
- ASP.NET Core (error-handling page, ms.date 2026-10-27): `AddProblemDetails()` registers `IProblemDetailsService`; `IProblemDetailsWriter` for custom writers; automatic problem responses from `ExceptionHandlerMiddleware`, `StatusCodePagesMiddleware`, and DeveloperExceptionPage (Dev, non-HTML Accept); `ProblemDetailsOptions.CustomizeProblemDetails`. The page links RFC 7807 and does **not** mention 9457. Controllers: `BadRequest()` can pre-empt the writer, use `ControllerBase.Problem(...)`. Default `type` examples point to rfc9110 URLs.
- OpenAPI doc side: `ProducesProblem`, `ProducesValidationProblem`, `TypedResults.Problem` annotate responses; unannotated endpoints get inferred 200 only (openapi overview, 2026-10-16). So the hand-written contract should declare a shared `ProblemDetails` component for 4xx/5xx with `application/problem+json` and the server should add `.ProducesProblem`.
- Generators: NSwag generates `ApiException<ProblemDetails>` only if the contract declares the schema (template verified). Kiota maps declared error schemas to exception classes; undeclared statuses give `ApiException` with limited body access (#6023). hey-api/openapi-ts "type-safe response data and errors" (page); orval and openapi-typescript do not throw on error responses (openapi-fetch returns `error`). Declared-but-multiple content types for one status are a Kiota weak spot (#4309, #7215 titles). Recommendation: one content type (`application/problem+json`) per error status.

## 8. Conclusions (Q7)

Strong pairing (evidence-based, inference where noted):
1. Contract written as OpenAPI **3.0.3**, not 3.1: NSwag has no confirmed 3.1 support (README 2.0/3.0, discussion #4599 unanswered), openapi-generator marks oneOf/anyOf unsupported on the C# pages, progenitor (r9) is 3.0-only; oasdiff, Spectral, hey-api and orval all handle 3.0. SSE is then expressed as a plain `text/event-stream` response (string schema or `x-` annotation); the typed event payload is documented as a component schema. Reconsider 3.2 later: it gives native SSE `itemSchema` and ASP.NET Core 11 emits it, but NSwag/Kiota/hey-api 3.2 support is UNVERIFIED.
2. Server: NSwag controller generation, `ControllerStyle=Abstract` or Partial (interface), `UseCancellationToken=true`; hand-written code lives in your subclass/implementation, so regeneration cannot overwrite it. Only controllers, no minimal-API generator. SSE and photo upload endpoints: either mark them as hand-written `[ApiExplorerSettings]`-style endpoints excluded from stubs, or generate them and wrap; both need a prototype (UNVERIFIED how NSwag types `text/event-stream` and `multipart` server-side).
3. C# CLI client: NSwag client (`InjectHttpClient`, `System.Text.Json`, partial hooks, `ApiException<ProblemDetails>`), generated at build, shared `HttpClient` for SSE. Self-contained single-file is unaffected (trimming not required). Kiota is the first-party alternative but ignores `text/event-stream` next to JSON, has limited error-body access, its trimming story is UNVERIFIED, and its docs recommend committing generated output.
4. TypeScript: **hey-api/openapi-ts** (TanStack Query plugin + SSE support) with exact version pin and a custom reconnect wrapper around its SSE (issue #4490). Orval is a strong alternative for hooks (v8, very active) but lacks SSE (backlog). **Avoid openapi-typescript/openapi-fetch**: maintenance mode with no security patches since 2026-09-19.
5. CI: oasdiff `breaking` via `oasdiff-action/breaking@v0` against the base branch's `contract/*.yaml`, plus Spectral lint with a small ruleset. Optional drift check: server's generated document (Microsoft.AspNetCore.OpenApi, set `OpenApiVersion`) diffed against `contract/` (suggestion).

Deal-breakers / risks:
- NSwag + OpenAPI 3.1 contract: unconfirmed, with user-reported failures. Stay on 3.0.x.
- openapi-typescript unmaintained (primary source: maintainer's own post).
- hey-api SSE reconnect bug open (#4490), pre-1.0 churn, Node >= 22.18 build requirement (check CI/Vite toolchain).
- Kiota C#: SSE ignored, error body access, AOT/trim UNVERIFIED; fine for plain JSON but not the best fit here.
- openapi-generator csharp/aspnetcore: oneOf/anyOf "not supported" per its docs; `File` OAS2 only; defaults to Newtonsoft (aspnetcore `useNewtonsoft` true).
- NSwag 14.7.0 shipped a nullability regression (fixed in 14.7.1): pin and read release notes on upgrades.

## Not read / UNVERIFIED

NSwag multipart and SSE server-side output; NSwag `UseSystemTextJson` default; NSwag TS generator; Kiota cancellation and trimming/AOT (kiota-dotnet repo rate-limited); openapi-generator's behaviour on regenerate default and SSE; hey-api multipart; orval bundle size and multipart; Spectral latest release date and `spectral:oas` contents; orval npm vs GitHub release discrepancy; OpenAPI 3.2.1 normative text on SSE and multipart; whether NSwag/Kiota/hey-api accept a 3.2 document; Microsoft.AspNetCore.OpenApi emission of `text/event-stream` for 3.0/3.1 documents.
