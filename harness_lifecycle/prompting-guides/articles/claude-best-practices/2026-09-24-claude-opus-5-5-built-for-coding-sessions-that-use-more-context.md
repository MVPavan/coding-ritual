<!-- Citation excerpt, not a verbatim capture. Source: https://claude.com/resources/articles/claude-opus-5-5-built-for-coding-sessions-that-use-more-context — retrieved 2026-12-18. Independent restatement; source wording only inside quotation marks. -->

---
title: "Claude Opus 5.5: built for coding sessions that use more context"
url: "https://claude.com/resources/articles/claude-opus-5-5-built-for-coding-sessions-that-use-more-context"
published: "2026-09-24"
retrieved: "2026-12-18"
section: "best-practices"
tags: [opus-5-5, cost, prompt-caching, usage-trends, long-sessions, forked-subagents, context-engineering]
harness_surfaces: [cost, settings, delegation]
status: "captured"
---

# Claude Opus 5.5: built for coding sessions that use more context

## What This Article Is About
A short companion to "What a task costs on Opus 5.5". It uses aggregate Claude Code usage trends from March to September 2026 to argue that sessions are longer and heavier on context, so cache-read pricing now dominates cost. It covers three changes that make long sessions cheaper: pricing, Claude Code cache handling, and fewer turns per task. It ends with three habits for protecting cached reads.

## Detailed Summary & Key Patterns
- **Usage trends, March–September 2026.**
  - Claude works 3.3 times longer per prompt, with more than 40% more model calls per prompt and 68% fewer interruptions.
  - Users are about twice as likely to have a tool server connected or to use a skill, and a third less likely to paste text into a prompt.
  - Context per request grew 2.6 times. The input:output ratio moved from 189:1 to 324:1.
  - Conclusion: "Claude reads more tokens", so all provided context must be necessary and as much as possible should come from cache.
- **Pricing.** Input and output are 20% cheaper and cache reads are 60% cheaper. Cache reads are most of the cost of agentic coding.
- **Harness cache improvements.**
  - Cache-missing input fell by more than 50% despite the trends above.
  - Fewer cache breaks from small things like refreshing a login, and from larger ones like adding instructions mid-conversation or loading tools on demand.
  - Effort changes on Opus 5.5 and Fable 5.1 keep the cache.
  - API and cloud users can now choose a one-hour cache lifetime.
  - **Forked subagents start from the parent's cache** instead of paying again for the same context.
- **Fewer turns.** Opus 5.5 can need fewer turns on open-ended tasks. One customer reported nearly half the cost and twice as many of its hardest tasks completed. On well-scoped tasks only the price cut applies. Output is more than 30% faster than Opus 5.
- **"Protect your cached reads".** Check the cache share with `/usage`. Pick the model at the start of a session rather than switching midway. Compact before stepping away, not after. Set a one-hour cache lifetime on an API key or cloud provider for long sessions.

## Harness Relevance (Hypothesis — Unverified Locally)
- **Forked subagents reuse the parent cache.** This changes the cost of delegation. A fork that inherits context may be cheaper than a fresh agent with a long brief, but it carries the parent's anchoring, which matters for independent review. Keep fresh agents for reviews and consider forks for context-heavy side work.
- **Necessary context only.** The 2.6x growth in context per request reinforces "Do not preload" and lean always-loaded files.
- **For a long-lived single orchestrator**: pick the model at session start and compact before breaks. Both are worth recording as orchestrator habits.
- Overlap: largely the same ground as `2026-09-25-what-a-task-costs-on-opus-5-5.md`. GUIDE.md §3 Opus 5.5 and `sources/anthropic/claude-opus-5-5.md` cover the model, not these cost mechanics.

## Source
- Canonical URL: https://claude.com/resources/articles/claude-opus-5-5-built-for-coding-sessions-that-use-more-context
