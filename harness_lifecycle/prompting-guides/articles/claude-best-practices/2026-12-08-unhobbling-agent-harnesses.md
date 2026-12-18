<!-- Citation excerpt, not a verbatim capture. Source: https://claude.dev/blog/unhobbling-agent-harnesses/ — retrieved 2026-12-18. Independent restatement; source wording only inside quotation marks. The full citation excerpt already lives at harness_lifecycle/prompting-guides/sources/anthropic/unhobbling-agent-harnesses.md (retrieved 2026-12-10); this file is a condensed index entry pointing there, not a second copy. -->

---
title: "Unhobbling agent harnesses"
url: "https://claude.dev/blog/unhobbling-agent-harnesses/"
published: "2026-12-08"
retrieved: "2026-12-18"
section: "best-practices"
tags: [harness-design, anti-patterns, verification-rituals, sub-agents, resource-signals, boosters, prompt-audit]
harness_surfaces: [cos, worker, prompting-guide, eval]
status: "captured"
---

# Unhobbling agent harnesses

## What This Article Is About
Lance Martin (Anthropic) catalogues harness anti-patterns that made sense for older models but now cost money or quality: scaffolding should shrink as Claude improves. **Already captured in full** at `harness_lifecycle/prompting-guides/sources/anthropic/unhobbling-agent-harnesses.md` (retrieved 2026-12-10) and already folded into GUIDE.md §3 "Harness structure". The 2026-12-18 fetch has the same section structure as that capture.

## Detailed Summary & Key Patterns
Condensed; see the existing capture for every figure.
- **Patching gaps Claude no longer has:** generic "double-check" rituals (toy support-desk benchmark: +23% cost/ticket, no quality gain); per-step reviewers (+89% cost, no accuracy gain) — use one end-of-work completion check instead (`/goal`, dynamic workflows); visible-reasoning / "think" tools are obsolete with interleaved thinking (asking Opus 5.5 to write out reasoning can get declined).
- **Telling Claude how to solve problems:** fixed procedures (Claude Code cut >80% of its system prompt for Opus 5/Fable 5 with no measurable eval drop; "follow the existing code's comment density, naming, and idiom" replaced a fixed no-comments rule); narrow tools cap stronger models — general tools (git, SQL) let Claude design its own coordination (FLT formalisation: 1,000-agent, 30-hour run with Claude-designed DB tables; finished sooner with a third of the output tokens, though model and starting point differed); preset sub-agent teams — forcing delegation to a specialist cost +55% as Claude repeated lookups; one agent with skills often beat specialist teams.
- **Hiding or distorting resource signals:** undersized visible token budgets made Claude stop and write unused hand-offs (late-shift resolution 41% vs 100%); no elapsed-time clock → misjudged pacing; boosters (IMPORTANT/MUST/CRITICAL) are "a secondary, uncalibrated effort signal" (+11% cost).
- **Checklist:** explicit done-criteria with retry-limited concrete feedback; steer via effort setting; give goal, why and done-criteria, fixing steps only where order matters; general tools; say when delegation pays but don't require it; expose real time/token limits; offer an unattended-run trouble-report tool. Audits (`/doctor prompt-audit`, `/claude-api prompt-audit|harness-audit`) on planted anti-patterns cut cost ~23% and lifted accuracy ~0.8 points — "treat this as illustrative"; measure before/after with evals.

## Harness Relevance (Hypothesis — Unverified Locally)
- Already applied in GUIDE.md §3 "Harness structure (Opus 5 / 5.5 and Fable 5 evidence)". Remaining untested ideas: (1) a trouble-report tool/channel for unattended delegates; (2) exposing elapsed time / budget to long COS runs; (3) running `/doctor prompt-audit` over AGENTS.md and skills after each model change and diffing proposals against our authoring rules.
- Cross-links: reinforced by "Rethinking Claude Code best practices" (2026-12-16) and "Building agents: when to fold subagents into your main agent loop" (2026-10-22) in this folder.

## Source
- Canonical URL: https://claude.dev/blog/unhobbling-agent-harnesses/
- Full local capture: `harness_lifecycle/prompting-guides/sources/anthropic/unhobbling-agent-harnesses.md`
