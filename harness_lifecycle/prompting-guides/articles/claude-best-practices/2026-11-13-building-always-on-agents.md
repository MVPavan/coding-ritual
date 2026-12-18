<!-- Citation excerpt, not a verbatim capture. Source: https://claude.com/resources/articles/building-always-on-agents — retrieved 2026-12-18. Independent restatement; source wording only inside quotation marks. -->

---
title: "Building always-on agents"
url: "https://claude.com/resources/articles/building-always-on-agents"
published: "2026-11-13"
retrieved: "2026-12-18"
section: "best-practices"
tags: [always-on-agents, event-inbox, timers, memory, permissions, deferred-tool-calls, outbox, managed-agents]
harness_surfaces: [cos, memory, tooling]
status: "captured"
---

# Building always-on agents

## What This Article Is About
William Hu (Anthropic) breaks down the architecture behind "always-on" agents — stateful, proactive agents that keep context across sessions and act without direct supervision. They run the same core agent loop as any agent; what differs is the surrounding architecture of five primitives: event inbox, timers, memory, permissions, and outbox. Written for a custom build (Messages API / Agent SDK), with notes on what Claude Managed Agents provides.

## Detailed Summary & Key Patterns

**Why now.** Better judgement (intent, when to check in) and cheaper intelligence, especially on long horizons: on one long-horizon coding benchmark Opus 5.5 cost 78% less per solved task than Opus 5 (vs 40% less on typical workloads).

**The cycle.** "Always-on" is a UX description: brief **runs** separated by long sleep. A run receives an event, does the task, saves what happened; it executes inside a **session** (transcript of messages/tool calls).

**1. Event inbox.** A durable list (usually a DB table) all sources write to, so one worker can start runs without losing or duplicating events. Direct source→agent calls cause competing concurrent runs and lost events on crash. Minimal form: event table, handler (HTTP endpoint) that writes, worker (background service) that reads. Track status per event; dedupe on source IDs; start with one inbox per user. Continuation events (user reply) resume an existing session; others start new ones. Best practices: acknowledge quickly (webhook providers treat slowness as failure; do deep checks like prompt-injection screening inside the run); **the inbox is the source of truth** — workers pull pending events first so a crashed run can be retried; **only one active worker per inbox** — new mid-run events go to the next run, are folded in, or interrupt/restart; batch pending events (several user messages → one reply).

**2. Timers.** Follow-ups (self-set deadlines, e.g., check on a reply) and schedules (recurring cadence). Separate durable store from the inbox (inbox holds only ready work). A scheduler polls at a fixed interval: find due timers; mark follow-ups done; advance schedules to next occurrence; append an event to the inbox and wake the worker. Build it or use a durable execution engine.

**3. Memory.** Own durable store; Claude Code auto memory and the Messages API memory tool use a directory of files — map it to DB/object storage so it outlives workers. Rule: **store only what the agent can't look up again; save pointers to things in other systems** (e.g., issue tracker). Types: user instructions (own file, loaded every run, since the user isn't there to steer); user notes (role, preferences, corrections; one file growing into several small files with only an **index** loaded at start and details pulled on demand); past messages (avoid repeating — separate file or worker loads the last few); task progress (one progress file per ongoing task — done and remaining — index loaded at start). Optional "dreaming": reviewing past sessions to curate memories, replace stale entries and find cross-run patterns. Context overhead (system prompt, tools, memory) recurs every run — keep it lean, use prompt caching. Long sessions: compact or start new; both lose detail, so persist what matters to memory as you go.

**4. Permissions** (highest risk: unattended runs hold user access). Credential **proxy** outside the agent's environment injects real credentials into outgoing requests; **auto mode** classifiers block dangerous actions so Claude finds safer routes, with user review for the most important decisions; **deferred tool calls** — a hook defers the call, the run ends with the session saved mid-call, the request is shown to the user (e.g., an MCP Apps interactive card), and the answer returns as an inbox event that resumes the session; meanwhile the worker handles other events.

**5. Outbox.** Users get outcomes, not live step streams. A run ends by sending to the outbox, deciding nothing needs sending, or deferring a tool call. A plain "send" tool often suffices; a formal outbox (table + dispatcher) is for pacing and error recovery. **Tune message volume with evals** — too many is noise, too few misses things; "start quiet" and earn attention over time.

**Summary table:** inbox (ready events; DB table; worker), timers (follow-ups/schedules; separate store; scheduler), memory (what can't be looked up; files on durable storage; agent), permissions (proceed/block/wait; credential proxy + classifiers + deferred calls; applied in-run), outbox (pending outgoing messages; table; dispatcher).

**Assembled cycle:** event → worker → run in new/existing session → read memory → act within permissions → update memory → outbox → dispatcher → user; runs can set timers; user replies return as inbox events.

**Managed Agents option:** hosted (or self-hosted) memory stores with sync, versioning, optional read-only mode (important when processing external content), dreaming in research preview; "brain decoupled from hands" — harness, sandbox and session log separate, so a failed sandbox is replaced and a failed harness resumes from the last logged event; vault for credentials, permission policies and deferred calls; scheduled deployments for schedule timers (follow-up timers, inbox and outbox still yours).

**Single vs multi-agent:** start single; split only when breadth justifies the tokens.

## Harness Relevance (Hypothesis — Unverified Locally)
- **Strong match for the planned chief-of-staff / long-lived COS.** The five primitives map onto existing pieces: inbox ≈ bead-mirror digest + `bd ready`; timers ≈ `wake`/scheduled tasks; memory ≈ auto-memory index + topic files (our MEMORY.md is already "index loaded, details on demand"); permissions ≈ AGENTS.md authority + `request_secret`; outbox ≈ the summary-only report back to the owner.
- **"One active worker per inbox"** matches our single-orchestrator memory and suggests an explicit lock to prevent two COS sessions acting on the same bead queue.
- **"Memory holds only what can't be looked up; pointers otherwise"** matches our memory rules (don't save what the repo records) — confirms the design.
- **Per-task progress file with index** ≈ bead notes with `plan:` pointer and resume line.
- **Deferred tool call pattern** (end run, persist, resume on answer event) is the right model for owner decisions (`-l human` beads + `bd human respond`) rather than blocking a session.
- **Start quiet; tune notification volume with evals** — relevant for COS digests to the owner.
- Overlap: none in GUIDE.md / `sources/anthropic/`.

## Source
- Canonical URL: https://claude.com/resources/articles/building-always-on-agents
