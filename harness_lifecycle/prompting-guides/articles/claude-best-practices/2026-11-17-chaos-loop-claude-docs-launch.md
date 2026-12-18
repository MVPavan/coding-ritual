<!-- Citation excerpt, not a verbatim capture. Source: https://claude.dev/blog/chaos-loop-claude-docs-launch/ (site markdown: https://claude.dev/blog/chaos-loop-claude-docs-launch.md) — retrieved 2026-12-18. Independent restatement; source wording only inside quotation marks. -->

---
title: "Using a \"chaos loop\" to harden the Claude Docs launch: 60 server errors across billions of requests"
url: "https://claude.dev/blog/chaos-loop-claude-docs-launch/"
published: "2026-11-17"
retrieved: "2026-12-18"
section: "best-practices"
tags: [long-running-loops, load-testing, telemetry, legibility, invariants, coordinator-subagents, approval-gates, cost]
harness_surfaces: [cos, worker, tooling]
status: "captured"
---

# Using a "chaos loop" to harden the Claude Docs launch

## What This Article Is About
Vivek Nair describes hardening the Claude Docs backend for launch by leaving a Claude Code coordinator session running for about two weeks on a production-mirroring staging cluster, deliberately breaking it at launch scale and fixing what fell over. The two keys: a chaos loop at launch scale, and making the system "legible to Claude" so telemetry traces cleanly to code. Outcome: 4.6M+ docs in the first six days, 60 server errors across 2B requests, no rollbacks, ~50 pods.

## Detailed Summary & Key Patterns

**Results.** Proof-of-concept on one node for a few thousand internal users three weeks before launch (Sept 16, 2026). By Sept 22: over 4.6M docs, 2B requests, 60 server errors, zero rollbacks, ~50 memory-optimised pods. First million docs in ~30 hours; prod rolled 629 times in September without a rollback. Model: an internal research model "roughly comparable to Claude Fable 5.2" — newer models hold a goal for weeks.

**The chaos loop.** From Sept 4, Claude drove a staging cluster at 1M+ synthetic docs/day and broke components on purpose. Setup: a long-running Claude Code session as **coordinator** handing most work to sub-agents (~11 concurrently in the busiest week, 30 at peak); it also consulted other infra teams' agents via an internal Claude Tag through the Slack MCP to check the scaling approach for known pitfalls. Deliberately paranoid scenarios: 10M docs/day; 22,000 simultaneous reconnects; one hot doc with hundreds of viewers; a server killed mid-load; database stalls. Iteration: harness saturates a feature → Claude reads telemetry (Datadog MCP) → short menu of options + recommendation → human picks → Claude writes the change → **Claude reviews it in a separate session** → human approves → deploy to staging → rerun. Easy-to-undo changes were deployed and retested directly. Every DB query reported its name and rows scanned vs returned, so bad queries were visible.
- **Approval boundary set up front:** anything hard to undo (DB schema, key layout, how docs are stored/materialised) required a stop with options and a recommendation.
- **Two invariants** held throughout: docs open almost instantly, even with long history; an acknowledged edit must provably persist.

**Legibility to Claude.** Following "raise the altitude": ask for the outcome (crash-free app), not individual tasks — which requires Claude to fetch its own signals and run a harness that reproduces and checks.
- *Diagnostic loop:* Claude added missing telemetry each iteration instead of humans adding it after breakage. Memory example: a large doc used ~3GB/pod; first fix (shrink a cache) was disproved by the next run (memory was in a dependency's cache) and dropped; finer profiling found each keystroke copied the doc into several structures (MBs each); switching to copy-on-write brought it to ~180MB after ~3 days, cutting the pod estimate from 500+ to ~50.
- *Legible technology:* Rust (no GC, so memory lives in structures the team defined and changes show next iteration; GC adds schedule-driven noise to the hillclimb signal) and minimal dependencies, vendoring the few needed so they can be read and measured. Rust's difficulty for humans matters less since Claude writes it well. Not a controlled bake-off vs Go.

**Launch week.** Seven of ten rehearsed scenarios occurred in production; fixes were already shipped behind runtime flags, so pressure was handled by flipping flags.

**Why now.** Older models read telemetry fine but after 10–20 iterations drifted from the objective ("goal drift") and needed restating; newer models held all invariants across many compactions without repetition. Vercel reported a similar supervised loop making Turborepo up to 96% faster.

**Cost.** ~$125,000 of inference at Fable 5.2 list price from late August to launch (estimated ~6 engineer-months of prior-era work), mostly telemetry reading, proposals, fixes and reviews; about half was learning the process. For a small stack (a couple of k8s nodes + Postgres) the author estimates (untested) $3,000–$10,000 for a similar two-week push.

**Recipe:** give Claude telemetry via an observability MCP; have it write a load script at 10× real traffic that also kills instances, stalls the DB and deploys mid-spike, then keep fixing; choose a stack Claude can measure easily; write down key invariants up front; for hard-to-undo changes, stop and offer options with a recommendation. If coordinator + sub-agents burn too many tokens, a single agent also works.

## Harness Relevance (Hypothesis — Unverified Locally)
- **Pre-declared approval boundary (hard-to-undo → stop with options + recommendation)** and **written invariants handed to the agent at start** is a clean template for COS autonomous runs; compare with `autonomous-run`/`wake` playbooks and the AGENTS.md authority section.
- **Separate-session review before deploy** inside the loop mirrors our implementer → independent reviewer split.
- **Agent adds missing telemetry each iteration** — for long COS runs, the analogous move is letting workers add diagnostic output to scripts/checks they rely on.
- **Legibility as a design criterion** (prefer tools/stacks whose signals trace to our own code) supports our preference for deterministic scripts with clear outputs over opaque tooling.
- **Goal drift is reduced in current models**; this supports dropping goal-restatement rituals from long-run playbooks (test: long run with and without periodic restatement).
- **Cost transparency** — useful calibration for our time/cost estimate memory.
- Overlap: none in GUIDE.md / `sources/anthropic/`.

## Source
- Canonical URL: https://claude.dev/blog/chaos-loop-claude-docs-launch/
