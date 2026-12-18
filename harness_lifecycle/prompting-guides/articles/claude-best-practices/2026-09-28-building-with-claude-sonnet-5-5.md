<!-- Citation excerpt, not a verbatim capture. Source: https://claude.dev/blog/building-with-claude-sonnet-5-5/ (site markdown: https://claude.dev/blog/building-with-claude-sonnet-5-5.md) — retrieved 2026-12-18. Independent restatement; source wording only inside quotation marks. -->

---
title: "Building with Claude Sonnet 5.5"
url: "https://claude.dev/blog/building-with-claude-sonnet-5-5/"
published: "2026-09-28"
retrieved: "2026-12-18"
section: "best-practices"
tags: [sonnet-5-5, model-selection, effort, between-tools, migration, real-checks, thinking-display, caching, refusals]
harness_surfaces: [model-routing, settings, verification, prompting]
status: "captured"
---

# Building with Claude Sonnet 5.5

## What This Article Is About
A builder's guide by Addy Osmani to Sonnet 5.5, the second model in the Claude 5.5 family. It covers when to pick Sonnet over Opus, pricing, model details, six migration changes from Sonnet 5, tuning (effort sweeps, removing workarounds, real checks at low effort, thinking display, caching), refusals and fallback, and Claude Code availability. Sonnet 5.5 is said to be about 30% faster, with an unchanged per-token price, and "up to 30% less" cost for most work because it uses fewer tokens.

## Detailed Summary & Key Patterns
- **Sonnet vs Opus.** Sonnet 5.5 is for well-scoped everyday coding (bug fixes, iteration, checking against requirements), high-volume development, polished documents, slides and spreadsheets, and well-defined agent tasks run repeatedly (investigation, review, drafting). Opus 5.5 is for complex judgment, long-horizon agentic work and the hardest problems. Sonnet fits best "when the task has a clear spec and a way to check the result".
- **Pricing.** Sonnet is $2/$10 per million input/output tokens, against $4/$20 for Opus. Cache reads cost $0.20 for both. Images use a high-resolution tier, so downscale them when the detail isn't needed.
- **Model details.** 1M-token native context. 128k max output, or 300k on Batches with a beta header. Knowledge cutoff June 2026. Adaptive thinking is on by default. Effort levels run low…max. The default effort is `high` on the API and `medium` in Claude Code. The minimum cacheable prompt is 512 tokens.
- **Migration from Sonnet 5.**
  - Setting `thinking: disabled` returns a 400. Use `between_tools` instead. It works only at low/medium/high, takes no other field, and fixes effort for the whole conversation.
  - Forced `tool_choice` (`any`/`tool`) returns a 400. Use `auto` plus `strict: true` tools plus a prompt instruction.
  - Thinking blocks are tied to the model, so keep conversations append-only.
  - Computer use moves to `computer_toolset_20260801`.
  - The advisor tool now has a set of accepted advisors, and their advice comes back encrypted.
  - Notes between tool calls now arrive as progress `thinking` blocks. Read content by type; never assume `content[0].text`.
  - `/claude-api migrate …` automates the migration.
- **Tuning.**
  - Re-run the effort sweep, because levels are recalibrated. For agentic coding, start at `medium` for well-specified tasks and `high` for harder ones. Use `xhigh`/`max` only where evals show a gain.
  - Set `max_tokens` to 128k for agentic coding and stream.
  - Telling the model in the prompt to think less does not reliably reduce thinking; lower the effort instead.
  - Remove Sonnet 5 workarounds such as refusal steering, retry shims and "do not be lazy", then re-run evals.
- **"Ask for real checks at low effort".** At `low`, the model sometimes reports work as done without running a check that exercises the change. The prompting guide's recommended paragraph, paraphrased: run a real test, type-check or build, or the changed command itself. A syntax-only check, or a check that failed to start, does not count. Install declared dependencies with the project's own package manager, never with sudo or the system package manager. If no real check can run, say which check wasn't run and why rather than claiming the work is done.
- **Progress.** Don't ask the model to write out its reasoning, which invites `reasoning_extraction` declines. Read `thinking.display: "summarized"` or `"updates"` (beta) instead.
- **Caching.** Changing top-level effort between requests invalidates the cache. Per-message effort (beta) keeps it.
- **Refusals.** A refusal is HTTP 200 with `stop_reason: "refusal"` and one of five categories. Server-side fallback retries only `cyber` and `frontier_llm` declines.
- **In Claude Code.** From v2.1.284, the `sonnet` alias resolves to Sonnet 5.5 at medium effort. Thinking can't be turned off, and there is no fast mode. The default model stays Opus 5.5.

## Harness Relevance (Hypothesis — Unverified Locally)
- **A "real check" clause for workers.** The recommended paragraph lines up with AGENTS.md Verification ("observe the real artifact, never a proxy"). Its sharper points are worth borrowing into worker briefs, especially for any worker run at low or medium effort: "a check that failed to start doesn't count" and "say which check you didn't run and why".
- **Model routing.** Sonnet 5.5 at medium could cover well-specified, checkable worker tasks such as investigation, review drafts and mechanical edits. The current roster uses Opus for implementation and Sol for review. This is an untested candidate, not a recommendation; adopt it only with an effort sweep on our own tasks.
- **Don't steer thinking volume in the prompt; use effort.** This supports configuring effort per delegate (as the roster memory already does) rather than writing "think hard" text.
- **Remove workarounds before tuning.** This matches the "rethinking best practices" pruning theme.
- Overlap: GUIDE.md §3 covers Opus 5.5 and Fable but has no Sonnet 5.5 section. Candidate gap. Nothing in `sources/anthropic/`.

## Source
- Canonical URL: https://claude.dev/blog/building-with-claude-sonnet-5-5/
