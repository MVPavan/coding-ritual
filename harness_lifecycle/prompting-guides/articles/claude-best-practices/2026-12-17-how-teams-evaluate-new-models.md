<!-- Citation excerpt, not a verbatim capture. Source: https://claude.com/resources/articles/how-teams-evaluate-new-models — retrieved 2026-12-18. Independent restatement; source wording only inside quotation marks. -->

---
title: "How to evaluate new models: four best practices from six teams"
url: "https://claude.com/resources/articles/how-teams-evaluate-new-models"
published: "2026-12-17"
retrieved: "2026-12-18"
section: "best-practices"
tags: [evals, effort-levels, model-migration, cost, consistency, rubrics]
harness_surfaces: [eval, worker, prompting-guide]
status: "captured"
---

# How to evaluate new models: four best practices from six teams

## What This Article Is About
A practitioner round-up of how six organisations (a trading firm, a hedge fund, a consultancy and three software companies) test each new Claude model against their own work. The claim: public benchmarks are saturating and small gaps can be infrastructure noise, so teams need evals built from real work, swept across every effort level, scored on more than pass/fail, and maintained like a product.

## Detailed Summary & Key Patterns

**Framing.** Benchmarks are saturating — on a SWE-bench Pro subset, Opus 5.5 solved 89.9% and Fable 5.2 93%; such margins may reflect infrastructure noise rather than capability. The mechanics of graders/trials/pass rates live in Anthropic's separate "Demystifying evals for AI agents" guide; this piece is about practice.

**1. Build the eval from real work, graded to the standard your people meet.**
- *Rogo* (AI platform for banks/PE): public finance benchmarks test a sub-skill or a final number with the source handed over, whereas real work begins with judgement about which sources to use. Rogo built "BigFinance Bench": 928 open-ended research tasks written by finance professionals (valuation, comparables, M&A, earnings quality, screening), run open-book with tools. 15,656 grading criteria from 52 professionals, audited by 12 senior reviewers; ~17 weighted criteria per task that grade research quality, concept application and rigour — not just the final answer. Rationale quoted: "a right answer with no derivation cannot be trusted".
- *Walleye Capital* (hedge fund): tasks run in a real checkout of their code with real market data, from routine analysis to alpha modelling and portfolio optimisation. The eval tells them where a model can be relied on, where a human must stay closer, and how instructions/tools/harness should change.

**2. Re-test every effort level when a new model lands.** Effort controls how much the model reasons/checks/explores; more effort usually means more tokens. Three teams found a new model at lower effort matched or beat the old model at higher effort.
- *Optiver*: an 88-question trading-intern exam (market mechanics, derivatives pricing, risk/hedging), five full runs per effort level, no tools. Opus 5.5 vs Opus 5: low 74.3 vs 68.4; medium 75.7 vs 72.0; high 75.9 vs 73.4; extra-high 76.8 vs 75.0. Opus 5.5 at medium (75.7%) beat Opus 5 at extra-high (75.0%) with 53% fewer output tokens. On their noisier agentic-coding suite at high effort for both, Opus 5.5 matched judged quality with 31% fewer agent turns and 21% fewer output tokens.
- *Deloitte*: two task types (code review for bugs; business analysis + recommendation). They set a quality bar per task and look for the *lowest* effort that consistently meets it — looking at misses, not just averages. Code review: Opus 5.5 at lowest effort caught 72% of known bugs vs 56% for Opus 5 at high. Business-analysis bar = three questions (calculations correct? evidence vs assumptions clear? does the analysis support the recommendation?); Opus 5.5 met it at low effort on many tasks. They also count human review/correction time: cheaper answers that need rework can cost more overall.
- *Factory* (enterprise coding agents): effort drives customer cost and latency. Opus 5.5 medium matched Opus 5 high with 20–25% fewer output tokens — the first Anthropic model Factory would default to medium.

**3. Score more than pass/fail.**
- *Box*: expert-written weighted rubrics per task, including "trap" criteria penalising confident claims the documents don't support. Tracks tokens, cost, time-to-finish, tools called, and consistency across repeated runs (customers run the same task over many contracts). Key line: one run shows what a model *can* do; repeated runs show what it *will* do. Opus 5.5 reached Opus 5's quality with a third of the tokens.
- *Deloitte*: seeded-defect code-review cases measure catches, misses and false alarms together — measuring only catches rewards flagging everything; measuring only false alarms rewards silence. Opus 5.5 caught more with less noise.

**4. Check the eval, not just the model.**
- *Optiver*: a market-data task with nanosecond timestamps — converting to floating point rounds them and creates a spurious timing pattern. Opus 5.5 noticed its first result was suspiciously regular, rechecked the raw timestamps, found the rounding and redid the analysis: 96.3% vs 93.2% (Opus 5), 39% fewer output tokens, first of eight models. Since this was one of the last consistent failures, the eval is near saturation and Optiver will build a harder one.
- *Rogo*: add tasks for each new product capability, retire tasks every model passes — "Treat the eval as a product".

**Closing checklist:** start from real inputs and standards; sweep every effort level, set a default, revisit per model; score latency, cost and variance alongside pass rate; retire saturated tasks and build harder ones.

**Caveats.** All numbers are vendor-reported customer results on private evals; not independently reproducible.

## Harness Relevance (Hypothesis — Unverified Locally)
- **Effort sweeps on model change.** Our roster pins effort per role (implementer medium, reviewer high). This suggests a rerunnable sweep — run the `evals/` suite at low/medium/high for each new model and pick the lowest effort that holds the quality bar, rather than inheriting defaults. Verify: re-run an existing eval at two effort levels, compare pass rate *and* tokens/turns.
- **Score misses and false alarms together** for reviewer/critic skills (`review`, `interrogate`): a seeded-defect fixture set measuring catches + false positives would test whether the reviewer prompt over-flags. Overlaps GUIDE.md's review guidance only loosely.
- **Repeated-run consistency** as a first-class eval metric (n≥3 runs per task) before accepting a skill change.
- **Retire saturated eval tasks** — add a field/flag in eval fixtures for "all models pass" to prompt retirement.
- Overlap: GUIDE.md §3 Opus 5.5 notes on effort; `sources/anthropic/claude-opus-5-5.md` covers effort guidance but not these customer data.

## Source
- Canonical URL: https://claude.com/resources/articles/how-teams-evaluate-new-models
