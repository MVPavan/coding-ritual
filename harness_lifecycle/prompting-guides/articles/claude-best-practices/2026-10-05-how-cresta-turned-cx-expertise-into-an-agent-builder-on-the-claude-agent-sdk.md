<!-- Citation excerpt, not a verbatim capture. Source: https://claude.com/resources/articles/how-cresta-turned-cx-expertise-into-an-agent-builder-on-the-claude-agent-sdk — retrieved 2026-12-18. Independent restatement; source wording only inside quotation marks. -->

---
title: "How Cresta turned CX expertise into an agent builder on the Claude Agent SDK"
url: "https://claude.com/resources/articles/how-cresta-turned-cx-expertise-into-an-agent-builder-on-the-claude-agent-sdk"
published: "2026-10-05"
retrieved: "2026-12-18"
section: "best-practices"
tags: [customer-story, meta-agent, agent-sdk, deterministic-vs-flexible, eval-on-model-upgrade, execution-path-eval, skills-as-memory]
harness_surfaces: [eval, skills, memory]
status: "captured"
---

# How Cresta turned CX expertise into an agent builder on the Claude Agent SDK

## What This Article Is About
A customer story from the "How startups build with Claude" series. Cresta built Conductor, a natural-language meta-agent that helps teams design, implement, evaluate and improve customer-experience agents. Conductor runs on the Claude Agent SDK as its execution harness. Cresta reports that it cut initial deployment time "roughly in half" in early use.

## Detailed Summary & Key Patterns
- **Layering.** The Agent SDK handles the general work: gathering context, calling tools, and writing and running code. Conductor adds Cresta's domain workflows, tools, conversation data, policy, observability and verification on top. Cresta's rule was to build only what draws on its unique advantage and to take the rest off the shelf.
- **Knowledge flywheel.** After an agent is built, Conductor helps the builder turn what they learned (patterns, business rules, evaluation approaches) into a reusable memory artifact, shared with the team as a skill. Signals from production feed the next round of improvement.
- **Deterministic vs flexible.** Going fully deterministic produces a "giant decision tree". Critical workflows in regulated industries must always work. Conductor uses historical conversations to find where a human stays in the loop and which requirements must be hardened. The deterministic parts are tested against their requirements, and the tests are revised when the business rules change.
- **Evaluating the meta-agent.** Conductor runs a fixed set of build tasks: build an agent, write a test case, change an existing agent, and do a root-cause analysis. Each task is scored on four dimensions: **Outcome** (is the artifact usable?), **Execution path** (did it use the right tools and the required context?), **Quality** (how does it compare with a curated reference?) and **Resource use** (time and model usage).
- **Regression gate.** The same tasks and the same scoring are rerun whenever a new model ships or the framework changes, "before anyone commits to the change".
- Requirements and edge cases captured during a build become tests in Conductor's evaluation module, which keeps the hardened workflows reliable as policies change.
- **Best-practice table.** Dogfood the product internally until its output matches what an expert engineer would build. Draw a hard line between your unique advantages and what you can take off the shelf. Harden only the critical workflows. The initial build is "about 20%" of the effort; the other 80% is testing, optimization and continuous improvement, so design tooling around the iteration loop.

## Harness Relevance (Hypothesis — Unverified Locally)
- **Execution-path scoring.** Beyond checking the outcome, score whether the agent used the right tools and context. This maps to evaluating our routing: did `mvp-mode` pick the right playbook, and were the required references read? That could be a dimension in harness evals.
- **A fixed task suite rerun on every model or harness change** is a cheap regression gate for harness edits, comparable to the adopter reproducers.
- **Lessons become shareable skills.** This is the same flywheel as our learnings → checks/skills path. It reinforces "verified lesson → check" rather than prose memory.
- **Harden only what must never fail.** This is consistent with turning hard rules into hooks or CI and leaving judgment to prose.
- Overlap: none with GUIDE.md / `sources/anthropic/`.

## Source
- Canonical URL: https://claude.com/resources/articles/how-cresta-turned-cx-expertise-into-an-agent-builder-on-the-claude-agent-sdk
