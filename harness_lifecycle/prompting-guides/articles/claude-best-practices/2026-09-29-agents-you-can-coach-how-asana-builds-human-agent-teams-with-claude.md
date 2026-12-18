<!-- Citation excerpt, not a verbatim capture. Source: https://claude.com/resources/articles/agents-you-can-coach-how-asana-builds-human-agent-teams-with-claude — retrieved 2026-12-18. Independent restatement; source wording only inside quotation marks. -->

---
title: "Agents you can coach: how Asana builds human-agent teams with Claude"
url: "https://claude.com/resources/articles/agents-you-can-coach-how-asana-builds-human-agent-teams-with-claude"
published: "2026-09-29"
retrieved: "2026-12-18"
section: "best-practices"
tags: [customer-story, human-agent-teams, shared-memory, memory-write-authority, role-scoped-access, visible-agent-work, planning-bottleneck]
harness_surfaces: [cos, memory, tracker, permissions]
status: "captured"
---

# Agents you can coach: how Asana builds human-agent teams with Claude

## What This Article Is About
The third post in a series on human-agent teams. It interviews Asana's CPO, Arnab Bose, about agents ("AI teammates") that work inside Asana's Work Graph. These agents have defined roles, get assigned tasks, post activity where people can see it, and keep a shared memory. The article covers role and access design, who can train an agent versus who can only use it, keeping agent work visible, and three jobs Asana has handed to agents.

## Detailed Summary & Key Patterns
- **Structure the work before agents act on it.** People talk unstructured inputs through with Claude, then log what's actionable as projects and tasks. Agents act on that structure using persistent memory, their own credentials and shared context.
- **Role plus scoped access.** Each agent is built around a role (content writer, insights analyst, intake specialist…) and comes with pre-built skills and integrations. Its profile lists its purpose, users, admins, instructions, skills, integrations and permissions. An agent's effective access is capped by the permissions of the person who triggers it. Users and admins are named separately.
- **Split working with an agent from training it.** Anyone can give feedback on a task, but that feedback applies only to the current task. Only admins and editors can commit feedback to permanent memory, or undo or delete it. The team that owns the standard (for example, comms for brand voice) administers the agent. "One or two people" become experts and everyone else benefits.
- **Keep agent work visible.** The agent posts its research plan and steps on the shared task, so reviewers can see the prompt and the back-and-forth, steer it, and revise the instructions. A one-on-one agent loses that shared context.
- **Three jobs.**
  1. *Product Q&A from Slack.* A question becomes a task. The agent answers with source links if approved guidance exists. If there is none, it files a product-gap task. If the same question keeps coming up, it files a task for the enablement team to update the docs.
  2. *At-risk renewals digest.* The agent reads every at-risk task and writes a daily digest with positive momentum, negative momentum and follow-ups, first globally and then by region. Leaders ask follow-up questions and coach it, so the report improves with each run.
  3. *Engineering planning with Command.* Automated feedback→PR loops bloated release cycles: "Code generation is now no longer the bottleneck"; planning and decisions are. Agents fill an unplanned board, people decide what goes into a cycle, and the cycle is forecast with optimistic, balanced and conservative estimates. Tickets can be assigned to people or coding agents, and the data is exposed over MCP.

## Harness Relevance (Hypothesis — Unverified Locally)
- **Memory write authority.** "Feedback applies to the current task; only owners commit to permanent memory." This matches our rule that persistent memory is written only on request, and that AGENTS.md and skills are owner-owned. It argues for keeping the learnings → check path gated by the owner or coordinator, not by any worker.
- **Repeated questions become a doc-fix task.** A recurring-question detector is a cheap way to find gaps in the harness docs. Repeated owner corrections could open a bead to fix the unit that caused them.
- **Planning is the bottleneck, not code generation.** This supports the COS/tracker investment and the human gate on what enters a phase. Agents should fill an "unplanned" backlog (deferred beads) and leave promotion to people.
- **Visible agent work.** Bead comments and notes as the shared, auditable record of what a worker did fit this pattern.
- Overlap: none with GUIDE.md / `sources/anthropic/`.

## Source
- Canonical URL: https://claude.com/resources/articles/agents-you-can-coach-how-asana-builds-human-agent-teams-with-claude
