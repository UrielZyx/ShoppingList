# R11: FinOps usage sources and notification/probe questions (issue #29)

Researched 2026-11-29, first-party pages only. "Page date" is what the page showed; many docs show only a copyright year, recorded as "undated (c) 2026".

## Summary table

| Service | Number to track | Programmatic read | Auth / role / plan | Freshness | Free-plan usable |
|---|---|---|---|---|---|
| Neon | storage (1 GB/project), CU-hours (100/project/month), public egress (5 GB/project) | `GET /consumption_history/v2/projects` (and `/branches`) | Personal or org API key, needs `org_id`. Paid plans only: Launch/Scale/Agent/Enterprise | ~15 min | NO (Free org gets 403) |
| Cloudflare R2 | stored bytes (10 GB-month), Class A (1M), Class B (10M) | GraphQL Analytics API: `r2StorageAdaptiveGroups`, `r2OperationsAdaptiveGroups` | API token (permission name UNVERIFIED), `accountTag` filter | query range max 31 days; latency UNVERIFIED | Likely yes (dataset is not documented as plan-gated), UNVERIFIED for token permission |
| Oracle Always Free | instance lifecycle; CPU p95, network, memory (<20% over 7 days = idle) | Core `GetInstance`/`ListInstances`; Monitoring `SummarizeMetricsData` (CLI `oci monitoring metric-data summarize-metrics-data`) | IAM: `read instances`, `read metrics` in compartment | metric defs kept 90 days; interval-based | Yes (Always Free tenancy not documented as blocked; UNVERIFIED in practice) |
| Oracle Usage API | free-allowance usage | `RequestSummarizedUsages`, POST `usageapi.<region>.oci.oraclecloud.com/20200107/usage` | tenancy-level usage-report permission | hourly/daily/monthly | UNVERIFIED whether Always Free usage appears |
| GitHub Actions minutes (public repo) | none to track: standard hosted runners free | Billing usage REST (user: `GET /users/{username}/settings/billing/usage`) | Fine-grained PAT with user "Plan" read; total usage needs enhanced billing platform | undated | Public-repo minutes free; reading endpoint on personal free account UNVERIFIED |
| GitHub GHCR / packages | storage/transfer: GHCR currently free | same billing usage endpoints | same | undated | Not metered for public/GHCR; no number to track |
| GitHub artifacts / cache | artifacts 500 MB (Free plan, shared with Packages); cache 10 GB/repo | billing endpoints do not expose it (UNVERIFIED); per-repo artifact list endpoints not read | n/a | n/a | UNVERIFIED how to read |
| New Relic | ingest GB vs 100 GB/month free | NRQL on `NrConsumption` (hourly) / `NrMTDConsumption` (month-to-date) via NerdGraph | User API key (NRAK-) | MTD generated hourly, ~3 h lag | Free to query; free account user-key creation UNVERIFIED |
| New Relic ingest | push metrics/events | Metric API / Event API (license key) | License (ingest) key | n/a | Yes (ingest is the free plan's purpose) |

## 1. Neon
- https://neon.com/docs/guides/consumption-metrics (page last updated 2026-11-22)
  - Endpoints: `GET /consumption_history/v2/projects`, `/consumption_history/v2/branches`. Metrics: storage, `compute_unit_seconds` (convert to CU-hours), public/private network transfer, plus others.
  - Granularity: hourly (last 168 h), daily (last 60 days), monthly (last year). Updates about every 15 min; ~50 req/min shared rate limit; calls do not wake suspended computes.
  - Plans: Launch, Scale, Agent, Enterprise only. Docs state Free plan organisations get 403 Forbidden.
- https://neon.com/docs/introduction/plans (undated page): Free = 100 CU-hours/project/month, 1 GB storage/project (20 GB total), 5 GB public egress/project; Free projects at limit have compute suspended until next period; monitoring retention 1 day; metrics export is Scale only.
- Consequence: no documented free-plan way to read these via API. UNVERIFIED alternatives (Console-only usage view, per-project API endpoints such as project details/`logical_size`) were not read.

## 2. Cloudflare R2
- https://developers.cloudflare.com/r2/platform/pricing/ (Last updated Oct 30, 2026): free tier monthly 10 GB-month Standard storage, 1M Class A, 10M Class B; egress free; Infrequent Access not in free tier.
- https://developers.cloudflare.com/r2/platform/metrics-analytics/ (undated in fetch): GraphQL Analytics API datasets `r2OperationsAdaptiveGroups`, `r2StorageAdaptiveGroups`, `r2BandwidthUsageAdaptiveGroups`; max query range 31 days; requires `accountTag`; jurisdiction buckets prefixed (e.g. `eu_`).
- Token permission needed for GraphQL analytics: not stated on the pages read, UNVERIFIED.
- Class A/B count is read from operations dataset (grouping by action type); the exact action-to-class mapping was not read, UNVERIFIED.

## 3. Oracle Cloud Always Free
- https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm (modified 2026-06-12): idle if over 7 days all true: CPU p95 < 20%, network < 20%, memory < 20% (memory only for A1 shapes). Page does not mention Usage API.
- https://docs.oracle.com/en-us/iaas/Content/Monitoring/Concepts/monitoringoverview.htm (modified 2026-09-04): namespace `oci_computeagent`; query via `SummarizeMetricsData`; MQL statistic `percentile(0.95)`; e.g. `CpuUtilization[5m]{resourceId = "<ocid>"}.percentile(0.95)`. The CLI example on the page was labelled by the fetch as not from the page; verify flags.
- https://docs.oracle.com/en-us/iaas/Content/Compute/References/computemetrics.htm (content ~2025-03, processed 2026-02): `CpuUtilization`, `MemoryUtilization`, `NetworksBytesIn`, `NetworksBytesOut` in `oci_computeagent`. Needs Oracle Cloud Agent Monitoring plugin enabled and a public IP or service gateway.
- https://docs.oracle.com/en-us/iaas/Content/Identity/Reference/monitoringpolicyreference.htm: `metrics` verbs: inspect (`ListMetrics`), read (adds `SummarizeMetricsData`). `where target.metrics.namespace='oci_computeagent'` restricts namespace.
- https://docs.oracle.com/en-us/iaas/Content/Identity/Reference/corepolicyreference.htm (processed 2026-10-27): `ListInstances` and `GetInstance` need `read instances` (INSTANCE_READ). Note responses include user metadata.
- Candidate least-privilege policy (assembled from the above, not an Oracle-published example): 
  - `Allow group FinOpsReader to read instances in compartment <name>`
  - `Allow group FinOpsReader to read metrics in compartment <name> where target.metrics.namespace='oci_computeagent'`
  - Network-in/out may sit in `oci_vcn` namespace too: UNVERIFIED (not read), so the namespace condition could block needed metrics.
  - Whether a user (not just group) policy and the API-key auth setup work identically: UNVERIFIED.
- https://docs.oracle.com/en-us/iaas/Content/Billing/Concepts/costanalysisoverview.htm (modified 2026-08-15): Usage API `RequestSummarizedUsages`; granularity HOURLY (max 36 h)/DAILY (90 d)/MONTHLY (12 m); needs one of USAGE_REPORT_READ/MANAGE or USAGE_ANALYSIS_READ/MANAGE; page gives `read usage-report in tenancy` for Cost Analysis. Always Free coverage not stated: UNVERIFIED. Policy is tenancy-scoped on the page, so a one-compartment limit for it is UNVERIFIED.

## 4. GitHub
- https://docs.github.com/en/rest/billing/usage (undated, API version 2026-03-10): user endpoints `GET /users/{username}/settings/billing/{usage, usage/summary, premium_request/usage, ai_credit/usage}`; user needs fine-grained PAT (or GitHub App user token) with read "Plan" user permission. Org endpoints need read "Administration" org permission. Total usage report requires enhanced billing platform. Summary endpoints are public preview. Page frames user endpoints around Copilot; applicability to Actions metering on a personal account: UNVERIFIED.
- https://docs.github.com/en/billing/concepts/product-billing/github-actions (undated): standard GitHub-hosted runners in public repos are free; artifact storage 500 MB on Free (shared with Packages); cache 10 GB/repo (separate).
- https://docs.github.com/en/billing/concepts/product-billing/github-packages (undated): public packages free; GHCR storage and bandwidth "currently free" with at least one month notice before change; private quota 500 MB / 1 GB transfer on Free.
- workflow_dispatch: https://docs.github.com/en/rest/actions/workflows#create-a-workflow-dispatch-event (undated): `POST /repos/{owner}/{repo}/actions/workflows/{workflow_id}/dispatches`, fine-grained token needs Actions: write, `ref` required, max 25 inputs, page documents 200 with run ID.

## 5. New Relic (free plan)
- https://newrelic.com/info/pricing (updated 8/20/2026): free tier 100 GB/month ingest (ingest stops at limit, alert at 85%); 1 full platform user plus unlimited basic users (ingest, query, dashboards, alerts); no credit card; perpetual.
- https://docs.newrelic.com/docs/accounts/accounts-billing/new-relic-one-pricing-billing/usage-queries-alerts/ (undated): `NrConsumption` (hourly detail), `NrMTDConsumption` (month-to-date approximation, built from NrConsumption); free to query. Example: `FROM NrMTDConsumption SELECT latest(GigabytesIngested) WHERE productLine = 'DataPlatform'`; MTD data lags ~3 h. Role needed to query: not stated.
- https://docs.newrelic.com/docs/apis/intro-apis/new-relic-api-keys/ (undated): user key required for NerdGraph (tied to a user; `NRAK-`); license key for ingest; Metric/Event API listed under Insights insert key "not recommended", license key preferred. Which user type may create a user key: page does not name a role. https://docs.newrelic.com/docs/apis/nerdgraph/examples/use-nerdgraph-manage-license-keys-user-keys/ gives the `apiAccessCreateKeys` mutation but no role. So "free account can create a user API key" is UNVERIFIED in docs (the free full platform user is the likely creator, inference only).
- Metric API: https://docs.newrelic.com/docs/data-apis/ingest-apis/metric-api/report-metrics-metric-api/ (undated). POST `https://metric-api.newrelic.com/metric/v1` (US), `https://metric-api.eu.newrelic.com/metric/v1` (EU). Headers `Api-Key` (license key), `Content-Type: application/json`. Body: JSON array of `{ "metrics": [ {name, type gauge|count, value, timestamp, attributes, interval.ms for count} ] }`, optional `common` block. <1 MB; timestamps older than 48 h or >24 h ahead dropped.
- Event API: https://docs.newrelic.com/docs/data-apis/ingest-apis/event-api/introduction-event-api/ (undated). POST `https://insights-collector.newrelic.com/v1/accounts/events` (US); EU host `insights-collector.eu01.nr-data.net` (path assumed identical, the page listed host only, UNVERIFIED path). Header `Api-Key` = license key (user keys rejected); JSON array of objects each with `eventType`; flat attributes only; 1 MB; 100k POSTs/min/account; gzip recommended.
- OTLP: not read, UNVERIFIED.

## 6. Notification channels on free plan (Part B Q6)
- https://docs.newrelic.com/docs/alerts/get-notified/destinations/ (undated): types include Webhook (workflows), Email, Slack, PagerDuty, Jira, ServiceNow, Teams, EventBridge, Mobile Push. No plan restrictions stated.
- https://docs.newrelic.com/docs/alerts/get-notified/notification-integrations/ (undated): webhook sends HTTP POST, JSON default, Handlebars-templated customizable payload, custom headers, Basic/Bearer auth; invalid JSON cannot be saved. Only stated free-vs-paid difference: email destination max 5 addresses (free) vs 150.
- https://docs.newrelic.com/docs/alerts/admin/rules-limits-alerts/ (undated): destination limits (WEBHOOK 10K), no free-specific limits except email.
- Docs do not say webhooks are restricted on free, but also do not explicitly confirm they are available on free: treat as likely, UNVERIFIED. Posting to Telegram would target `https://api.telegram.org/bot<token>/sendMessage` with JSON `chat_id` and `text` in the template: composition is an inference; the bot token would sit in the URL, so URL-secret handling is UNVERIFIED.

## 7. Terraform/OpenTofu provider (Q7)
- https://docs.newrelic.com/docs/infrastructure-as-code/terraform/terraform-intro/ (undated): provider uses a user key (`NRAK-`), `account_id`, `region` US/EU/JP. States Terraform can provision dashboards and alerts; example `newrelic_nrql_alert_condition`. No plan requirements or limits stated; free-account use not confirmed. Dashboard count limits: UNVERIFIED (not found). Alert condition limits: 4K conditions/account, 1,000/policy, 10K policies (rules-limits page above); no free-specific numbers. OpenTofu compatibility: UNVERIFIED (not read).

## 8. Cloudflare Workers (Q8)
- https://developers.cloudflare.com/workers/platform/limits/ (undated in fetch): Free: 100,000 requests/day, 10 ms CPU per HTTP request, 50 subrequests/invocation, 6 simultaneous connections, 5 cron triggers per account (paid 1,000), 100 Workers; Cron Triggers capped at 15 min duration.
- https://developers.cloudflare.com/workers/configuration/cron-triggers/ (Last updated Nov 18, 2026): `* * * * *` allowed (every minute); UTC; changes may take up to 15 min to propagate.
- https://developers.cloudflare.com/workers/platform/pricing/ (Last updated Nov 18, 2026): Free CPU 10 ms per invocation; the 15-min CPU figure for cron is listed under paid Standard only, so Free cron CPU = 10 ms (the fetch's inference; verify). Payment method: not stated.
- Outbound `fetch` to the GitHub REST API (workflow_dispatch) and New Relic ingest from a Worker: no page read says it is blocked, and the subrequest limit applies (50); an explicit docs statement was not read, UNVERIFIED. Needs a `User-Agent` header for GitHub (not verified here).
- Payment method for R2: https://developers.cloudflare.com/r2/get-started/ (Last updated Nov 12, 2026) says an R2 subscription is required and to "Complete the checkout flow"; it does not explicitly say a payment method is required. Billing FAQ (Last updated Nov 13, 2026) does not say either; usage within free tier shows $0.00 on invoices. So whether a card is needed for R2 is UNVERIFIED. Workers free plan: UNVERIFIED.

## 9. Telegram Bot API (Q9)
- https://core.telegram.org/bots/faq (undated): about 1 message/second per chat (bursts allowed, then 429), about 20 messages/minute per group, about 30 messages/second bulk. A few messages a day is far below these.
- https://core.telegram.org/bots/api (latest entry seen: Bot API 10.3, August 24, 2026) and method page sendmessage: `chat_id` accepts "username of the target ... channel in the format @username"; `text` 1-4096 characters after entities parsing.
- Admin rights to post in a channel: not stated on the pages read (api/rights only lists a `post_messages` admin flag with no description). UNVERIFIED from docs.

## Verified vs unverified
Verified (read on page):
- Neon Consumption API exists, 15-min freshness, paid plans only; Free gets 403.
- R2 free tier amounts and GraphQL datasets (31-day query range).
- OCI idle criteria (7 days; CPU p95, network, memory <20%), `oci_computeagent` metrics, `read metrics` for SummarizeMetricsData, `read instances` for Get/ListInstances, Usage API shape.
- GitHub: public-repo standard runner minutes free, GHCR currently free, artifacts 500 MB on Free, billing REST endpoints and token permissions, workflow_dispatch needs Actions write.
- New Relic: free tier 100 GB, NrConsumption/NrMTDConsumption, Metric and Event API endpoints and payload shapes, user key vs license key roles, webhook JSON template customization.
- Workers Free: 5 cron triggers, per-minute cron allowed, 50 subrequests, 10 ms CPU, 100k requests/day.
- Telegram rate limits, `chat_id` @channelusername, 4096-char text.

UNVERIFIED:
- Any free-plan-compatible way to read Neon usage by API.
- Cloudflare token permission for GraphQL analytics; Class A/B mapping; payment method requirement for R2 and Workers.
- Free New Relic account creating a user key; webhook availability explicitly on free; dashboard count limits; OpenTofu use; OTLP; EU Event API path.
- OCI: `oci_vcn` namespace for network metrics; Usage API with Always Free and compartment-limited policy.
- GitHub: whether the user billing endpoints return Actions/artifact/package usage for a personal free account; reading artifact storage totals.
- Telegram: bot admin requirement for channel posting (docs read did not state it).
- Worker calls to GitHub/New Relic (no explicit docs statement read).
