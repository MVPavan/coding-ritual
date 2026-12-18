<!-- Citation excerpt, not a verbatim capture. Source: https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop — retrieved 2026-12-18. Independent restatement; source wording only inside quotation marks. -->

---
title: "Building agents: When to fold subagents into your main agent loop"
url: "https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop"
published: "2026-10-22"
retrieved: "2026-12-18"
section: "best-practices"
tags: [subagents, single-agent-loop, progressive-disclosure, skills, tool-search, evals, conways-law, migration]
harness_surfaces: [cos, worker, prompting-guide, eval]
status: "captured"
---

# Building agents: When to fold subagents into your main agent loop

## What This Article Is About
Anthropic's Applied AI team (also tagged Perspectives) reports that across several enterprise deployments, a **single agent with skills** often beat both a one-giant-prompt design and an orchestrator-plus-specialist-subagents design on quality, frequently at lower cost and latency. It explains when subagents still make sense, the org failure modes that produce subagent sprawl, the target single-loop design, and a staged, eval-gated migration path (with a "migration kit" of Claude API skills).

## Detailed Summary & Key Patterns

**Observations.** One company's dozen customer-facing specialist subagents made a consistent on-brand voice hard and added latency. Typical over-built designs: intent classifier → fixed multi-step pipeline → user-segment buckets → separate recommendation branches → orchestrator on top; often one clear system prompt, 4–5 thin data tools and firm output guardrails would cover most of it.

**Keep subagents when:** (1) a single loop shows measurable degradation from context bloat; (2) parallel tasks benefit from fresh, discardable context windows; (3) a single agent struggles to select tools or the prompt has conflicting instructions. Anti-pattern: one subagent per team or problem type — the architecture mirrors the org chart (Conway's law).

**Large-org failure modes:** lossy context exchange between agents; **subagent sprawl** (hundreds overlapping, unowned); the **"Frankenprompt"** (every team adds a sentence → conflicting rules, no consistent voice); unvetted, overly local evals with no owner of the whole, giving leadership watered-down scores; latency (one customer saw ~2× faster runtime with a single loop).

**Why a single loop with progressive disclosure:** skills and tools appear as short descriptions and load fully on demand (tool search with deferred loading). (1) Shared context produces better answers — an agent that saw each earlier step can connect them, versus summaries handed back; fewer lossy handoffs. (2) Progressive disclosure removes the main reason to split (bloat) — Claude Code cut its system prompt >80% for advanced models partly this way. (3) Models are more capable (since Opus 4.5); Opus 5.5 and Fable 5.1 can't turn thinking off and increasingly narrate progress and self-check, making harness pieces redundant; simpler loops port to new models more easily — rigid multi-agent structures often blocked new models from doing more. Requires discipline: managed system prompt, skill/tool descriptions that trigger correctly, deliberate context/memory/note-taking. **One small central team owns end-to-end quality and the system prompt, vetting every new tool and eval.** If going multi-agent, start with the simplest pattern (generator-verifier, orchestrator-subagent) and **divide by context, not problem type** — give each subagent work needing little from the rest and returning a compact result (independent research paths, clean-interface components, black-box verification); splitting by problem type creates a "telephone game".

**Target single-loop design:** one model, one context window, open-ended tool loop with harness-set limits (turn/cost budgets, write gates); each turn the model emits a batch of tool calls run in parallel, raw results return to the same model, which chooses another batch, a user question, or an answer; stops on answer or budget, optional goal/verifier check after; the model writes and revises its own plan in context (the key change: planner = executor, so it can change course mid-turn). Code-driven plan rewriting from rule catalogues goes away; ordering and domain procedure → skills; hard limits (validation, approval gates) and mid-conversation needs (memory lookup) → tools; code still preloads cheap, nearly-always-relevant context (entity resolution) and handles mechanics (payload construction, stream parsing, clarification resume) inside tools.

**Migration in stages:**
- *Task-completion evals first:* one shared end-to-end set owned centrally + small per-skill sets owned by teams; 10 golden examples is enough to start. Grade the final message against a rubric; while an orchestrator exists, track routing accuracy; after folding, track whether the right skill/tool was used; move toward task-completion evals for architecture comparisons. Hard-to-replay systems: timestamp key events so they can be replayed as targeted evals.
- *Combine domain agents:* build the end-to-end eval before the first merge; fold by shared context starting with the most-used; merge specialists that chain on each other's output, touch the same data, or are called together (a frequent A→B sequence in traffic = tightly coupled pair).
- *Subagents as tools:* where a subagent is kept, call it as a tool so the main agent holds the conversation; full handoff only if it must talk to the user directly. Enables a shared response schema, verifying conclusions against real data, trimming synthesis input, and a baseline — but each call is still a lossy summary, a nested loop adding latency, with its own prompt/owner/evals.
- *Fold via skills and tools:* one at a time — prompts → skills, API calls → MCP tools; compare with/without. **Inspect which tasks flipped, not just the score:** in a sample support agent, folding lowered latency but broke a previously passing process (the main agent answered from the order-lookup tool instead of asking the shipping specialist for delivery date). Ensure an eval task exists for every production agent chain and every must-not-break rule, and **run each task more than once** (that break appeared in one of two runs).

**How many teams contribute to one agent:** teams shift from owning agents to owning skills and tools; a small central team owns the system prompt and end-to-end quality.
- *MCP tools* for actions, live reads, fixed-shape results (and to keep calling subagents mid-migration). Group by user intent, not one per API — tool choice degrades beyond ~30–50 tool definitions. Use tool search with deferred loading. Move hard preconditions into tools (if Y needs X's output, Y's tool checks and returns an actionable instruction); per-user permissions enforced in tools with plain-language refusals, so one loop serves different access levels.
- *Skills* for how a team works (steps, rules, judgement calls). Give maintenance back to skill authors; Claude can build/test/prune skills; per-team DRIs keep skills well-crafted, distinct and shipped with evals. `/skill-creator` authors and audits (trim, dedupe, restructure); `/skill-doctor` shows each skill's cost and usage to delete dead weight.
- *Knowledge bases* for occasionally needed reference (policies, metric definitions, specs) behind a search/lookup tool or as reference files inside a skill — avoid code that pastes it into prompts.

**Migration kit (Claude API skills):** `/claude-api build-eval`, `prompt-audit` (flags instructions written for older models, proposes diffs), `hillclimb` (iterate an app against an eval — e.g., folded vs kept), `cost-optimize` (caching, trimming tokens, effort, model choice, one change at a time). Principle: "measure, change one thing at a time, and keep what holds up" — fold one subagent, keep it separate only if the folded version scores worse.

## Harness Relevance (Hypothesis — Unverified Locally)
- **Directly supports our single-orchestrator memory and the "no preset sub-agent roles" GUIDE.md line.** Adds testable specifics: divide delegation by context (independent research, black-box verification), not by problem type; that's how our implementer/reviewer split already works.
- **Frankenprompt / small central owner** maps to AGENTS.md ownership: keep one owner for AGENTS.md and route team-specific knowledge into skills — consistent with `authoring-for-agents`.
- **Inspect flipped tasks and run each eval task ≥2 times** — adopt for skill-change evals; single runs hid a regression in their example.
- **Tool count ceiling (~30–50) and intent-grouped tools** — check our MCP/tool surface size in COS sessions.
- **Hard preconditions inside tools with actionable refusals** — pattern for our scripts (e.g., a check script that tells the agent what to do next rather than a bare failure).
- **/skill-doctor usage/cost data** — candidate input for skill-curation (retire dead skills).
- Overlap: `sources/anthropic/unhobbling-agent-harnesses.md` ("Mis-calibrated sub-agents"; +55% cost when forcing a specialist) and GUIDE.md §3 "Harness structure". This is the fuller primary article on that point.

## Source
- Canonical URL: https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop
