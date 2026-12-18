<!-- Citation excerpt, not a verbatim capture. Source: https://claude.dev/blog/automating-eval-design-and-hillclimbing/ (site markdown: https://claude.dev/blog/automating-eval-design-and-hillclimbing.md) — retrieved 2026-12-18. Independent restatement; source wording only inside quotation marks. -->

---
title: "Automating eval design and hillclimbing with Claude"
url: "https://claude.dev/blog/automating-eval-design-and-hillclimbing/"
published: "2026-09-28"   # article page date; the claude.com Best practices listing shows this URL twice (2026-09-28 and 2026-10-07)
retrieved: "2026-12-18"
section: "best-practices"
tags: [evals, hillclimbing, grader-validation, overfitting, held-out-set, adversarial-sampling, claude-api-skill, cost-optimization]
harness_surfaces: [eval, worker, prompting-guide]
status: "captured"
---

# Automating eval design and hillclimbing with Claude

## What This Article Is About
Principles for designing evaluations and improving against them "without fooling yourself", and how two claude-api skill commands — `/claude-api build-eval` and `/claude-api hillclimb` — implement them in Claude Code: production-like tasks, validated graders, noise checks, a train/test split, one change per round, and revert-on-overfit. Includes a cost-reduction and a performance hillclimb case study.

## Detailed Summary & Key Patterns

**Four elements of a good eval:**
1. Tasks mirror production — not chosen because they are easy to generate or grade.
2. Scores rise with stronger models and more effort; if not, suspect ambiguous tasks or a miscalibrated grader.
3. "Passable" headroom: the best model at highest effort is well below 100%, and the gap isn't from impossible/ambiguous tasks — a task failing on every replicate is a tell. A good task: two domain experts would agree on the verdict, and everything the grader checks is stated in the task.
4. Low run-to-run variance — high variance usually means ambiguous tasks, a nondeterministic grader, inconsistent configuration (effort not applied), or leaky environments (leftover files/git history handing over the answer).

**Adversarial sampling trap.** Capability is jagged; picking cases because today's model fails them samples that model's valleys and measures its "failure fingerprint" rather than what's intrinsically hard. Pick cases a human judged hard — be able to say *why* before including — plus real application failures (production traffic, bug reports, tickets), but don't trust user traffic blindly (it skews easy because users try what they expect to work).

**`build-eval` workflow** (interviews, builds in-repo, pauses for approval). Input sources in priority order: production transcripts (after asking about retention/sensitive data), bug reports/tickets, 5–10 handwritten cases, codebase-synthesised cases (synthetic anchored on real examples). Generates a review page listing every input and waits for confirmation. **Grader selection — cheapest that fits:** programmatic (exact match, fixed label set, JSON schema, passing tests) for constrained outputs; LLM-as-judge for open-ended outputs, using a **rubric written as checkable claims (not a 1–5 scale)** returning score + reasoning; with a baseline, a pairwise judge sees both outputs in random order without knowing which is baseline; the judge must not be the model under test. Claude grades a handful and asks whether you'd score any differently — read scored transcripts before trusting the grader (scoring failures are among the most common misconfigurations). Reports eval size (cases × repeats × models, est. time), runs baseline with a confidence interval; outputs cases, grader, runner, one JSON line + full transcript per case, and a local static results page. **Diagnostics:** grade the same output twice to detect grader nondeterminism; check plumbing (timeouts, API errors, truncation) so infra noise isn't mistaken for model variance; warn if baseline ≥ ~95% (then optimise cost/latency, not quality).

**Hillclimbing principles.** Choose a surface that is cheap to iterate (prompts, skills — easy to change and revert; open-ended harness changes are not), attributable (score coupled to the surface — e.g., skill *triggering* rate vs skill description), and with a well-scoped objective (avoid open-ended "improve" on a near-saturated eval; cost reduction at parity is a strong objective even when saturated). **Overfitting** — evals leak into harnesses: an OCR tool added because the eval needs OCR though production rarely does; "always cd /app, run pytest"; prompts tuned to distinctive phrasings; one patch per read failure; worst case, fetching a public reference solution. Countermeasures: split train (hillclimber may read) / test (never seen) — train up with test flat is the warning sign; **never paste failure content into the prompt**; keep answers structurally out of reach (reward hacking).

**`hillclimb` workflow.** Editable surfaces you choose: system prompt, skills/instruction files, tool descriptions, model/effort/API params, harness code. Asks the goal (performance, or cost at held performance); random train/test split; for cost, considers caching, prompt audit for the target model, model/effort choice. **Pre-check: eval noise must be smaller than the smallest improvement you'd act on**, else add repetitions/cases. Each round: read previous train transcripts, propose **one** patch aimed at a root cause (rewrite the offending section or add a missing rule, not reword a line) with an effect large enough to beat noise; keep only if train and test both improve; revert if only train improves (overfit) or anything regresses. **Stall handling:** after 2–3 flat rounds (or early if no single fix could beat noise), make no edit — classify every remaining train failure by cause to surface ambiguous cases, harness errors or variance; only legitimate failures feed further rounds. Ends at the best test-set version, reports test vs baseline with CIs, and **recommends against merging if the gain is within noise**.

**Case 1 — cost.** Internal support benchmark, 44 tickets (30 search / 14 held out). Start: Opus 4.8 high effort, 74.4% decision accuracy, 4.6¢/ticket. Prompt audit removed mandatory tool-call rituals, a scratchpad step and contradictory rules; Opus 5.5 low → 87.8% at 1.9¢ (partly Opus 5.5 pricing: 20% cheaper tokens, 60% cheaper cache reads vs 4.8); stepped down: Sonnet 5 low → 88.9% at ~1¢; prompt improvements (routing rules, refund-cap cross-reference) → 98.9% at ~1¢. Held-out: 90.5% vs original 78.6% at about one-fifth the cost.

**Case 2 — performance** on the claude-api skill's own doc-derived eval: 66% → missing coverage of eight features added (74%) → C#/Java type-table errors fixed (77%) → after a two-round stall, the reflection step found Claude *had* the content but wrote older API shapes from trained priors; added a "remembered form → current form" table near the top (fixed-budget thinking → adaptive thinking; old web search/fetch versions → current) and moved C#/Java warnings above examples (80%) → tasks that never improved revealed flawed tasks/graders (a task asking to catch one error type while the grader demanded a chain of three; a grader contradicting the docs — real API testing showed docs right); fixing those plus more edits → ~88% by round 24.

## Harness Relevance (Hypothesis — Unverified Locally)
- **Most directly applicable article for our `evals/` and `hillclimb` playbook.** Concrete, testable rules to check our playbook against: train/test split with revert-if-only-train-improves; noise-vs-minimum-effect pre-check; one root-cause patch per round; stall → classify all failures, no edit; final report with CIs and "don't merge within noise".
- **Never paste failure content into the prompt** — a guard for skill hillclimbs (no eval-specific examples leaking into SKILL.md).
- **Rubric as checkable claims, judge ≠ model under test, grade twice for determinism** — apply to any LLM-judged eval (e.g., `review` skill evals judged by Sol).
- **"Remembered form → current form" table** is a general technique for skills fighting stale priors (e.g., our bd command conventions vs. built-in bd prime text; deprecated CLI flags).
- **Adversarial sampling warning** — our reproducer set built only from failures of the current model risks measuring that model's fingerprint; include human-judged hard cases with stated reasons.
- **Prompt audit removed tool-call rituals, scratchpads, contradictory rules** — corroborates GUIDE.md §3 harness guidance.
- Overlap: GUIDE.md §3 "Harness structure" and `sources/anthropic/unhobbling-agent-harnesses.md` (audit results); the `hillclimb` playbook / `decision-trail` locally.

## Source
- Canonical URL: https://claude.dev/blog/automating-eval-design-and-hillclimbing/
