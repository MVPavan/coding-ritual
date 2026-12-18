<!-- Citation excerpt, not a verbatim capture. Source: https://claude.com/resources/articles/how-to-manage-costs-and-demonstrate-roi-for-claude-code-on-google-cloud — retrieved 2026-12-18. Independent restatement; source wording only inside quotation marks. -->

---
title: "Manage costs and demonstrate ROI for Claude Code on Google Cloud"
url: "https://claude.com/resources/articles/how-to-manage-costs-and-demonstrate-roi-for-claude-code-on-google-cloud"
published: "2026-10-27"
retrieved: "2026-12-18"
section: "best-practices"
tags: [cost-governance, telemetry, opentelemetry, roi-metrics, spend-caps, model-defaults, google-cloud]
harness_surfaces: [tooling, eval]
status: "captured"
---

# Manage costs and demonstrate ROI for Claude Code on Google Cloud

## What This Article Is About
A platform-engineering guide (from a Google Cloud webinar) for governing Claude Code spend on Google Cloud through three levers — **control** (guardrails that guide rather than restrict), **track** (see where spend goes before the bill), and **prove** (map usage to ROI). Cost = tokens per task × model price; agentic work uses more tokens than chat, so model/task matching is the other major control.

## Detailed Summary & Key Patterns

**Toolbox.** Google Cloud native: per-project billing (dedicated Claude project), budgets and alerts, spend caps (preview, liftable), BigQuery billing exports, per-model/per-location per-minute quotas (requests, input, output tokens), provisioned throughput. The **Claude apps gateway**: self-hosted, shipped in the `claude` binary, runs in your project between Claude Code and Claude on Google Cloud; developers sign in via your IdP so every request carries verified identity → per-IdP-group model allowlists and spend caps per user/group/org by day/week/month.

**Lever 1 — Control (guide, don't restrict).** High-cost sessions are often high-value power users; waste sits in the "long middle" (e.g., Fable used for a daily routine Sonnet could do; forgotten scheduled tasks still running). Features: spend limits (group/org caps are per-developer defaults each member inherits, not a shared pool); in-CLI threshold warnings past 75% and 95%, HTTP 429 at the cap until reset or admin increase (scriptable via admin API — e.g., ticket-driven increases); **model defaults and allowlists** enforced server-side — "most people will stick to the model default", and switches are usually deliberate; gateway admin API. The key metric is **cost per task**, not price per token.

**Lever 2 — Track.** Claude Code OpenTelemetry metrics/events report usage and estimated cost broken down by **skill, plugin, agent and MCP server**, plus sessions, active time, lines of code, commits, PRs, tokens, cost by user/team/model; export via OTLP to Cloud Monitoring or other tools, or centrally via the gateway (which enables telemetry for signed-in developers and stamps verified email and IdP groups server-side). Attribute to cost centres with `OTEL_RESOURCE_ATTRIBUTES` (e.g., department, cost_center). Developers see their own spend in-CLI. BigQuery billing export filtered to Claude SKUs by model and token type. Dashboards: active developers, 24h sessions, tokens, blocked-at-cap requests (pair with a ticketing workflow). A Cloud Monitoring template and an OTel quickstart (Cloud Logging/Monitoring, partitioned BigQuery tables per event type — API requests, tool decisions, tool results, assistant responses, hook executions — with SQL for spend per developer/model, tool success/latency, hook wait time, per-turn/per-session analytics).

**Lever 3 — Prove.** Three dimensions: adoption/usage (activated users, DAU/WAU, depth, retention, power users — from OTel); satisfaction (pre/post rollout survey and check-ins: happiness, perceived time savings, confidence, friction); impact vs baseline. Starter impact metrics: **time** (PR cycle time open→merge, review turnaround), **effort** (review iterations per PR, comments and rework per PR), **volume** (PRs per engineer, deploy frequency, named bodies of work shipped with freed capacity). Baseline already exists in source control and tickets. **Define the unit of work:** count merged PRs of a defined class (Claude opens, a person decides to ship), labelled by type/ticket/Claude involvement; non-PR units (service cutover, incident closed at root cause) count as one finished thing where it lands.

**Native telemetry for ROI:** accept rate, lines modified, commits, PRs created, cost per unit of output, PRs per user; pair with logged events (tool decisions; user prompts are opt-in because they may be sensitive) to capture non-PR work (SRE incident troubleshooting, demo data). Claude Code's PR metric counts PRs created, not merged — correlate with GitHub/GitLab and trackers. Customer anecdotes: Delivery Hero overhauled 100 UI components in minutes vs a week; Shopify non-engineers build internal tools in minutes; Fifth Dimension writes 300K+ lines/month with 98% acceptance.

**Loop:** start with reasonable defaults (org-wide cap, default model, allowlist), refine by role/team as data comes in, report ROI to stakeholders.

## Harness Relevance (Hypothesis — Unverified Locally)
- Mostly enterprise cost governance; limited direct harness impact.
- **OTel usage broken down by skill/plugin/agent/MCP** could measure which of our skills actually get invoked and what they cost — useful evidence for skill curation (retire unused skills). Verify that the CLI version in use emits these attributes and whether local export is cheap to set up.
- **"Model defaults beat allowlists because people stick with defaults"** supports setting explicit per-role defaults in delegation rather than relying on the delegate to pick.
- **Define a unit of work** (one finished thing where it lands) parallels counting closed beads with evidence rather than commits.
- Overlap: none with GUIDE.md / `sources/anthropic/`.

## Source
- Canonical URL: https://claude.com/resources/articles/how-to-manage-costs-and-demonstrate-roi-for-claude-code-on-google-cloud
