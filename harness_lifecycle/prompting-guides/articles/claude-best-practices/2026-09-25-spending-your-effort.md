<!-- Citation excerpt, not a verbatim capture. Source: https://claude.dev/blog/spending-your-effort/ (site markdown: https://claude.dev/blog/spending-your-effort.md) — retrieved 2026-12-18. Independent restatement; source wording only inside quotation marks. -->

---
title: "Using Claude Code: Spending your effort"
url: "https://claude.dev/blog/spending-your-effort/"
published: "2026-09-25"
retrieved: "2026-12-18"
section: "best-practices"
tags: [effort, opus-5-5, fable-5-1, terminal-bench-3, edge-cases, verification, interview-then-build, model-routing]
harness_surfaces: [model-routing, delegation, verification, settings]
status: "captured"
---

# Using Claude Code: Spending your effort

## What This Article Is About
Thariq Shihipar explains what the effort setting does and when to use each level in Claude Code. He draws on three toy builds at different effort levels and a close reading of Terminal-Bench 3.0 results on Opus 5.5 and Fable 5.1. His central finding: effort mainly controls how much verification and edge-case testing Claude does and how much independent judgement it uses. It pays off most on tasks with many hidden edge cases, such as hardware, code review and security.

## Detailed Summary & Key Patterns
- **What effort is.** A rough signal of how much compute you want spent. The author compares it to a time budget: 12 hours means "try very hard", 1 hour means "best version that meets the task, expect to iterate". Higher effort means more independent action for judgement and verification. It also means more assumptions made on the user's behalf. Changing effort in Claude Code doesn't break the prompt cache.
- **Effort curves.** On Terminal-Bench 3.0 (70 tasks), Opus 5.5 scores higher at every setting, from 36.6% at low to 65.7% at max. Opus 5.5 at high (58.9%) matches Fable 5.1 at max (58.0%) on about half the tokens. Fable 5 plateaus from xhigh to max.
- **Toy builds.** For an *underspecified* task, effort changes scope a lot: a bare log at low, a heat chart at max. For a *lightly specified design* task (a `/config` redesign), low took 1 minute and gave an idea sketch; max took 28 minutes and gave a polished mockup. For a *highly specified* task (built from an interview spec), outputs converge across effort levels.
- **The author's feature loop.** Give a spec and ask Claude to interview you about missing details. Implement at **low** effort. Review the gist and iterate at low. **Verify and test at high**.
- **Effort fixes edge cases, not wrong approaches.** In the failure breakdown, more effort cuts failures from missing edge cases but does not fix a wrong approach.
- **Worked examples.**
  - The `html-js-filter` sanitizer went from 1/5 to 5/5 on Fable 5.1. At high, the run adversarially reviewed its draft, read the parser's source, ran round-trip cases and an XSS suite, and wrote a fuzzer.
  - The `mvcc-lsm-compaction` storage bug went from 0/5 at low to 4/5 at xhigh. At low, the model edited before reproducing and never checked that the new test would catch the original bug. At xhigh, it reproduced the crash first, tested against a never-compacting reference with randomized tests, and "checked that its tests failed on half-finished fixes".
  - In the `cli-2ph-simplex` solver, the high runs tested against a brute-force reference and timed larger inputs. The low run only warned it might be slow, without checking.
  - In `gsea-proteomics`, the high run tried two preprocessing choices, noticed the results differed, and investigated why before choosing. With a user in the loop, Claude might ask instead; without one, high effort does better.
- **Rule of thumb.** **Low**: in-the-loop brainstorming, sketches, easy changes. **Medium**: most regular SWE and feature work. **High**: verification-heavy work and edge cases, such as brownfield bug fixes. **Max**: fully autonomous hard problems, end-to-end build plus verification, security hunting. Change effort mid-conversation with `/effort`.
- Caveat: these are internal runs with 5 attempts per task, with some safety interventions off for Fable 5.1, so the numbers differ from the public leaderboards.

## Harness Relevance (Hypothesis — Unverified Locally)
- **Effort by phase, not by agent.** The interview → low build → high verify loop suggests a pattern to test: implementer workers at medium or low on well-specified beads, with verification and review at high. This is close to the current roster (implementer medium, reviewer high). The new idea is *who decides*: spec completeness should drive the effort choice.
- **"Tests must fail on the original bug and on half-finished fixes."** This sharpens AGENTS.md "bug checks must detect the original failure" and matches the `tdd` skill. Consider adding "fails on a partial fix" as a check criterion for bug-fix playbook reviews.
- **Effort doesn't fix a wrong approach.** When a worker fails repeatedly, change the approach or the brief rather than raising effort. This is consistent with AGENTS.md "Change approach when repeated attempts produce no new evidence".
- **Unattended runs benefit more from high effort** because the model resolves ambiguity itself. This is relevant to the away mode in `mvp-mode`.
- Overlap: GUIDE.md §3 (Opus 5.5 effort guidance) and `sources/anthropic/claude-opus-5-5.md` cover effort levels. This article adds empirical, per-domain evidence.

## Source
- Canonical URL: https://claude.dev/blog/spending-your-effort/
