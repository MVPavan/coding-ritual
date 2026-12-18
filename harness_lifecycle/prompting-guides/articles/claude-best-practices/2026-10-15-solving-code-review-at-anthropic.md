<!-- Citation excerpt, not a verbatim capture. Source: https://claude.dev/blog/solving-code-review-at-anthropic/ (site markdown: https://claude.dev/blog/solving-code-review-at-anthropic.md) — retrieved 2026-12-18. Independent restatement; source wording only inside quotation marks. -->

---
title: "How the Claude Code team does code review"
url: "https://claude.dev/blog/solving-code-review-at-anthropic/"
published: "2026-10-15"   # article page date; the claude.com Best practices listing shows 2026-10-16
retrieved: "2026-12-18"
section: "best-practices"
tags: [code-review, layered-review, finding-verification, review-convergence, risk-tiers, review-md, human-attention, incident-evals]
harness_surfaces: [cos, worker, eval, hooks, prompting-guide]
status: "captured"
---

# How the Claude Code team does code review

## What This Article Is About
How the Claude Code team reviews code when Claude writes ~90% of it. From June to September merged PRs more than doubled while the revert share fell more than 40%. They didn't remove review; they moved most reading to machines, spent human attention where risk is, made mistakes fast to undo, and engineered the reviewer to converge. "Did a human read the code?" is treated as an imprecise proxy for "what could go wrong, and which check — automated or human — should catch it?"

## Detailed Summary & Key Patterns

**Purpose and metric.** Review's two jobs: find/fix issues before ship; spread codebase understanding. Review now runs continuously ("like spellcheck") — most changes are reviewed and fixed by Claude before a human looks. Goal: most PRs merge with at most one human (possibly the author) without more reverts/incidents. Human-time metrics: human approvals per PR (median, p95), human comments, time waiting on a person; reverts and incidents are the guardrail (otherwise time just moved to fixing).

**Layers (Swiss-cheese model; rollback catches what slips through all):**
1. **Verified before anyone looks:** give Claude something runnable (tests, build, screenshot vs design) and ask it to *show the output* rather than say it's done; then a fresh-context subagent reviews the diff. Internal pre-PR skills: bug hunt, diff simplification, end-to-end behaviour check; UI changes checked against design guidelines. Boris Cherny estimates verification makes results 2–3× better. **When the reviewer repeatedly flags the same thing, fix it at the source** — skill, lint rule, CLAUDE.md or REVIEW.md. CLAUDE.md: what the project is (stack, conventions, goals, non-goals), short with pointers; the reviewer also flags convention breaks and changes that make a CLAUDE.md line stale. **REVIEW.md** by code owners (checked separately for adherence): what failure looks like in this repo (docs: "it lies"; config: "it misroutes"), nit cap, paths to skip, file+line evidence rather than guesses from names, a summary that starts with a count and says plainly when there's nothing to fix.
2. **AI review on every PR:** reads the diff against the whole repo and the PR's stated intent — does it solve the problem, fit the system, break anything; for bug fixes, look for root cause. Research preview raised internal PRs with substantive comments from 16% to 54%; most >1,000-line PRs get findings, most small ones come back clean. Quick/Standard/Deep per repo. **Findings verified before humans see them:** several agents hunt in parallel, a separate group votes on each finding, posted only with sufficient agreement; style/diagnostic/cleanup-only findings dropped (filters A/B tested). Inline comments sorted by severity and tagged Important / Nit / Pre-existing. **Every finding must be answered** — fixed or resolved with a reason; agents often fix overnight.
3. **Blocking security review** — can't merge with open bug or security findings; false positives cleared by closing with a reason; later fixing commits clear findings automatically.
4. **Blocking automated checks** (lint, types, multi-platform tests, build — dozens per CLI PR). PR template asks how it was tested and how to undo it; Claude may fill it, the requester signs off.
5. **Human approval scaled by risk:** low (docs, copy, internal-only, additive behind a flag) → none once automated + security green; medium (ordinary product changes; sensitive areas such as caching, auto-updater, system prompts) → one; high (highest-risk code and always-two-person paths) → two. **The change sets the tier, not the author** (a classifier sets tier; a second classifier asks if this specific change needs a person anyway; owner-listed sensitive paths and all CI workflow files always need a person). Lighter paths only for trusted authors. **An agent's approval never counts as a human's.** Whoever prompted an agent-written PR counts as a required reviewer. **Approval covers one specific commit**; unvouched new commits (agent pushes, manual merge resolutions) need re-approval.
6. **Merge queue + flags + gradual release:** queue re-runs checks with the change on main; behaviour behind flags to employees first; `latest` then `stable` channels.
7. **Fast detection and rollback:** flags off without deploy; weekly on-call; incident reviews ask which layer should have caught it. Gap acknowledged: no circuit breakers that tighten approval when revert/incident metrics move — engineers want them before more zero-human merges. Slowing down lowers error rate mostly by doing less; prefer faster detection and fixing.

**Improving the reviewer.** Incidents become evals: past incident-causing PRs with fix-forwards and reverts, bugs confirmed by engineers who know the code; reviewer scored daily; reviewer changes kept only if the score improves. **Noise measured by human responses** to comments (fixed / wrong / intentional / doesn't matter) and by running on known-clean PRs counting reports that would induce a harmful change. Written priority: catch real bugs first, cut review rounds second. Noise is costlier with agent authors — agents fix nits, triggering new rounds.

**Convergence.** One CLI PR ran 50+ overnight review/fix rounds. Git blame showed ~59% of repeatedly flagged code predated the reviewer's first pass — later rounds found a few more *old* bugs each time rather than new ones; habitual multi-round review made it worse. Changes: track rounds-to-pass alongside recall; **round cap — after three rounds the reviewer asks the author to step back and reconsider the approach**; diff-only re-review after the first few passes; flag the *class* of bug so all instances get fixed; never repeat posted findings. Nightly review agents scan existing code for old bugs. Results: PRs passing after one round 65%→78%; PRs needing ≥5 rounds 8.9%→1.5%; mean reviews to pass 2.08→1.32.

**Where humans stay:** deciding whether to build it (direction, taste, scope — one team kept human review for outside-team changes to ask "should we even do this?"); risky code (billing, auto-updater, CI workflows); pattern-setting architecture; **reading the evidence** (test output, commands and results, screenshots, findings — "if you can't say what the checks would miss, ask for a real review rather than a quick approval"); owning the outcome.

**Sharing context without reading every diff:** nobody holds a full mental model; ask Claude for an explainer of the exact slice you need (minutes, current code), sometimes as a teaching artifact; open Slack channels expose ongoing work. A one-line copy diff teaches little; an explainer for a module you'll change teaches a lot.

**"You land it, you own it"** works because changes are small, reversible (flags, reverts, staged releases), bar scales with blast radius, regressions surface fast, and it's blameless (incident reviews look at the system). **Changing direction:** cheap starts mean some work shouldn't land — raise alternative directions early in the thread rather than as a blocking comment on a finished PR; closing a fast-written PR isn't a loss.

**Adoption checklist:** pre-PR runnable checks in a short CLAUDE.md, formatter/linter hooks, local `/code-review` + `/security-review` or fresh-context subagent review, REVIEW.md absorbing repeated comments; on PR: required CI, template with Testing / Risk / How to revert, AI reviewer on one repo tuned for weeks then widened, automated security review, all threads resolved before merge, review depth matched to risk, round cap with diff-only re-review; approval: written risk tiers set by the change (start strict, loosen with evidence), trusted-author lighter paths, CODEOWNERS + branch protection for auth/billing/CI/release/installers, bot approval never replaces required human, dismiss approvals on new commits; after merge: merge queue, flags, internal-first, staged releases, one-step rollback, incidents/reverts → eval set rescored on any reviewer prompt/tool/model change, measure human time with revert/incident guardrails. When review misses something, ask what the model didn't have in front of it and fix that in CLAUDE.md, a skill or a check.

## Harness Relevance (Hypothesis — Unverified Locally)
- **Convergence rules map 1:1 onto our Sol review loop** (cap rounds, delta packs, no repeats). New, testable details: (a) git-blame later-round findings to see if they target pre-existing code; (b) "after three rounds, step back and reconsider the approach" instead of more patching; (c) flag bug *classes*. Our memory caps at 5 rounds — evidence suggests 3 then reconsider.
- **Findings verified by an independent group before reaching humans** = our "verify findings" step; their A/B-tested drop of style-only findings supports filtering governance/style findings before the owner sees them.
- **"Show the output, don't say it's done"** — make delegate reports carry raw check output (matches the "send back reports without check output" rule in the Rethinking article).
- **Change sets the tier, not the author; prompter counts as reviewer; approval bound to a commit** — useful framing for COS accepting delegate work (acceptance tied to a specific SHA; re-verify after any later push).
- **Raise direction changes early, not as blocking comments on finished work** — for COS: challenge approach at brief/plan time.
- **Explainers on demand instead of reading diffs** ≈ our `how` skill.
- Overlap: none in GUIDE.md / `sources/anthropic/`. Companion to 2026-12-08 "Our PRs doubled every 45 days" and 2026-11-16 "verification".

## Source
- Canonical URL: https://claude.dev/blog/solving-code-review-at-anthropic/
