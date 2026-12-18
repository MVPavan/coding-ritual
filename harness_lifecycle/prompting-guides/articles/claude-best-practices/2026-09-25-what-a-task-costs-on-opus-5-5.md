<!-- Citation excerpt, not a verbatim capture. Source: https://claude.dev/blog/what-a-task-costs-on-opus-5-5/ (site markdown: https://claude.dev/blog/what-a-task-costs-on-opus-5-5.md) — retrieved 2026-12-18. Independent restatement; source wording only inside quotation marks. -->

---
title: "What a task costs on Opus 5.5"
url: "https://claude.dev/blog/what-a-task-costs-on-opus-5-5/"
published: "2026-09-25"
retrieved: "2026-12-18"
section: "best-practices"
tags: [cost, opus-5-5, fable-5-1, turns, prompt-caching, effort, model-routing, subagent-model, compaction, prompt-audit, claude-md-size]
harness_surfaces: [model-routing, delegation, settings, instruction-files, cost]
status: "captured"
---

# What a task costs on Opus 5.5

## What This Article Is About
Addy Osmani breaks down what one Claude Code task actually costs on Opus 5.5. The cost comes from four things: the number of turns, cache reads, output and thinking tokens, and the model chosen. The article explains what changed in Opus 5.5 pricing and gives practical levers: effort before model, model routing for subagents, prompt audits, cache-friendly session habits, and when to compact. The framing: every way to spend fewer tokens "can also cost you a finished task", and a retry costs more than those savings.

## Detailed Summary & Key Patterns
- **A task is a loop of requests.** Every turn resends the whole conversation, so "the cheapest turn is the one you don't need". Worked example: a task that grows from 20K to 120K tokens over 40 turns processes about 2.8M input tokens, about $1.62 at a 90% cache hit rate. The same task in 25 turns costs about $1.02.
- **Giving the model a way to check its work cuts turns**, because it finds mistakes earlier. Batching tool calls also cuts the number of resends.
- **Cache matters most.** The same 2.8M tokens cost $11.20 uncached, $1.62 at 90% hits and about $0.99 at 96%.
- **Output is expensive.** On Opus 5.5 an output token costs 100 times a cache read, and thinking is billed as output. That is why effort moves the bill.
- **Opus 5.5 prices.** $4 input, $20 output, $0.20 cache read per million tokens. That is 20% lower on input and output and 60% lower on reads than Opus 5. The "40% cheaper" claim also counts fewer tokens per task at the medium default. Long runs end with a report of what changed, what was found and what's needed, which reduces reruns.
- **Raise effort before changing model.** The Opus 5.5 default is medium, and levels don't carry over from Opus 5. Rough break-even: high effort pays off if it saves one retry. **A "fix that stops at one layer" is the sign that effort is too low.** Example: a renamed field gets updated in the handler, but the client still sends the old name. A check that exercises the client catches this at medium, so check whether a check exists before raising effort. If effort plus checks still fail, move to a bigger model. On API and subscription, `/effort` keeps the cache. On Bedrock, Vertex and gateways it clears it.
- **Model routing.**
  - Opus 5.5 is the daily driver for supervised work.
  - Move to Fable 5.1 when the result matters more than the token price: long unsupervised runs, problems with no precedent, many coordinated subagents. If Opus at xhigh hits the same problem twice, switch, then switch back. Fable costs 2.5x on input and output but only 1.25x on cache reads.
  - Switch at a natural break, after `/compact`, because the new model starts with a cold cache.
  - Use Sonnet or Haiku for lookups (search, logs, test output), **not for writing code**. Mechanical multi-file edits stay on Opus at low effort.
  - Set a subagent's model in its definition or with `CLAUDE_CODE_SUBAGENT_MODEL`. A small model that misreads results sends the main model on costly detours.
  - Agent teams use about 7 times the tokens.
  - The `opusplan` alias, which puts edits on Sonnet, contradicts this advice, so measure it before adopting.
- **Check your prompts when you migrate.** `/claude-api prompt-audit` finds older-model anti-patterns in skills and CLAUDE.md. On one 44-ticket benchmark, migrating cut about 18% of cost and the audit cut another 9%. The audit removed "ritual instructions": a mandatory six-step procedure, a scratchpad rule, a verify-twice rule, and instructions that contradicted each other.
- **Cache mechanics.**
  - The cache lifetime is 1 hour on a subscription and 5 minutes on an API key. A 5-minute write at 120K tokens costs about as much as 25 reads.
  - Events that cause a cache write: a pause longer than the lifetime, an effort change on cloud providers, turning on fast mode for the first time, connecting or disconnecting an MCP server, switching models, and compaction. Set these up at the start and leave them alone.
  - Changing tool definitions or the system prompt clears the cache from that point on.
- **Compaction.**
  - `/clear` is free.
  - `/compact` costs about $0.25 at 150K tokens and pays for itself within about 10 turns. Compact before a break, not after (about $0.75 if the cache is cold). Say what must survive the compaction. A mid-debug compaction can drop the one log line that mattered. `/rewind` returns to an already-cached prefix.
  - The costs docs suggest keeping CLAUDE.md under about 200 lines, since every line is resent on every turn. MCP tool definitions are deferred. Turn off unused servers.
- **Fast mode** costs 2x and up to 2.5x faster. Turn it on at the start of a session.

## Harness Relevance (Hypothesis — Unverified Locally)
- **Always-loaded instruction weight is a cost on every turn.** This is a quantitative reason to keep AGENTS.md, CLAUDE.md and auto-memory lean, and to keep the "Do not preload" rule. Candidate check: line or token budgets for always-loaded files.
- **Ritual instructions cost money.** A mandatory multi-step procedure, verify-twice rules and contradictions are exactly what to audit for in our playbooks. Run `/claude-api prompt-audit` against `.claude/` skills as an experiment, then judge each finding rather than applying them all.
- **Routing rule: small models for lookups, not for writing code; escalate on repeated same-problem failure.** This is consistent with our roster. It also suggests explorers (search and summarize delegates) could run on a cheaper model.
- **Cache-breaking events in an orchestrator session.** Connecting MCP servers or switching models mid-session invalidates the cache. A long-lived single orchestrator benefits from a stable tool and MCP set.
- **Compaction hygiene.** Compact at natural breaks and name what to keep. This aligns with handoff rules: scope, decisions, references and unresolved work.
- Overlap: GUIDE.md §3 (Opus 5.5 effort defaults; Fable for hard work) and `sources/anthropic/claude-opus-5-5.md`. The pricing and caching mechanics are new.

## Source
- Canonical URL: https://claude.dev/blog/what-a-task-costs-on-opus-5-5/
