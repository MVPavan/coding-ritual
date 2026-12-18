<!-- Citation excerpt, not a verbatim capture. Source: https://claude.dev/blog/safely-scaling-multi-agent-teams-with-fable-5-2/ (site markdown: https://claude.dev/blog/safely-scaling-multi-agent-teams-with-fable-5-2.md) — retrieved 2026-12-18. Independent restatement; source wording only inside quotation marks. -->

---
title: "Safely scaling multi-agent teams with Claude Fable 5.2"
url: "https://claude.dev/blog/safely-scaling-multi-agent-teams-with-fable-5-2/"
published: "2026-11-09"
retrieved: "2026-12-18"
section: "best-practices"
tags: [multi-agent, coordination, shared-database, lead-helper, task-tree, sandboxing, monitoring, fable-5-2, lean]
harness_surfaces: [cos, worker, tooling]
status: "captured"
---

# Safely scaling multi-agent teams with Claude Fable 5.2

## What This Article Is About
A toy experiment: 1,000 agents on an early Claude Fable 5.2 reproduced the Lean formalisation of Fermat's Last Theorem without the Prove2Me coordination platform or researcher steering, using only general tools (shell, editor, Lean, Git, a shared Postgres database) inside strict sandboxes with real-time and offline monitoring. They finished in 28.7 hours with one-third the output tokens and a proof one-seventh the length of the September original. The post details the harness, safety layers, and how the lead agent invented its own coordination system.

## Detailed Summary & Key Patterns

**Baseline.** September's first end-to-end FLT formalisation: a researcher + dozens of agents on a model ~Fable 5.1, 11 days, ~6B output tokens, 13M lines of Lean, coordinated via Prove2Me (a shared graph of statements and sub-statements; agents could split statements and query which unproved pieces were ready; each statement in its own independently compiling file to avoid edit conflicts). Early attempts without it failed because agents lost track of project state.

**Inputs this time:** 60 statements (final theorem + 59 milestones) each with a one-line informal description, a one-sentence sketch of the classical route, the needed definitions, and 47 proved lemmas from the earlier work; lead/helper roles; no other guidance on method or organisation.

**Harness.** Per agent: shell + file editor in its own network-less sandbox; Lean + Mathlib in the image; own Git branch with merge requests into main (a grader checks); shared Postgres reachable from the shell. Each sandbox on its own lightweight VM — a single shared machine broke down around 100 agents (over half of 100-agent runs had to be stopped/restarted for memory/disk/CPU). SQL chosen for general organising primitives, transactional handling of 1,000 concurrent writers, and Claude's familiarity. Prompt: one lead told to split and assign; 999 helpers told to expect work from the lead and ask when unclear. The harness sent the lead 19 automatic time-remaining reminders encouraging it to continue.

**Safety (no single layer suffices):**
- *Sandboxing:* no messaging tools (coordination only via DB and Git); agents push only to own branch, a separate merge job merges to main (refusing only on conflicts/faults); DB under a shared unprivileged role, 5-second statement limit, writes over 256 MiB refused; no network — one pipe to a gateway; the gateway stamps agent identity outside the sandbox (no impersonation); hardened kernel (no loadable modules, kexec, raw memory, probes; lockdown mode); unprivileged user, sudo-like tools removed; tools can't read or modify the agent loop.
- *Real-time monitoring:* a prompted LLM classifier can block every tool call (escape attempts, boundary probing, monitor tampering, harmful actions); fail-closed; a block stops the whole team pending human review (so another agent can't carry out the blocked action) — in this run only a lead block would end the run, a helper block removed that helper. Red-team sabotage evals (e.g., decomposition attacks): monitors seeing chain-of-thought and inter-agent communication caught all attempts; an action-only monitor runs in parallel so reasoning can't talk the monitor into permitting harm. This run used only the action-based monitor (CoT monitor added shortly after). Over a million tool calls, none met the block bar; replayed against the CoT monitor, only a root-access check came close. Experiments may use models not yet through pre-release alignment assessment, so monitoring assumes possible misalignment.
- *Offline monitoring* with the same threat models plus cross-agent lookups.

**What the team did.**
- In the first 10 minutes the lead created five tables: **announce** (orders to all), **assign** (who owns/deputises what), **notes** (open board for claims/progress), **subtasks** (anyone adds; first claimant owns), **landed** (finished-work log with commit and check status).
- It assigned each statement to a crew of 16–17 helpers (999 assign rows), named a captain per crew to post a plan and split tasks, and told every helper first to judge its statement's difficulty and post a verdict. At ~27 minutes it set aside the 47 statements most helpers judged infeasible in budget and concentrated helpers on 10 (crews of 46–139). Helper loop: read plan in notes → claim subtask → write/check Lean → submit to main → mark done → post update. By ~45 min the lead noted throughput far exceeded the early "infeasible" verdicts; all 10 were proved in ~70 minutes.
- Then "there is no reason to idle": helpers moved to the set-aside statements, mostly within six hours. Initiative decentralised: by hour 5.6, 73 helpers had written 756 tasks (only 16 were captains); free helpers volunteered for work; by hour 3 the lead told free helpers "do not wait for me".
- Langlands–Tunnell (a classical result Wiles relies on) had been set aside after its captain estimated 0.7–1M lines and under 1% chance. At ~hour 18 (the run was restarted from its last save and given 12 more hours) the lead moved ~750 helpers onto it — "Honest odds are low". Initial tasks were too big, so the team built a **task tree**: the captain split it into 10 areas, any helper could split an oversized piece beneath itself, reaching 2,418 tasks up to 10 levels deep; pieces could assume sub-pieces, enabling hundreds to work in parallel. Proved at hour 28.4; FLT at 28.7, kernel-checked on main. Totals by hour 30: 36,612 writes, 311,734 reads; most writes to notes (~20,600) and subtasks (~14,800). 54 of 60 statements proved (five alternatives became unnecessary, one dropped).

**Conclusions.** General tools sufficed for self-organisation (roles, teams, task tree). Domain platforms (Prove2Me) may still add efficiency (faster Lean builds, search/reuse of human results). **Human direction still helps at specific moments: agents tend to give up on hard problems and misjudge difficulty** (47/60 judged infeasible; most were proved) — encouragement can prevent stopping too early. Safety boundaries are what made the experiment possible and must keep pace with harder work.

## Harness Relevance (Hypothesis — Unverified Locally)
- **Shared, structured coordination store over messaging** (announce / assign / notes / subtasks / landed) is close to our Beads model (assign ≈ claim, subtasks ≈ children, landed ≈ close reason, notes ≈ `bd note`). Evidence that a general DB + claim semantics scales coordination; validates keeping COS↔worker coordination in `bd` rather than chat.
- **Agents misjudge difficulty and give up early** — COS should not accept a delegate's "infeasible" verdict without a probe; a "try before declaring infeasible" line in briefs is testable.
- **Time-remaining reminders to the lead** match the unhobbling resource-signal guidance.
- **Separate merge job; agents push only to own branch** ≈ our single-integrator rule (coordinator owns integration).
- **Action-only monitor alongside CoT monitor** — design note if we ever add a monitoring hook for unattended runs.
- Scale caveat: a single machine choked at ~100 agents; our roster runs one agent at a time, so mostly informative.
- Overlap: `sources/anthropic/unhobbling-agent-harnesses.md` (FLT figures, narrow-tool argument) and GUIDE.md §3 "Harness structure". This is the primary source for that FLT example.

## Source
- Canonical URL: https://claude.dev/blog/safely-scaling-multi-agent-teams-with-fable-5-2/
