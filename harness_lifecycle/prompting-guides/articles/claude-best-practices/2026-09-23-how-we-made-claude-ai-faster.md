<!-- Citation excerpt, not a verbatim capture. Source: https://claude.dev/blog/how-we-made-claude-ai-faster/ (site markdown: https://claude.dev/blog/how-we-made-claude-ai-faster.md) — retrieved 2026-12-18. Independent restatement; source wording only inside quotation marks. -->

---
title: "How we made claude.ai 3x faster in two weeks"
url: "https://claude.dev/blog/how-we-made-claude-ai-faster/"
published: "2026-09-23"
retrieved: "2026-12-18"
section: "best-practices"
tags: [hillclimbing, measurement, deterministic-benchmarks, ratchets, ci-guardrails, feature-flags, claude-tag, steering, standing-instructions]
harness_surfaces: [eval, verification, cos, hooks]
status: "captured"
---

# How we made claude.ai 3x faster in two weeks

## What This Article Is About
Anthropic engineers describe a two-week performance sprint in August 2026, run from one Slack channel with Claude (via Claude Tag, using an internal model roughly comparable to Opus 5.5) in every thread. Across 13 measurements in four user journeys, p75 latency improved 3.1x on average (geometric mean). They merged more than 3,000 changes with no customer-facing incident or rollback. The central lesson: "With Claude, measuring something makes it tractable."

## Detailed Summary & Key Patterns
- **Brief.** Standing channel instructions gave Claude ongoing responsibilities: monitor deploys, assess telemetry, maintain dashboards, fix low-hanging fruit, propose projects, and communicate. The stated aim was to become as autonomous as possible, with explicit acknowledgement that full autonomy wasn't yet possible.
- **Planning.** Claude analysed usage data over MCP and found four journeys covering 95% of activity. Instrumentation was added until all 13 baselines were directly comparable. About 20 projects were hand-picked, Claude estimated each one's impact in milliseconds, and those estimates set the targets. 12 of 13 targets were hit by day 3, so new targets were set.
- **Anything can be hill-climbed.** Wall-clock time is noisy, so they built deterministic lab metrics: Valgrind instruction counts with `node --predictable`, V8 call counts, React commits, style recalculations and DOM mutations. Each benchmark had two jobs: a metric to climb, and a **CI ratchet** that can only go down (a daily job lowers the ceiling). Benchmarks were thrown out if they were flaky or didn't correlate with user latency. Claude had to **prove that climbing each proxy produced real wall-clock wins**. On two hot paths, instructions fell 48% and 31% and wall-clock time fell 78% and 44%.
- **The per-thread loop.**
  1. Someone reports a slow spot.
  2. Claude traces it and finds or builds a benchmark.
  3. Claude opens PRs sized for risk and review, with anything user-visible behind a flag.
  4. Claude watches the deploy and field data.
  5. If faster, ratchet the benchmark; if not, turn the flag off and iterate.
  6. Move to the next slow spot.

  Example: a layout-shift telemetry event mapped shifts to named regions. A test failed 20/20 runs on main and passed 20/20 on the PR. Field data then showed 31% of loads had post-usable shifts, which were fixed in batches.
- **Horizontal scale.** More than 150 concurrent threads. Threads kept going past their original request, and Claude opened new threads itself. Notable finds: 6,900 hooks re-rendering on every keystroke, one `:root:has()` selector adding 24ms per DOM change, a stray `location.reload()` causing half a million hidden reloads a day, and em dashes forcing UTF-16 regex paths. About a third of PRs added telemetry or guardrails.
- **Guardrails.** Automated review plus at least one human approval on every PR. Unit tests before optimizations. Short-lived feature flags, which Claude classified as kill switch or ramp and retired (about 200 introduced, more than half cleaned up). Wins were protected with guardrail tests, such as a static-markup drift test, 14-viewport 1px alignment and a keystroke handoff test. Incremental rollouts went to employees, then 1%, then everyone, and caught a Chrome prerender edge case that headless tests couldn't see.
- **Steering is the human job.** *Ambition*: by default Claude is careful about scope (it tickets findings, hedges, pads estimates), so humans pushed it to "be braver" and to treat targets as not being a stopping point. *Taste*: every thread had a named human owner, and Claude surfaced every user-perceptible change with before/after recordings for that owner to decide.

## Harness Relevance (Hypothesis — Unverified Locally)
- **Ratchets as a lever.** A metric that can only go down in CI (for example, line or token budget of always-loaded files, count of unruled harness gaps, lint findings) fits the `control-loop` skill and the `build-a-lever` skill. "Prove the proxy tracks the real outcome before you climb it" is a good acceptance criterion for any harness metric.
- **Deterministic proxies over noisy measures** for the inner loop, with an LLM at the seams. This matches the "LLM in the loop" owner preference.
- **Named human owner per thread, plus before/after evidence for user-visible changes.** This maps to a COS design where each bead has an owner and agent output carries visual evidence (the `pr` skill's before-and-after).
- **Default caution needs explicit permission to be ambitious.** When the owner wants bolder action, say so in the brief. Our away/attended distinction in `mvp-mode` is the analogous lever.
- Overlap: none with GUIDE.md / `sources/anthropic/`. Related: `2026-09-28-automating-eval-design-and-hillclimbing.md` and the hillclimb playbook.

## Source
- Canonical URL: https://claude.dev/blog/how-we-made-claude-ai-faster/
