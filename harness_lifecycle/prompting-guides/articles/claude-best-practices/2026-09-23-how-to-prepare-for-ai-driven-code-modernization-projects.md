<!-- Citation excerpt, not a verbatim capture. Source: https://claude.com/resources/articles/how-to-prepare-for-ai-driven-code-modernization-projects — retrieved 2026-12-18. Independent restatement; source wording only inside quotation marks. -->

---
title: "How to prepare for AI-driven code modernization projects"
url: "https://claude.com/resources/articles/how-to-prepare-for-ai-driven-code-modernization-projects"
published: "2026-09-23"
retrieved: "2026-12-18"
section: "best-practices"
tags: [code-modernization, certificate, promotion-policy, tiered-review, adversarial-review, pilot-then-scale, fix-the-workflow-not-the-change, cost-estimation]
harness_surfaces: [verification, review, delegation, workflow, cost]
status: "captured"
---

# How to prepare for AI-driven code modernization projects

## What This Article Is About
A "Notes from the Field" piece from Anthropic forward-deployed engineers about the organizational groundwork for large, agent-driven code modernizations. When agents write changes quickly, the bottleneck moves from producing changes to getting the organization to review and promote them. The article sets out six steps: target, certificate, promotion policy, prerequisites, agentic workflow, and run.

## Detailed Summary & Key Patterns
1. **Define the target.** There are three types. *Uplift* is a same-stack version bump. *Transform* is a cross-stack rewrite that keeps behavior fixed. *Reimagine* is a greenfield rebuild with changed behavior, and it needs a written behavioral spec. Settle the type up front, or it comes back later as arguments over whether a given change is "correct". Map the codebase and extract business rules with source citations (the plugin's assess, map and extract-rules commands), and supplement with interviews and docs. Justify the project on risk reduction more than cost.
2. **Define the certificate.** This is the set of conditions every change must meet, each "checkable without a human in the loop". The workflow iterates on a change until it passes or flags it for a human. Candidate conditions:
   - the original tests pass;
   - Claude-authored tests pass;
   - a coverage threshold is met;
   - performance stays within bounds;
   - "Independent adversarial reviews by Claude, each in a fresh context window", find no blocking issues;
   - computer-use UI regression checks pass;
   - old and new produce the same output from the same input;
   - state and wire formats round-trip;
   - a staging soak shows no regressions;
   - static and security scans are clean;
   - the build is clean and types check.

   Write the certificate with the reviewers. A useful test: would they be comfortable merging on its evidence alone? Reimagine projects are hardest because the spec is less objective, so expect to revise the certificate. If the existing evidence is thin, use Claude to build it first (a replay harness, a prod-parallel setup, more tests).
3. **Set the promotion policy.** A tiered review path agreed in advance. Tier changes by blast radius and agent confidence, and keep full review for critical paths. **Fix recurring flags at the source**, in the workflow or certificate, rather than reviewing each one. Design the review output format with the reviewers. Route subject-matter experts straight to the highest-risk tiers and flagged decisions. Use SME time early to tune the workflow on samples, which is the reverse of review-at-end. The directive should come from the top so that responsibility is shared.
4. **Prerequisites.**
   - Environment: a dedicated host and test capacity.
   - Codebase and CI/CD: a dependency map, a code-freeze policy and a comms plan.
   - Teams: reviewer time set aside.
   - Security: approved model access; least privilege (write only to modernization branches, no production credentials); secrets and PII scrubbed; every PR traceable to an agent transcript and certificate evidence; dependency license and vulnerability checks.
5. **Build the workflow.** A Claude Code dynamic workflow fans the work out to parallel subagent workstreams. Put the target, certificate, policy and data on the filesystem or MCP as the knowledge base. SMEs review extracted rules and skills before anything depends on them. "You should modify the workflow, not each change, when issues surface."
6. **Run.** Do one small partition end to end, through promotion, and fix problems while they're cheap before scaling. In-place uplift: partition from the leaves inward, freeze one partition at a time, and gate CI so a modernized partition can't regress.

**Cost.** The drivers are how much is read versus changed, how heavy the certificate is (verification is usually the bigger share), test writing and repair, and reconciliation with other teams' merges. Measure tokens on the pilot and extrapolate a cost floor. Put expensive verification behind cheaper gates. Use Sonnet for mechanical, certificate-checked work and stronger models for hard transformations and adversarial review. Analyse retry rates, because several cheap attempts can cost more than one expensive one.

**Beyond.** The workflow, certificate, policy and evidence trail are reusable assets. Codify them as a playbook.

## Harness Relevance (Hypothesis — Unverified Locally)
- **The "certificate" is a clean name for per-unit acceptance**: machine-checkable conditions plus fresh-context adversarial review. It matches bead `--acceptance` and our review loop. "Independent reviews, each in a fresh context window" supports fresh delegates for review rather than forks.
- **"Fix recurring flags at the source" / "modify the workflow, not each change"** is the same principle as "a lesson becomes a check". Apply it to repeated review findings in the Sol loop: cluster recurring finding classes and fix the brief, playbook or check.
- **Cheap gates before expensive verification.** Order checks in `.repo-context/verification.md` so fast deterministic ones run before model review.
- **Pilot, then extrapolate cost.** Useful for any `autopilot-full` or batch-bead run: one bead end to end first, measure, then scale.
- Overlap: none with GUIDE.md / `sources/anthropic/`. Related: `2026-11-25-migrating-api-to-rust.md` and `2026-12-17-the-path-to-an-ai-native-sdlc-where-and-how-to-start.md`.

## Source
- Canonical URL: https://claude.com/resources/articles/how-to-prepare-for-ai-driven-code-modernization-projects
