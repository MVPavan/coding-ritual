<!-- Citation excerpt, not a verbatim capture. Source: https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/ (site markdown: https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification.md) — retrieved 2026-12-18. Independent restatement; source wording only inside quotation marks. -->

---
title: "How the Claude Code team thinks about verification"
url: "https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/"
published: "2026-11-16"
retrieved: "2026-12-18"
section: "best-practices"
tags: [verification, e2e-tests, property-tests, differential-tests, verify-skill, review-evals, commit-gates, observe-mode, rule-mining]
harness_surfaces: [worker, eval, hooks, cos, prompting-guide]
status: "captured"
---

# How the Claude Code team thinks about verification

## What This Article Is About
Addy Osmani (per the "Rethinking" article's reference) explains how the Claude Code team — where ~90% of code is written and reviewed by Claude — verifies agent work with evidence. Claim: verification loops are what let you run dozens of agents instead of one or two; the verification layer should be treated as a system: kept out of reach of the changes it judges, graded against bugs that mattered, fed by misses, and pruned.

## Detailed Summary & Key Patterns

**Why.** Without verification you must check everything yourself; with it you can parallelise. A separate rubric grader improved structured-file-generation task success by up to 10 points over a plain prompting loop (largest on hardest problems). Tests/benchmarks/specs are now cheap to generate and cheap to rerun. Close the loop: repeated failures (e.g., a test catching user data in logs) become a hook or explicit CLAUDE.md rule.

**Test failure modes to avoid.** Flaky tests teach agents to rerun instead of fix; slow tests get run less, making failures hard to localise; heavy tests belong before commit.

**Three test types worth investing in:**
- **End-to-end** — hardest to fool (the feature works or not), clear done criteria, and actionable failures (step trace, screenshot, which step failed) vs a unit test's bare timeout. Unit tests can pass with the feature broken because neither agent nor test understands the full task. Give the agent "hands and eyes" via a skill that boots, drives and inspects the app (CDP, simulators, API harnesses). A user-facing feature map (paths, shortcuts, selectors, expected results) doubles as guide and grading rubric.
- **Property tests** — state something that can't fail and let a library (fast-check, Hypothesis, proptest) generate thousands of counterexample attempts: round-trip encoding, invariants (balance never negative), idempotency, equivalence (optimised = naive). Their inputs aren't biased like the agent that wrote the code; useful in rewrites where specs have drifted.
- **Differential tests** — old system as oracle for migrations; random inputs or sampled production traffic; normalise irrelevant differences (whitespace); keep an approved-changes list.

**How the team verifies:**
- **Verification = running the change.** End-to-end runs matter more than tests (Chrome extension for web, iOS/Android MCP, computer use for desktop, local service for backend). Codify in a **`verify` skill** placed in `.claude/skills/` as close to the relevant code as possible (several allowed); Claude uses it before committing. Make it fast and reliable — it is the smoke-test harness.
- **Failures route humans.** Claude runs checks and fixes failures; **still failing after three rounds → stop and bring in a human**.
- **Code owners write their own checks**, tuned until they flag what the owner would; a check that pulls in a reviewer must say why.
- **Diff-triggered reliability checklist:** 39 items, each with a diff-readable trigger, a check, and the incidents/PRs behind it (e.g., "--resume loads old transcripts": when session storage/message types change, ask whether a new field loads safely from old transcripts). Claude evaluates only matching items — typically 3–10 — so nobody memorises past outages.
- **One reviewer, multiple rounds** — stacking a second, pricier reviewer is often worse than tuning the primary via `REVIEW.md`. Rounds build on earlier rounds and past failures rather than re-checking from scratch — cheaper and finds more.
- **Changes can't modify their own checks** — REVIEW.md is read from the base/default branch, never the PR; gating rules live where the change can't edit them. Reviews are tied to a commit; a pass on a stale commit "means nothing". Cheap checks first: tests/build/lint locally before opening a PR (enforce via Stop hook or `/goal`).
- **New gates start in observe mode.** Each commit is stamped with how it was verified (including "none", so unverified commits are queryable). A commit gate blocks commits from sessions without `/code-review` or `/verify`, with off/observe/enforce modes; observe logs would-be blocks to review false positives; enforce allows an explanation in the commit message; after two blocks in a session the next commit passes so Claude can't get stuck.
- **Review the reviewers on what matters:** track reverts, maintainer rejections before merge, and a size-matched set of changes that stayed clean. Formal eval: recreate repo state at review time for past incidents/reverts with a one-sentence answer key — only findings describing that bug score; merged-and-stable changes as a control against over-flagging; tuning set separate from fixed test set; measure recall separately at raw findings, post-verification, and final review to see where found bugs get lost. Severity matters as well as validity: tags Important / Nit / Pre-existing (author not blamed for pre-existing). Tune recall only until further gains would be overfitting.
- **Turn misses into rules:** (1) mine human review comments and reverts for patterns appearing in at least two PRs and detectable from a diff; **three agents try to disprove each candidate rule**; a human approves it in a PR. (2) Replay three bug finders on PRs tied to known incidents — if ≥2 find it, it's detectable; a miss on a small diff is a gap worth a REVIEW.md rule. Flaky tests: Claude may not skip, add sleeps or retry-until-pass; if no root cause, delete the test and record why. **Prune rules on a routine** — suites, verification steps and .md files otherwise only grow.

**Upshot:** your job shifts from reading every diff to defining "done" and reviewing evidence.

## Harness Relevance (Hypothesis — Unverified Locally)
- **Three-round fix cap → escalate to human** matches our review-loop cap; consider making it an explicit rule for implementer delegates on failing checks.
- **Diff-triggered checklist** (trigger readable from the diff + check + provenance) is an excellent shape for `.repo-context/invariants.md` and `learnings.md`: each entry gets a trigger so agents load only matching items. Test: convert 5 learnings to trigger form and measure how many apply to a sample of recent diffs.
- **Changes can't modify their own checks** — protect verification scripts, eval fixtures and hook files from delegate edits (deny rules or reviewer check).
- **Commit stamp of verification method incl. "none"** — cheap and queryable; could be a commit-trailer convention in `land`.
- **Observe → enforce for new gates** — adopt for any new hook we ship in the plugin.
- **Recall measured per stage (raw / post-verify / final)** — applicable to our review → verify-findings flow to see whether verification discards true bugs.
- **Rule mining with "≥2 PRs, diff-detectable, three agents try to disprove, human approves"** is a crisp admission bar for new AGENTS.md/skill rules; plus scheduled pruning.
- **One tuned reviewer beats stacked reviewers** supports our memory "no nested critics".
- Overlap: GUIDE.md §3 "Harness structure" covers verification-ritual removal (from unhobbling); this article adds the positive verification design. `tdd` skill overlaps on test types.

## Source
- Canonical URL: https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/
