<!-- Citation excerpt, not a verbatim capture. Source: https://claude.com/resources/articles/how-the-claude-code-team-uses-artifacts — retrieved 2026-12-18. Independent restatement; source wording only inside quotation marks. -->

---
title: "How the Claude Code team uses Artifacts"
url: "https://claude.com/resources/articles/how-the-claude-code-team-uses-artifacts"
published: "2026-12-16"
retrieved: "2026-12-18"
section: "best-practices"
tags: [artifacts, living-documents, scheduled-tasks, review-briefs, midputs, dashboards]
harness_surfaces: [cos, tooling, memory]
status: "captured"
---

# How the Claude Code team uses Artifacts

## What This Article Is About
How the Claude Code team decides what kind of artifact (document, dashboard, prototype, small tool) to have Claude build, and how much upkeep each deserves. The organising question is "how long will this artifact remain relevant?" — ephemeral artifacts need no upkeep; living ones need a named owner or a scheduled task plus live data.

## Detailed Summary & Key Patterns

**Two kinds of artifact.** Example: in October the team made a "Project Tracker" (goals, milestones, owners, rules) and a meeting brief on the same day; the brief was never reopened after the meeting, the tracker became the living source of truth.

| | Ephemeral | Living |
|---|---|---|
| Job | one moment (meeting, review) | ongoing work (project, launch) |
| Audience | a few people, once | someone returns repeatedly |
| Data | snapshot | live via connectors (Claude Data) or refreshed by a scheduled task, showing last-refresh time |
| Upkeep | none | named owner or scheduled task |
| Ends | when acted on | when the initiative ends |
| Examples | meeting brief, rollout timeline, review brief, mockup | tracker, standing dashboard, reference page |

Artifacts can drift from one kind into the other.

**Ephemeral examples.**
- *Hypothesis test:* a rollout timeline visualised where time went; the engineer's hypothesis about long bars was checked by Claude and turned out false; one refresh, done.
- *Temporary catch-all:* community-event feedback collected live into one artifact, organised by category by end of night; Claude Meetings (beta) whiteboards capture call discussions and are discarded once processed.
- *Review briefs:* an artifact explaining a batch of changes from first principles for a low-context reviewer; discarded after merge.
- *"Midputs"* (UXR team term): intermediate work between input and output, e.g., a prototype between idea and formal change request. One engineer had Claude put every open design decision on one artifact — description, diagram, example, Claude's recommendation with evidence; the engineer picked, overruled Claude on a couple, Claude then built it; the format was saved as a reusable skill.

**Living examples.** A project tracker referenced by item number in weekly recaps, kept current by Claude Tag routines with a change log; a Data Science launch dashboard pulling live KPIs through connectors (extended on request); a personal review queue listing every change awaiting review with before/after states and short UX videos, kept current by scheduled tasks.

**Mechanics for keeping living artifacts current.** One stable URL, each publish a new version, any fresh session can update it; connector calls on each visit use the *viewer's* connectors by default; per-viewer or shared stored data capped at 100MB by default (use a separate backend via connector if larger); point a cloud-run scheduled task at a published artifact so updates continue with the owner's laptop closed. Available in Claude Code and Claude apps on paid plans.

**Harvest before discarding.** Check whether the prompt or layout is worth keeping — the design-decisions format became a skill; a survey-exploration artifact's topic list and filters moved into the team's permanent research tool.

**Starter prompts:** "Make an artifact that shows [X]" and, for living ones, ask for daily team use with live data from a named connector and a visible last-refreshed time.

## Harness Relevance (Hypothesis — Unverified Locally)
- **Ephemeral vs living classification** maps onto our split between `scratchpad/` (ephemeral) and tracked `docs/`/dashboards (living). A COS rule "state the expected lifetime before producing a report" could stop reports accumulating without owners. Note: user memory says keep dashboards as local files, not claude.ai Artifacts — the *pattern* transfers, the product does not.
- **Design-decision "midput"** (all open choices on one page, each with recommendation + evidence) closely matches `settle-open-questions` output; worth checking our skill produces this one-page shape.
- **Review brief for low-context reviewers** is analogous to delegation briefs for Sol reviews; the `pr` skill's visual-of-change requirement overlaps.
- **Harvest step**: before deleting scratch artifacts, ask whether the prompt/layout should become a skill — a cheap addition to session closeout.
- Overlap: none with GUIDE.md / `sources/anthropic/`.

## Source
- Canonical URL: https://claude.com/resources/articles/how-the-claude-code-team-uses-artifacts
