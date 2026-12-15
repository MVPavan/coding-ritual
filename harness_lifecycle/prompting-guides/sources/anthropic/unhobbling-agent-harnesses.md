<!-- Citation excerpt, not a verbatim capture. Source: https://claude.dev/blog/unhobbling-agent-harnesses/ (site markdown: https://claude.dev/blog/unhobbling-agent-harnesses.md) — retrieved 2026-12-10. The full article is third-party copyrighted text and this repository has a public-capable remote, so these notes restate its points in independent wording; the only source wording kept is short phrases in quotation marks. Do not edit; refresh by re-fetching the source and re-deriving these notes. -->

---
title: Unhobbling agent harnesses
url: https://claude.dev/blog/unhobbling-agent-harnesses/
description: "Common anti-patterns to avoid."
author: Lance Martin (Anthropic, Member of Technical Staff)
published: 2026-12-08
form: citation excerpt (independent restatement; source wording only inside quotation marks)
---

# Unhobbling agent harnesses

## Framing

- Thesis: a harness trades scaffolding against leaving Claude room to work; as Claude improves, scaffolding that no longer pays should come out.
- A conceptual figure shows a "goldilocks" amount of structure per model: the newer model's performance curve peaks higher and further toward the low-structure end.
- The post lists anti-patterns and points to two audit commands (prompt-audit, harness-audit) shipped in the claude-api skill.

## Patching a gap that Claude no longer has

### Verification rituals

- Older models reported tasks finished without checking them, so harnesses inserted generic self-check instructions (the post's example: "double-check your work").
- From the Opus 5 release on, the models tended to check their work unprompted, and Anthropic's documentation now advises deleting such ritual instructions.
- Toy support-desk benchmark, Opus 5.5: a ritual requiring a second order lookup after each refund or escalation raised mean cost per ticket about 23% (1.59¢ to 1.95¢, all 44 tickets) and gave no quality gain.

### Redundant review steps

- Because older models drifted on long tasks, harnesses inspected intermediate actions or stages; with Opus 4.5 an evaluator agent tested an app after every build stage.
- With Opus 4.6 that evaluator was moved to one completion check on the finished application; Claude Code `/goal` and Managed Agents dynamic workflows (beta) now serve such end-of-work checks.
- Benchmark: a reviewer model gating each tool call lifted per-ticket cost about 89% (1.81¢ to 3.42¢) with no accuracy gain.

### Reasoning scaffolds

- Before native thinking, harnesses had Claude reason in its visible output or in tags, and later through dedicated "think" tools between tool calls.
- Interleaved thinking from Claude 4 onward made think tools unnecessary in most cases; with Opus 5.5, asking Claude to write its reasoning out can get a request declined.

## Telling Claude how to solve problems

- Scaffolding can dictate a route to the answer when Claude would often find a better one; the figure contrasts a fixed five-step route with Claude's own two-step route to the same end.

### Fixed process guidance

- Older models needed procedure: Opus 4.5 needed long builds broken into sprints to stay coherent, while Claude Code had rules against errors such as deleting files.
- For Opus 5 and Fable 5, Claude Code cut more than 80% of its system prompt, many fixed rules included, without a measurable drop on coding evals; the judgment moved from the prompt to the model.
- Example: a default rule against writing comments, fixed in advance and wrong for heavily documented codebases, gave way to an instruction to follow the existing code's "comment density, naming, and idiom".
- Fermat's Last Theorem (FLT) formalization, two different runs compared: early attempts lost track of the project, so the team moved to Prove2Me, a platform that structured how agents split and tracked work, and an internal research model ("roughly comparable to Claude Fable 5.1") completed the proof. A later run replaced Prove2Me with general tools (git, a SQL database) and let an early Fable 5.2 build decide how to coordinate; starting from parts of the earlier proof, it finished sooner with one-third of the output tokens. The runs differ in model and starting point, so this is not an isolated tool ablation.
- Figure for the later run: a 30-hour run, a 1,000-agent team, a database the lead agent populated with tables (announce, assign, notes, subtasks, landed, then others); by hour 30, 36,612 writes and 311,734 reads, the notes table busiest at 20,625 writes and 177,177 reads.

### Narrow tools

- A tool set fixes which actions are possible. Single-purpose tools make an action easy to find for weaker models; for stronger models they cap what can be done, because their scope was chosen in advance, while general tools offer a familiar interface with broad reach.
- In the later FLT run, agents were given a common SQL database where a messaging tool might have been, and Claude designed its own tables for announcements, assignments, notes, subtasks and completed work.

### Mis-calibrated sub-agents

- Older harnesses partitioned context across preset sub-agent roles and forced delegation decisions.
- Claude now handles context better and spawns sub-agents unprompted; in several enterprise deployments, one agent using skills to manage context often beat a preset team of specialist sub-agents.
- Benchmark: forcing fact-finding through a specialist, versus only making one available, lifted per-ticket cost about 55% (1.63¢ to 2.52¢); the specialist did its own lookups and Claude frequently repeated them.

## Hiding or distorting resource signals

- Claude often chooses its approach better when it can see its available time and spending and knows the intended level of effort. Figure: an invisible limit cuts work off mid-task, a visible but too-small limit prompts an early wrap-up, and a visible limit that fits the work lets it finish.

### Undersized token budgets

- Token consumption differs across models, so a budget tuned for one may starve another; thinking is always on with Opus 5.5 and was off by default through Opus 4.8.
- Benchmark: a shift of 12 tickets with a visible 6,000-token countdown that nothing enforced. As it ran down, Claude halted and wrote hand-off notes no one consumed. Late shift (the final five tickets of each shift, over 18 shifts): 37 of 90 resolved (41%) versus 90 of 90 (100%) with a 40,000-token countdown, a 59-point gap.

### No sense of time

- A timeout without a visible elapsed-time clock can lead Claude to misjudge time spent: it may begin work it cannot complete, or quit while time remains to check its work.
- Opus 5.5 reacts strongly to displayed elapsed time; with a time budget it can pace its work and may keep more sub-agents running in parallel to finish earlier.

### Boosters

- Emphatic words (the post cites "IMPORTANT, MUST, or CRITICAL") were added when models followed instructions less reliably.
- Claude now follows the system prompt more closely and the effort parameter sets how much it works; the post calls boosters "a secondary, uncalibrated effort signal".
- Benchmark: telling Claude to take extra care on every ticket led it to add a refund-history check on refund tickets, lifting cost about 11% (1.59¢ to 1.77¢).

## Adding and removing structure

### Overall guidance (the post's checklist, restated by topic)

- Verification: check finished work against explicit done-criteria; feed concrete failures back to Claude with a retry limit; drop redundant self-check instructions and mid-task quality reviews.
- Effort: steer effort through the effort setting rather than emphatic words or scripted reasoning; when output seems shallow, trial a higher effort level before writing more instructions.
- Process guidance: give the goal, why it matters, and done-criteria; fix steps only where sequence or completeness is essential; delete stale rules, and for each surviving rule explain its trigger and purpose.
- Tool design: favour general tools with simple interfaces (shell, SQL) over overlapping single-purpose ones; retain a narrow tool if it guards a boundary or tests show it helps.
- Multi-agent: tell Claude in which situations delegating to sub-agents pays off; do not require delegation; let Claude split work along the context each piece needs; avoid preset roles such as ones copied from an org chart.
- Resource signals and persistence: expose the actual time and token limits; state whether speed or full use of resources is preferred; if Claude quits early, name the stops to avoid while keeping needed approvals; do not set limits below what the task needs, but keep hard limits as a safety net.

### Applying this guidance

- Claude Code users can run `/doctor prompt-audit` on `CLAUDE.md` and skills; custom Claude Platform harnesses can run `/claude-api prompt-audit` and `/claude-api harness-audit`.
- Eight anti-patterns (five prompt, three harness) were planted one at a time and audited separately; averaged, the audits lowered cost per ticket about 23% (2.23¢ to 1.72¢) and lifted accuracy about 0.8 points (99.1% to 99.9%). The authors planted the patterns themselves and say to "treat this as illustrative".
- The advice may not suit every harness: measure with evals before and after applying audit suggestions, comparing score and cost.
- For unattended runs, offer Claude a tool for reporting task or environment trouble (a missing file, a broken credential, a tool that fails silently); such reports surface harness problems. The harness audit proposes this tool where it is absent, and saved reports, where a project keeps them, serve the audit as evidence.
- Both the advice and the right amount of structure are expected to shift as Claude improves; the commands will be updated accordingly.
