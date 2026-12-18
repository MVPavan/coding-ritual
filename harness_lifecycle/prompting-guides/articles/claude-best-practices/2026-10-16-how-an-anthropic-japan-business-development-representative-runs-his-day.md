<!-- Citation excerpt, not a verbatim capture. Source: https://claude.com/resources/articles/how-an-anthropic-japan-business-development-representative-runs-his-day — retrieved 2026-12-18. Independent restatement; source wording only inside quotation marks. -->

---
title: "How an Anthropic BDR in Japan runs his day with Claude Managed Agents"
url: "https://claude.com/resources/articles/how-an-anthropic-japan-business-development-representative-runs-his-day"
published: "2026-10-16"
retrieved: "2026-12-18"
section: "best-practices"
tags: [managed-agents, agent-fleet, single-responsibility, shared-memory, coordinator-agent, versioned-instructions, advisor, sales]
harness_surfaces: [cos, memory, worker]
status: "captured"
---

# How an Anthropic BDR in Japan runs his day with Claude Managed Agents

## What This Article Is About
A first-person account by a non-developer business development representative on Anthropic's Japan team who built a fleet of scheduled single-purpose agents ("the Nakama") for lead routing, triage, replies, CRM updates and meeting follow-ups, prototyped with skills + scheduled tasks + a shared folder in Claude, then moved to Claude Managed Agents for versioned instructions, background schedules, shared memory and credential vaults. The fleet saves about 60 hours a week.

## Detailed Summary & Key Patterns

**Starting point.** Mornings went to routing/qualifying leads and writing Japanese/English emails; CRM updates lagged a day or more. The first workflow was "scrappy": hand Claude one piece at a time, correct it, save the corrections. Sharing with teammates meant zip files of skills + Markdown knowledge files and setup questions; his own setup drifted because each agent (skill + scheduled task + shared folder) was edited from many different chats. Goal: define each agent once, in one place, with a change history.

**Fleet design — one clear job per agent** (easy to reason about and debug), Japanese names:
- **Furiwake (sorting):** routes daily inbound leads to reps balancing load, priority and who is in; posts a full assignment report to Slack.
- **Sabaki (handling):** qualifies and categorises his leads against preset criteria, takes the category's defined next step (self-serve reply or custom first email), updates Salesforce, drafts first-touch email from the shared knowledge base.
- **Henji (reply):** hourly inbox scan; drafts replies in the thread's language.
- **Shoudan (opportunity):** pushes customer-interaction updates into Salesforce.
- **Nokori (what remains):** end of day — reads calendar and meeting transcripts, summarises, drafts follow-ups.
- **Coordinator:** the fleet's operations manager; updates agents' instructions and the knowledge base between runs. Change requests are written in plain language in a Slack channel where **only the owner may post instruction changes**; the coordinator polls about every 15 minutes and applies them.

**Prototype → Managed Agents mapping:** skill → agent system prompt; scheduled task → deployment schedule; shared laptop folder → memory store. Recommendation: start in Claude, move when you have more agents than you can track. Managed Agents benefits: runs in the background regardless of laptop; cadence/timezone set beside the agent's instructions and tools (no side cron); step-by-step run inspection; **scheduled runs keep using the deployed version while you edit**, so half-finished changes don't leak into tomorrow's run; every instruction change saved as a numbered version. **Shared memory learns from edits:** agents diff their drafts against what he actually sent and save each difference as phrasing notes, plus new facts found while researching — a fix made once in Henji stops recurring in Sabaki and Nokori. **Credentials in managed vaults** (OAuth tokens, API keys, PATs); each deployment gets only the vaults it needs, never sees credentials, revocable in one step.

**Handoff to Claude Tag for non-routine follow-ups.** Agents don't block: they post the action item in Slack and tag @Claude, which reads the thread, checks rules and terms, lays out options, drafts what's needed, tags the human for sign-off, and sets itself reminders to check back (e.g., whether the customer and deal desk replied by Tuesday), then reports status in-thread or drafts a nudge. Claude also posts a morning product/pricing brief that the coordinator folds into the knowledge base.

**Week changes.** Human reviews only judgement items; a written rulebook defines each agent's lane and routes pricing questions, sensitive accounts and ambiguous asks to him. Every draft arrives with a short summary at the top. ~60 hours/week saved (counting each task at manual time); freed time goes to customer conversations, outbound strategy, cross-functional work, and helping teammates build fleets.

**Efficiency design.** Common waste: appending to instructions instead of updating them, over-supplying context, running everything on the biggest model at top effort. Remedies: one job per agent keeps instructions focused; scheduled wake-do-stop runs; shared memory reuses corrections. **Model per agent:** rule-following agents (Furiwake, Shoudan) on Sonnet; judgement agents (Sabaki, Nokori) on Opus; the **coordinator on Opus because it edits other agents' instructions and one bad edit propagates everywhere**; Henji (high judgement, highest frequency) on Sonnet with the **advisor strategy** — consults Opus when stuck (plan, correction or stop). Effort set per agent separately from model, raised only where reasoning is hard.

**Lessons:** (1) no need for detailed prompts each time — describe the job once, let Claude draft, fix, and keep the fix; (2) **the knowledge base matters more than the prompt** — a few hundred cheap draft-fix-save rounds made drafts sound like him; (3) give Claude more room sooner — he'd kept knowledge-base and instruction edits for himself unnecessarily.

## Harness Relevance (Hypothesis — Unverified Locally)
- **Single writer of instructions** (only the owner posts change requests; a coordinator applies them; versioned) parallels our rule that AGENTS.md/skill changes go through curation, and argues for treating instruction edits as versioned, owner-requested changes — which git already gives us.
- **Deployed version isolated from in-progress edits** — relevant for plugin publishing: workers should run the published plugin version, not a half-edited working tree. Our `harness-publish` flow already separates source from shipped plugin.
- **Learning from diffs between draft and final** — the owner's edits to COS reports/PR bodies could be harvested into style notes (`unslop`/learnings). Testable: diff a few delegate drafts vs. owner-edited finals and extract recurring edits.
- **Highest-capability model where an error propagates (the instruction editor)** — matches using a strong reviewer for skill/AGENTS.md edits.
- **"Append vs update" instruction bloat** called out as a waste source — reinforces authoring-for-agents pruning.
- Overlap: none with GUIDE.md / `sources/anthropic/`.

## Source
- Canonical URL: https://claude.com/resources/articles/how-an-anthropic-japan-business-development-representative-runs-his-day
