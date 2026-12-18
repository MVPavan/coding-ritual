<!-- Citation excerpt, not a verbatim capture. Source: https://claude.dev/blog/which-claude-model-should-you-build-with/ (site markdown: https://claude.dev/blog/which-claude-model-should-you-build-with.md) — retrieved 2026-12-18. Independent restatement; source wording only inside quotation marks. -->

---
title: "Which Claude model should you build with?"
url: "https://claude.dev/blog/which-claude-model-should-you-build-with/"
published: "2026-11-09"
retrieved: "2026-12-18"
section: "best-practices"
tags: [model-selection, effort, cost-per-task, subagent-models, advisor-tool, prompt-cache, preserved-thinking, migration-compat]
harness_surfaces: [cos, worker, prompting-guide, eval]
status: "captured"
---

# Which Claude model should you build with?

## What This Article Is About
A Claude Platform / Claude Code guide to choosing among Haiku 5.5, Sonnet 5.5, Opus 5.5 and Fable 5.2 (Mythos 5.2 via verification programs). TL;DR: start on Opus 5.5 at `medium`; move down for scoped or high-volume work, up for the hardest projects or long unattended runs; adjust effort before switching models; measure cost per finished task on your own work.

## Detailed Summary & Key Patterns

**Default and moves.** Opus 5.5 `medium` (Claude Code default; half Fable's token price). Down to Sonnet 5.5 for well-scoped work (bug fix, spec-driven feature) — but a clear spec doesn't make a migration or perf optimisation easy. Down to Haiku 5.5 for classification/routing/extraction and subagent side tasks. Up to Fable 5.2 for hardest coding/finance/science, when Opus `high` falls short, or long unattended runs. Effort is the finer dial; past `high`, one more level can cost as much as a bigger model — try the next model at lower effort instead. Higher effort helps thinking longer, more tools, more self-checking, adds latency, and can't add knowledge/skill the model lacks.

**Task → starting model/effort:** everyday engineering, multi-PR features → Opus `medium` then `high`; classification/routing/extraction → Haiku `medium`; search/log/summary subagents → Haiku or Sonnet (wrong answers cheap to spot; main model keeps judgement); chat → Sonnet `low`/`medium`; scoped coding → Sonnet `medium`→`high`; docs/slides/sheets → Sonnet `high` (`medium` in Claude Code), Opus for complex financial models or large source piles; repeated agent tasks (investigation, review, drafting) → Sonnet `medium`; computer use/vision → Opus `medium`; major refactors/migrations, architecture, leading many subagents → Fable `medium`→`high`; deep research/quant → Fable; unsure → Opus `medium`.

**Side-by-side:** all 1M context, 128K max output. Prices: Haiku $0.10/$0.50 (≤100K prompt; $0.50/$2.50 above), Sonnet $2/$10, Opus $4/$20, Fable $8/$40; cache reads $0.01–0.05 / $0.10 / $0.20 / $0.20. Thinking: Haiku adaptive, can be off; Sonnet adaptive, `between_tools` option; Opus/Fable always on. API default effort: Haiku/Opus `medium`, Sonnet/Fable `high` (both `medium` in Claude Code). Fast mode on Opus and Fable.

**Trade-offs.**
- *Cost per finished task ≠ price per token.* Terminal-Bench 3.0: Fable 5.1 `max` 58.0% vs Opus 5.5 `high` 58.9% with half the tokens. FrontierCode 2.0: Fable 5.2 `high` ≈ Opus 5.5 `max` (45.3 vs 45.5) at roughly half the cost per task — test Fable before pushing Opus past `high` on hard tasks. Small models suit checkable high-volume work, less so long agentic loops. Price the hardest tasks: on one 20-problem benchmark two problems were 43% of spend.
- *Latency vs accuracy.* Fable 5.2 up to 30% faster output than 5.1; Sonnet 5.5 30% faster than Sonnet 5. SWE-bench Pro, Opus 5.5 relative to `high`: `medium` ~2.5 pts lower at ~70% cost; `low` ~8 pts lower at ~⅓ cost; `xhigh` ~1.4 pts higher at 2.5× cost. **When a model isn't good enough, in order: (1) make sure it can verify its own work (test/build/script); (2) raise effort one level; (3) move up a model at a lower effort.** If outcomes are auto-checkable, run all at low and rerun failures at high: Opus `low` + `high` reruns ≈ 97% at ~$0.17/task vs 95.3% at $0.29 all-`high`. Fast mode buys speed without losing capability.
- *Context vs cost.* Context is resent every turn, but long runs mostly bill as cache reads; Fable vs Opus cache reads cost the same, so the gap is uncached input and output. A turn's cache read ≈ $0.03 at 150K context vs ≈ $0.004 at 20K. **Keep the expensive model's context lean for decisions; let cheaper subagents do verbose reading.** Haiku's long-prompt tier is 5× but still a quarter of Sonnet; compare cost per finished task for long-prompt workloads.

**Mixing models.**
- *Switch at a natural break:* the prompt cache belongs to the model that wrote it, so the first turn on a new model pays cache-write on everything — `/compact` first, or start fresh with a short written plan / summary. Thinking-block readability: Opus reads Sonnet/Haiku blocks; Sonnet reads Haiku; Fable 5.2 reads Opus/Sonnet/Haiku; moving down a tier loses earlier reasoning (API silently drops unreadable blocks); moving off Fable 5.2 drops its reasoning.
- *Subagents on smaller models:* subagent tokens bill at its model's rates; set `model: haiku|sonnet` in the agent definition or `CLAUDE_CODE_SUBAGENT_MODEL`. Example `log-reader` agent (Read/Grep/Glob/Bash, haiku, report file/test/first error, no edits). Keep small models on work where mistakes are cheap to spot (finding files, running tests, reading logs); keep edits and judgement on the main model — a misread search sends the main model to the wrong file. Built-in Explore now runs on the session model (capped at Opus on API); define your own `Explore` with `model: haiku` to keep it cheap. `opusplan` (Opus plans, Sonnet edits) is the reverse of this advice — measure before adopting.
- *Advisor tool (beta):* cheaper executor consults a stronger advisor mid-task; pays only if the executor actually consults and gains capability; in the platform's table none of four pairings clearly beat the executor alone; Opus `high` + Fable 5.1 advisor: 90.1% at $2.92 (+1.7 pts for ~2.1× cost) — within noise, about what more effort buys. Measure consult rate first.
- *Delegate bulk work:* for work larger than one context, a top model leads and merges while cheaper workers run in parallel — Opus lead + up to 25 Sonnet workers over ~22M tokens of code cost about a third less than Opus alone at similar score. Skip orchestration for a single chain of dependent steps or single-context work.

**Compatibility before migrating:** Fable 5.2 preserved thinking → 400 if anything before a thinking block changed (keep custom history append-only; SDK/Claude Code handle it). Opus/Fable can't disable thinking; read content blocks by `type`. `tool_choice` `any`/`tool` → 400 on Sonnet/Opus/Fable — use `auto` + `strict: true` + prompt guidance. Computer use via `computer_toolset_20260801`. Haiku 4.5→5.5: effort instead of `budget_tokens`, drop non-default sampling params, end with a user turn. Safety fallbacks: flagged cyber → Opus 4.8, flagged bio → Opus 5. For multi-model systems, build for the strictest model so steps can change tier without code changes; when routing is simple, let code pick the model.

**Measure on your own work:** sample real tasks with outcome checks; run candidates at 2–3 effort levels in separate sessions (no shared cache); record cost per completed task from `usage`; plot score vs spend and keep a multi-model setup only if it beats every single-model point; shadow on real traffic before cutover. Quick check: `/model` + `/usage` on one backlog task.

## Harness Relevance (Hypothesis — Unverified Locally)
- **"Verify-capability → +1 effort → bigger model at lower effort" escalation ladder** is a concise rule for COS when a delegate underperforms; candidate addition to the `delegation` skill.
- **Run low, rerun failures high** — cheap pattern for batch delegate work with auto-checkable outcomes (e.g., lint/codemod units).
- **Subagent model choice: small models only where mistakes are cheap to spot; edits/judgement stay on main model** — matches our roster logic; check our Explore usage (built-in Explore now inherits session model, so exploration may be costlier than assumed).
- **Switch models at natural breaks with a written summary** — relevant when COS hands off between Opus and Sol reviewers (cache and thinking don't transfer; the brief is the context).
- **Keep the expensive orchestrator context lean** — supports COS delegating verbose reading.
- **Score-vs-spend chart; keep multi-model only if it dominates** — method for validating our multi-vendor roster.
- Overlap: GUIDE.md §3 Opus 5.5 (effort defaults); `sources/anthropic/claude-opus-5-5.md`, `claude-fable-5-1.md`. New: cost-per-task data, advisor-tool caution, compat notes.

## Source
- Canonical URL: https://claude.dev/blog/which-claude-model-should-you-build-with/
