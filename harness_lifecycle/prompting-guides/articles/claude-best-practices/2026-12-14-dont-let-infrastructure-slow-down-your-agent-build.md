<!-- Citation excerpt, not a verbatim capture. Source: https://claude.com/resources/articles/dont-let-infrastructure-slow-down-your-agent-build — retrieved 2026-12-18. Independent restatement; source wording only inside quotation marks. -->

---
title: "Don't let infrastructure slow down your agent build"
url: "https://claude.com/resources/articles/dont-let-infrastructure-slow-down-your-agent-build"
published: "2026-12-14"
retrieved: "2026-12-18"
section: "best-practices"
tags: [enterprise-agents, infrastructure, evals, observability, mcp-gateway, frozen-data, self-improving-loop]
harness_surfaces: [eval, tooling, memory]
status: "captured"
---

# Don't let infrastructure slow down your agent build

## What This Article Is About
A "Notes from the Field" piece by Anthropic forward deployed engineers (author Alexander Bricken). Claim: enterprise agent projects are rarely slowed by the agent itself but by surrounding infrastructure owned by several teams. It defines a production-ready stack, explains each component with a worked accounts-payable example, and lists what to request in week one.

## Detailed Summary & Key Patterns

**Definition.** Production-ready = reaches systems through one governed route, records a transcript of every run, and has quality eval results on realistic business data.

**Evidence.** 14 of 15 FDEs surveyed said needed infrastructure was missing at project start; data access took ~5 months on one project, production MCP servers ~2 on another. Of ~1M agent tool calls on the public API, almost half were software engineering; finance, sales and customer service each only a few percent — software teams already have readable code, a place to run, and tests.

**Sample project.** An invoice-exception agent for a manufacturer's accounts payable: reads invoice, purchase order and goods receipt, looks up contract terms, decides a cause (missing receipt, freight charge, duplicate) and proposes a resolution. Distinction: a single call is tested by comparing outputs; a workflow step by step; an agent needs tools, data behind them, and a way to check what changed.

**The stack and what breaks without each piece:**
1. **Backend access and capacity** — APIs to each system (owner's work; can take months). Capacity is often overlooked: rate limits sized for humans clicking, not concurrent agent calls. Talk to owners, estimate peak load, load-test before the first production run.
2. **Test case schema and data intake** — evals on realistic data through the same gateway/runtime as production; they set the bar for "hillclimbing". Experts can't verbalise career judgement on request, but can look at one case and say why the agent is wrong (e.g., small overages from a supplier are always freight). Showing experts real examples is the most reliable way to turn knowledge into rules. 20–50 tasks from real failures remains a good start, but complex agents need realistic data. Agree a schema early (an improvised one for the first five cases usually gets redone); give experts an approved submission channel; merge historical and handwritten cases into one coherent set. Every closed business case is a worked example (input + human decision) — frozen, time-stamped replicas of only the tables the process reads/writes; agree refresh cadence and visibility with data owners; PII may require staying inside the customer network. During runs, **hide each case's resolution and anything recorded after it** so the agent can't look up the answer.
3. **MCP gateway** — without it every system is a separate integration, credential, security review and audit log, and switching eval→prod means reconfiguring each connection. A gateway gives one authenticated endpoint, per-environment credentials (from a secrets vault, fetched at runtime), per-tool authorisation, call logging, and routing to frozen copy vs production by credential. Serves every AI tool in the company and becomes a single logging point. Tool quality still decides agent quality.
4. **Agent runtime** — laptop runs don't scale (100 cases × 5 trials = 500 runs), state is fragile, results unreproducible, and the tested environment differs from production. Pin the harness, containerise, set network policy and resource limits, route egress through the company proxy. Claude Managed Agents is the buy option.
5. **Observability platform** — without it failures can't be explained or fixed. Store every transcript (tool calls, results, decisions) durably and searchably with test-case/real-data IDs and all versions. Expert review page: one test case, agent answer, expected answer and transcript on one page; mark right/wrong with a reason — improvement speed depends on how easily an expert traces a failure to business logic. Anecdote: summaries said "some data wasn't available"; traces showed the fetch tool failed every call because an input key needed trimming — a one-line fix. Transcripts enable **self-improving loops**: a second agent clusters failure modes across transcripts, turns the top ones into evals, hillclimbs the first agent; keep a **holdout set** out of the loop to detect overfitting. Transcript storage needs compliance decisions (location, access, retention); host the review page inside the network with SSO.
6. **Evaluation harness** — without it, evals are hand-run into spreadsheets, unscalable and incomparable. Loads cases, starts trials on the runtime, runs graders, writes results to observability; agent side effects go to a log the graders check; runnable with **one command**. Build it on synthetic data in parallel with the rest; reuse as regression on any model/prompt/tool change; sample production runs into new test cases; refresh frozen copy and cases when the process changes; experts periodically check graders still score correctly.
7. **Release CI/CD** — run newly tagged agent versions against regression evals, promote only above threshold.
Security/governance/compliance apply but are usually settled at initial Claude adoption.

**Week-one request table** (what, owner, blockers): production data read access (BU IT/platform; approvals); backend APIs + rate limits + a load-test replica (system owners); agreed schema + 5 expert-written cases (sponsor, experts, governance); MCP gateway with separate eval/prod identity and route (platform, security); sandboxed runtime + harness (platform, security review of egress); transcript storage, access/retention policy, hosting (compliance, platform); a named engineer for the eval runner and first graders (agent team); written security/privacy/audit requirements before design.

**Readiness questions:** realistic data without touching prod? identical inputs a week apart? does eval→prod need an agent change? can a non-author start a full eval? approved deploy location with reviewed network policy? can you open last week's failed transcript and name the agent version? do experts know how many cases, format, deadline? requirements in writing? known traffic capacity per system?

**Ownership split:** agent team owns eval harness + observability; system owners own MCP servers and capacity; security/governance own access and retention; business owns the test set and expert review time.

**When you don't need all this:** still validating the use case (prototype on mock data — a realistic demo persuades more than diagrams, and Claude works backwards well from prototypes); single model call with no tools (spreadsheet + script); agent only reads static docs (use Claude Code etc.); quick low-risk wins (scheduled tasks). Prioritise value: pick a few real use cases to decide and validate platform work rather than building a holistic platform first.

## Harness Relevance (Hypothesis — Unverified Locally)
- **Transcript + version stamping** is the backbone of any self-improvement loop; our `evals/` results should record harness/skill version (git SHA) alongside each run so a failure can be traced to "the version that produced it". Check whether current eval outputs carry that.
- **Hide post-resolution data** maps to eval hygiene for our reproducers: fixtures must not leak the fix (e.g., future commits) into the agent's view.
- **Holdout set** for any hillclimb over skills (the `hillclimb` playbook) to detect overfitting — verify the playbook requires one.
- **Expert one-page review** (case, answer, expected, transcript, verdict+reason) is a good shape for our owner-review queue of eval failures.
- **"One command to run evals; a non-author can start it"** — readiness test for our eval harness.
- Overlap: none in GUIDE.md / `sources/anthropic/`.

## Source
- Canonical URL: https://claude.com/resources/articles/dont-let-infrastructure-slow-down-your-agent-build
