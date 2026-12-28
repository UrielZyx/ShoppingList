# Slice 7: Observability

**Goal:** traces, three dashboards, alerts to Telegram and a one-minute probe, with the free tiers tracked.

**Relies on:** [#14](https://github.com/UrielZyx/ShoppingList/issues/14) (all of it), [#29](https://github.com/UrielZyx/ShoppingList/issues/29) (findings), [#22](https://github.com/UrielZyx/ShoppingList/issues/22), [#13](https://github.com/UrielZyx/ShoppingList/issues/13).

## Scope

1. **Collector:** the stock OpenTelemetry Collector image as a third Compose container, sending to New Relic's OTLP endpoint with the license key from the env file. Region (US or EU) must match the endpoint.
2. **Backend instrumentation:** ASP.NET Core requests, outgoing HTTP, database calls, runtime metrics; business metrics (lists created and deleted, sign-ins succeeded and failed, active sessions). **Logs** as structured JSON through the OpenTelemetry logging provider (trace and span ids attached), information and up; Caddy access logs as JSON read by the Collector from container logs (30-day retention, nothing longer). **No secrets, tokens, session values or email addresses in logs**; log the internal user id. **Traces:** 100% kept; `/api/health` and the probe's requests excluded; span names use route templates (`GET /api/lists/{listId}`); user id on the root span, never the email.
3. **Cold-start tagging:** the first database call after more than 5 idle minutes is tagged (`db.first_after_idle`), so the dashboard splits cold from warm requests (Neon scales to zero after 5 idle minutes).
4. **Neon usage estimates:** a gauge for estimated busy database time (each active stretch plus 5 idle minutes, at 0.25 CU, so a lower bound) and estimated transfer; the backup job (slice 8) adds its own duration and dump size.
5. **Clients propagate `traceparent`** (web wrapper from slice 6, CLI, end-to-end drivers); no telemetry SDK in the browser or the CLI.
6. **Cloudflare Worker (free plan):** cron every minute checks the **shallow** `GET /api/health` (no database call, so Neon is never kept awake), sends the result to New Relic as a metric (the availability number is computed from it), and after **two failed checks in a row** triggers the recovery workflow (slice 8) through GitHub's `workflow_dispatch` using a fine-grained token (Actions write on this repository only, renewed yearly). It also **re-enables each scheduled workflow weekly** so GitHub's 60-day inactivity rule cannot disable the backup, usage and recovery schedules.
7. **Daily usage job** (GitHub Actions, also on demand): reads New Relic's own consumption (`NrMTDConsumption`), R2 usage (GraphQL analytics), Neon storage (`pg_database_size` with the read-only role from slice 8) and the OCI instance state and utilisation (Monitoring API); pushes `shoppinglist.usage.*` metrics (value, limit, percent) through New Relic's Metric API with the ingest key. A monthly reminder message to the weekly channel: log into the Oracle console, compare Neon usage with the estimates, look at the backup bucket.
8. **Dashboards and alerts as code** in `infra/`: **App health** (traffic, errors, latency with the warm/cold split, sign-ins, saturation), **Free-tier limits** (each number against its limit with a month-end projection; thresholds: Neon storage 70% of 1 GB, 70 of 100 CU-hours, 3.5 of 5 GB transfer; New Relic 60 of 100 GB; R2 70% of 10 GB; plus the OCI idle inputs CPU p95, network and memory over 7 days against the 20% lines, informational only), **Operations** (deploys and rollbacks, the health probe and detection latency, VM replacements and the circuit breaker, the Saturday reboot, backup age and size). Defined with the OpenTofu New Relic provider, **or as JSON imported by hand if the free plan cannot** (see hands-on checks).
9. **Targets** (rolling 30 days, first guesses): availability 99.9% measured externally by the probe, excluding the declared Saturday window; latency p80 under 500 ms, p95 under 1 s overall and warm-request p95 under 300 ms; server errors under 1%. **Budget alerts** at 99.95% and 99.9% go to the weekly channel; a live outage over 20 minutes, a missing backup, Neon compute nearly exhausted, recovery failed or the circuit breaker tripped, and usage at 90% go to the urgent channel; usage at 70% goes to the weekly channel; an "absence" alert fires if no usage metrics arrive for 36 hours.
10. **Notifications:** a Telegram bot posts to two channels (**urgent**, **weekly**). GitHub workflows post with a plain HTTP call; New Relic alerts use a webhook destination with a templated JSON body, or a relay in the Worker if the free plan does not allow it. New Relic email stays on for the urgent class as a fallback. Messages carry no personal data beyond what the alert says.

## Out of scope

Spend tracking (waits until something is paid for; each usage metric is named so a cost column can be added), browser or CLI telemetry, log-based alerting beyond the above.

## Done when

- A request from the web app or the CLI appears as one trace from the client's `traceparent` to the database call, findable by trace id; the health endpoint and probe produce no spans.
- The three dashboards show live data; the free-tier dashboard shows every number from the list above, with the Neon figures labelled as estimates.
- Stopping the backend container sends an urgent Telegram message within the configured time; a simulated 70% usage value sends a weekly one.
- The Worker's probe results are the source of the availability figure, and the weekly re-enable runs (checked in the Worker's logs).
- The usage job runs daily and its absence alert is tested by disabling the job.
