<!-- Citation excerpt, not a verbatim capture. Source: https://claude.dev/blog/our-prs-doubled-every-45-days/ (site markdown: https://claude.dev/blog/our-prs-doubled-every-45-days.md) — retrieved 2026-12-18. Independent restatement; source wording only inside quotation marks. -->

---
title: "Our PRs doubled every 45 days. Here's how code review kept up."
url: "https://claude.dev/blog/our-prs-doubled-every-45-days/"
published: "2026-12-08"
retrieved: "2026-12-18"
section: "best-practices"
tags: [code-review, approval-policy, risk-classifiers, outcome-evals, outer-loop, pr-steward, review-rounds]
harness_surfaces: [cos, eval, hooks, worker]
status: "captured"
---

# Our PRs doubled every 45 days. Here's how code review kept up.

## What This Article Is About
Mohamed Hegazy (Claude Code team) describes how Anthropic decided which changes need a human reviewer as PR volume for the Claude Code CLI and Claude apps doubled roughly every 45 days. Headline: June→October, revert rate fell about two thirds while merged changes grew more than sevenfold. The method: a tunable deterministic approval policy, classifiers tuned on outcome data (not review comments), a reviewer optimised to make "green" meaningful, and a daily outer loop that checks quality baselines.

## Detailed Summary & Key Patterns

**The problem.** Weekly merged changes went from ~3,100 (early June) to ~38,900 (week of Nov 9). Teams either rubber-stamped each other in Slack "stamp channels" or held the line and built weeks of backlog. A Harvard study of 655 firms found coding agents raised PR counts while submission-to-approval time rose — and 79% already had AI code review. Author's view: an AI reviewer alone isn't enough if a person still approves everything.

**1. Make approval tunable.** A pile of separate GitHub bots/workflows made it hard to know what was happening. They built what became **Claude Approvals** (beta): a deterministic system running checks per change and deciding who/what must approve (human, code review, other signals). Fine-grained: not "this file is sensitive" but which *kinds* of change to a file are allowed, via classifiers plus policy. It detects whether a PR's intent or shape changed enough to need re-approval rather than re-requesting after every push — so a reviewer can approve with comments and trust it lands if follow-ups stay within those comments and add no risk or scope.

**2. Define "safe" by outcomes, not comments.** Review comments were subjective, inconsistent and non-exhaustive — poor eval material. Instead, 12 months of: user-impacting incidents traced to causing changes; trending/multi-reaction public GitHub issues; all reverts; fix-forwards; failed canary promotions (CLI). This became the eval set for the pipeline.

**3. Make green mean something.** Code Review was optimised against that set (plus public datasets/benchmarks) and caught close to 80% of the real incidents in the eval by end of September. Review rounds were also attacked from both sides: coding standards clarified so Claude gets it right first time; the reviewer tuned for fewer, more useful comments — skips drafts by default, comments on the *pattern* rather than every instance, focuses on important issues not nits or pre-existing issues, later rounds focus on new changes without reopening closed findings. p95 review rounds per merged PR peaked at 16 (late August) and fell to 6–8 (ending at 7); median time-to-land fell from ~9–14h to ~5–7h (5.7h).

**4. Decide what needs a human.** Additional security scan plus classifiers for risk and scope. First attempt — a multi-vector decision tree (risky files, general risk, change content, size) — had fine recall but poor precision (too strict). What worked: a simpler approach — describe the system (what product it is, where risks are, where fixes are costly) and have a model-based classifier decide whether a change needs more human input. Tuned and tested on historical PRs **with a held-out set**, and replayed over the past year before production. Split: lower risk → green signals + one human (usually whoever instructed Claude); higher risk → two humans.
- **From one to zero:** inherent-risk areas (billing, user data, security, login, credentials) and compliance paths always need a person; most changes touch none of these. Low-risk zero-human approvals were allowed *with a monitor that fires when target metrics go off the rails*. When a change couldn't be judged low-risk, that prompted design review — e.g., the CLI startup path: a crash before auto-update is far costlier, and loading most components at startup made most code risky; shrinking startup to the minimal set isolated risk. Trust was the other half: even with zero-approval allowed, people kept requesting reviews until the outer loop earned trust. By early November 96% of changes landed with one human or fewer, about a third with none (where policy allows).

**5. Outer loop.** Inner loop per change: change → signals and policy (review, security scan, risk classifiers) → land with 2/1/0 humans. Outer loop daily: look at outcomes (incidents, bugs, reverts, reliability, blocked canaries) → check eval baselines (a miss means investigate) → update classifiers. Reverts per 1,000 merged: June 4.9 (13,362 merged), July 3.6, Aug 2.5, Sept 1.6, Oct 1.6 (100,788 merged). Over three months chat API availability rose 99.76%→99.988%, Claude Code API 99.82%→99.985% — more landing didn't hinder reliability work.

**6. Let teams write their own policies.** One cross-cutting classification was too strict or too loose across CLI/desktop/API/backend. Now: a default org policy with per-folder/per-product overrides, nested policy files, and policy/classifier changes going through the same process everywhere. Custom classifiers seen: **risk** (how bad if wrong), **architecture** (invariants this part must keep), **decisions** (does this PR make a decision needing a human), **break glass** (incident response relaxes rules). Security uses a variant to land large batches of vulnerability fixes quickly.

**7. Approval to merge: PR Steward** (beta) resolves merge conflicts and failing tests without approving/merging; coordinates around a broken main (waits for the fix, then updates branches rather than every branch fixing main).

**DX results (claude.ai web, ~3 months ago → early Nov):** waiting for approval 5h→2h; landing to production 11h→4h; first push to production 21h→8h. Humans now spend review on whether it's the right problem, approach, constraints and trade-offs.

**Principle.** Treat DX empirically; trust no single component; build confidence via evals tuned on history; guard every part so the whole system's direction is observable.

## Harness Relevance (Hypothesis — Unverified Locally)
- **Outcome-based eval set** (reverts, fix-forwards, incidents) rather than review comments: our reviewer evals could be built from beads closed as bugs + reverting commits in git history. Test: mine `git log --grep=revert` and bug beads to seed a reviewer eval.
- **Reviewer behaviour rules** (comment on patterns not instances; skip pre-existing; later rounds only on the delta; don't reopen closed findings) directly match our "review loop" memory (delta packs, verify only new blocking claims, cap rounds). Worth stating explicitly in the `review` skill's re-review mode if absent.
- **Simple described-system classifier beat a multi-feature decision tree** — argues for a short prose "where the risk lives" section (like REVIEW.md) over elaborate risk scoring in COS review routing.
- **Re-approval only when intent/shape changes** maps to when the COS must re-run Sol review after implementer fixes vs accept.
- **Outer loop with baselines and monitors** = a periodic COS check on revert/bug-reopen rates after relaxing review depth.
- **Decision classifier** ("does this change make a decision needing a human?") is a good analogue for the AGENTS.md authority boundary — candidate lever for flagging delegate outputs that embed owner-level decisions.
- Overlap: none in GUIDE.md / `sources/anthropic/`. Companion to the 2026-10-15 "How the Claude Code team does code review" capture.

## Source
- Canonical URL: https://claude.dev/blog/our-prs-doubled-every-45-days/
