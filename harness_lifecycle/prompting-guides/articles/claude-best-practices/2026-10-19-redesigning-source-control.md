<!-- Citation excerpt, not a verbatim capture. Source: https://www.anthropic.com/engineering/redesigning-source-control — retrieved 2026-12-18. Independent restatement; source wording only inside quotation marks. -->

---
title: "Redesigning source control at Anthropic"
url: "https://www.anthropic.com/engineering/redesigning-source-control"
published: "2026-10-19"   # date from the claude.com Best practices listing; the page itself carries an "Updated October 15" note, so the original post date may be earlier
retrieved: "2026-12-18"
section: "best-practices"
tags: [source-control, monorepo, agent-scale-infrastructure, scion, adversarial-review, superfans, merge-queue]
harness_surfaces: [tooling, cos]
status: "captured"
---

# Redesigning source control at Anthropic

## What This Article Is About
An Anthropic engineering post on Scion, an in-house version control system that replaced git for Anthropic's monorepo in five months. Thesis: with Claude writing code, the bottleneck shifts to developer infrastructure built for human scale (source control, builds, CI). Merges grew from ~2,500/day (May 2026) to 30,000+/day (September). The post explains the design principles for "agent-scale" source control, how Scion works, and lessons about engineering with Claude.

## Detailed Summary & Key Patterns

**Why git strained.** Main-branch history ~100 GB; compressed working copy 25+ GB; ~25M checkouts/day for CI alone (naively 600+ PB/day of git traffic). Shallow/sparse clones, promisor remotes, several hundred internal git mirrors and blob-storage seeds bought time but grew harder to operate (seeds lagged main; history-dependent ops on partial clones needed care). Insight: like most companies they used git centrally, and nearly all clients (agents, jobs) are always online — git's offline/decentralised strengths were working against scale.

**Principles** (informed by Google Piper and Meta Sapling/Mononoke): clients always online; client–server asymmetry (server does history, blame, commits, merges, rebases; client keeps a bounded object cache and lays out files); every client query also exposed as an API, so jobs often need no local repo (enabling automated bisect/revert pipelines); everything horizontally scalable, no fully materialised repo anywhere, no packfiles or repo maintenance; commits cheap, incremental, lock-free, server-side, scaling with change size; refs discouraged except main/release (global state is a scaling hazard); working copy optional and sparse/virtualised by design — many reads and writes via API.

**How it works.** Unit = "changeset" in a write-ahead log: changed files relative to first parent + content-addressed pointers to compressed blobs; created server-side, instantly global; refs moved by compare-and-swap on a single Spanner row, separate from changeset creation. "Derived data" (blame, path history, commit-graph skip lists, copy-detection and path-search indices) defined recursively from parents via one generic mechanism — easy to add types, choose eager vs lazy computation, optimise without client changes. Servers are effectively caches over immutable content-addressed data. Client protocol requests specific wanted trees/blobs recursively (no "what I have" negotiation, no giant packfile; resumable; sparse/virtual for free). Tiers: per-node `scion-daemon` (from periodic snapshot) → regional `scion-cache` (streams from memory in daemon disk format, no delta compression) → authoritative `scion-server` (Spanner/cloud storage); identical RPCs at every tier but strictly enforced tiering to isolate failure domains. Each tier >99% cache hit rate. Results: infrastructure footprint 200× smaller than git mirroring (CPU/memory); checkouts seconds instead of minutes (two orders of magnitude); CI gained 25% CPU capacity.

**Lessons.**
- An early internal Claude Mythos Preview, asked with no further instructions to rewrite the handwritten git→Scion ingestion prototype, produced a version using 20× less memory and 4× faster while preserving implicit ordering and data-structure invariants.
- **Small teams, fast:** seven people built Scion, the Antique code-review tool and half a dozen related systems and migrated in five months while daily merge volume grew 10×.
- **Engineers' work changes:** all rate Claude better at writing code than themselves, but they supply system-level understanding and design trade-offs; often their role was to tell Claude "no" — agents sometimes violate core constraints to satisfy a pattern that should never have been allowed (e.g., systems brute-forcing merge time by linearly scanning the commit log instead of asking the review tool). **Adversarial review is effective but can be myopic**: one review was over-defensive about trusting another internal service, leading Claude to add excessive validation and complexity — engineers had to steer away from over-engineering for hypothetical concerns. Humans review every change for **intent**, not every line.
- **Quality up:** hermetic simulations of every non-trivial interaction, fuzzing, sophisticated rate limiting; Claude found algorithmic optimisations (e.g., an ancestry query missing an index) that would take experts days.
- **Security:** per-repo and per-directory access control within a monorepo; review tooling expresses semantic approval constraints (comment-only vs sensitive logic changes).
- **Operations: "superfans"** — Claude Tag instances each obsessively watching one component's telemetry and logs in its own Slack channel (daemon, cache, merge queue), catching subtle novel issues that make traditional alerts "seem one-dimensional".
- **Rethinking priors:** a global-lock merge queue doesn't fit agent scale (hundreds or thousands of merges during a test run); they invested in post-merge and pre-deploy automated testing, accepting concurrent conflicts that Claude fixes faster than humans notice them.

**Ecosystem.** Scion is not a general git replacement (only for enormous monorepos or agent swarms; needs bespoke review/search/CI). They expect these problems to become common within 6–12 months and suggest git-compatible moves: server architectures distinct from clients, comprehensive (ideally standardised) server-side RPCs, revised negotiation, composable sparse/shallow features — in partnership with GitHub, GitLab and OSS.

## Harness Relevance (Hypothesis — Unverified Locally)
- Infrastructure-scale content; little direct applicability to a single-repo harness.
- **"Adversarial review can be myopic → over-engineering for hypothetical concerns"** is directly relevant to our Sol reviewer loop: our memory already says decline governance findings and judge each finding; this is external evidence for that triage step. Worth a line in the `review` skill: weigh hypothetical-risk findings against complexity cost.
- **Humans review intent, not every line** aligns with how the COS should review delegate output.
- **Telling Claude "no" when it violates a core constraint to fit a pattern** — supports recording core constraints in `.repo-context/invariants.md` so reviewers can cite them.
- **"Superfan" agent per component** — a possible pattern for COS monitors (e.g., one watcher per workstream digest), though our single-orchestrator rule argues against many long-lived agents.
- Overlap: none with GUIDE.md / `sources/anthropic/`.

## Source
- Canonical URL: https://www.anthropic.com/engineering/redesigning-source-control
