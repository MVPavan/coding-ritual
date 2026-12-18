<!-- Citation excerpt, not a verbatim capture. Source: https://claude.dev/blog/getting-the-most-out-of-opus-5-5/ (site markdown: https://claude.dev/blog/getting-the-most-out-of-opus-5-5.md) — retrieved 2026-12-18. Independent restatement; source wording only inside quotation marks. -->

---
title: "Getting the most out of Opus 5.5 in Claude and Claude Code"
url: "https://claude.dev/blog/getting-the-most-out-of-opus-5-5/"
published: "2026-09-22"
retrieved: "2026-12-18"
section: "best-practices"
tags: [opus-5-5, finish-line, stop-rules, no-think-hard, subagent-fanout, task-file, review-prompt, mark-unconfirmed, safeguards, design-anti-defaults]
harness_surfaces: [instruction-files, delegation, review, prompting]
status: "captured"
---

# Getting the most out of Opus 5.5 in Claude and Claude Code

## What This Article Is About
A practical user guide by Addy Osmani to working with Opus 5.5 in Claude apps and Claude Code. It covers how to ask, how to steer long runs, how to check results, app-specific tips, and what happens when a message is flagged by the new bio/cyber safeguards. Three things to try first: hand over the whole task with a finish line and a stop condition; delete "think carefully" lines; and when a long run ends, read first what it needs from you.

## Detailed Summary & Key Patterns
- **Say what "done" looks like, then let it run.** Put the whole task in one message with an explicit finish line ("Done means: …") and an explicit "stop and ask only if …" condition. Opus 5.5 keeps going on long, multi-step work better than Opus 5 did.
- **Stop telling it to "think hard".** It always thinks, and decides how much. In testing, removing a "think carefully" line made replies start sooner with no clear quality loss. Use "Answer directly" for quick replies, or change effort.
- **Add to a running task** by typing a follow-up mid-run, since a restart costs more on long runs.
- **Design work: name the specific styles to avoid.** A general "avoid a generic look" just swaps one default for another.
- **Tell it which stops you want (in CLAUDE.md).** Opus 5.5 sometimes stops to report: a summary naming the next step without taking it, an offer to continue, or choices that don't block the work. The suggested rule, paraphrased: keep going when a step needs no input, and put status in the same message as the next action. Stop only when you can't continue without the user, or before destructive acts (deleting data, force-pushing, changes outside the repository). Keep permission prompts on for destructive commands as well. For pair programming, ask for the opposite: a one-line plan first and a recap at the end.
- **Split big work across subagents and "check its evidence before you accept it".** Finish with one table (for example: service, affected yes/no, evidence).
- **Keep the task list in a file** (for example TASKS.md), ticked as items finish. It survives compaction, and the user reads the file rather than scrollback.
- **Read "what it needs from you" first.** The summary format can be set in CLAUDE.md, for example "Blocked on me / Changed / Found".
- **Review prompt.** Review the diff against main, list only merge-blocking problems, and for each give file:line, why it's wrong, and how to show it fails. One tester said lowest-effort Opus 5.5 caught more bugs than high-effort Opus 5, with fewer false alarms.
- **"Mark anything you couldn't confirm, and say where you looked"** for research and analysis.
- **Apps.** Attach the actual chart or screenshot. Ask it to check long docs for contradictions. Ask for the finished file. In long project chats, add a "treat earlier answers as settled" instruction, but leave it out of long-analysis projects where later steps can expose earlier mistakes.
- **Flagged messages.** Opus 5.5 is the first Opus model with Fable-level bio/cyber safeguards. Most flagged messages move to an older model. In Claude Code: `/model` to switch back, Esc twice to edit, `/config` to be asked first, `/feedback` for a wrong flag. The check covers the whole conversation, including files and search results. Don't ask it to reproduce its internal reasoning in the reply, because that can be declined.

## Harness Relevance (Hypothesis — Unverified Locally)
- **Stop rules are already in AGENTS.md** ("ask when ambiguity materially affects…", authorization list for destructive or outward acts). The article's sharper phrasing, "status notes in the same message as your next action", targets the premature-stop failure in the long-lived orchestrator.
- **Review prompt shape**: blockers only, with file:line, why, and how to show it fails. This matches the `review` skill and the Sol loop's finding format. The "how to show it fails" requirement is worth checking our review brief for.
- **"Mark what you couldn't confirm and where you looked"** matches AGENTS.md "Distinguish certain knowledge from inference". It's a cheap line for research and explorer briefs.
- **Task list in a file** matches bead notes and resume lines.
- **End-of-run "Blocked on me / Changed / Found"** could standardise worker report format for the coordinator.
- Overlap: **high** with GUIDE.md §3 Opus 5.5 (C-01 completion and stop conditions; C-15 checklist) and `sources/anthropic/claude-opus-5-5.md` (official prompting guide: unattended runs, effort, thinking instructions, safeguard refusals, frontend design defaults). This article is the consumer-facing companion. GUIDE.md's precedence rule says the official capture wins. New points here: the CLAUDE.md stop rule wording, the evidence-check on fan-out, and "mark unconfirmed".

## Source
- Canonical URL: https://claude.dev/blog/getting-the-most-out-of-opus-5-5/
