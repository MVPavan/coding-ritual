<!-- Citation excerpt, not a verbatim capture. Source: https://claude.com/resources/articles/the-path-to-an-ai-native-sdlc-where-and-how-to-start — retrieved 2026-12-18. Independent restatement; source wording only inside quotation marks. -->

---
title: "The path to an AI-native SDLC: where and how to start"
url: "https://claude.com/resources/articles/the-path-to-an-ai-native-sdlc-where-and-how-to-start"
published: "2026-12-17"
retrieved: "2026-12-18"
section: "best-practices"
tags: [sdlc, rollout, bottlenecks, risk-tiers, evals, shadow-mode, review-policy, monorepo]
harness_surfaces: [cos, worker, eval, tooling, hooks]
status: "captured"
---

# The path to an AI-native SDLC: where and how to start

## What This Article Is About
A follow-up to Anthropic's "AI-native SDLC playbook" aimed at engineering and business leaders asking "how do we get started?". It gives prerequisites, then three steps — agree on targets, find the single longest-wait bottleneck, fix it with one team — and a crawl/walk/run progression per SDLC stage. Core claim: speeding up one stage just moves the queue (typically to review and release evidence), so fix one bottleneck at a time with measured speed and quality targets.

## Detailed Summary & Key Patterns

**Prerequisites (true for at least one team):**
1. Team uses Claude Code on real work weekly (build phase first); make setup zero-config (Stripe example: 1,370 engineers).
2. Agents can read and check the codebase and ticket systems — start with a repo that has a corrected, merged repo map and a short shared CLAUDE.md; track sessions so you can build evals later. Check feature/provider constraints (e.g., Code Review via Claude Ship needs GitHub + Team/Enterprise, and is unavailable under ZDR/HIPAA/CMEK).
3. Session telemetry exported to an existing monitoring system (usage, cost, tool failures per team).
4. Limit agent reach before granting autonomy: the sandbox restricts shell writes and network; internally it cut permission prompts by 84%; Anthropic engineers code on remote VMs with allow-listed destinations.
5. Tests and build run with **one command** so Claude can check itself; repeated manual checks become a verification skill; at least one internal system reachable via a team-designed tool (e.g., MCP).
6. A DRI/team owns the rollout plus a senior champion.

**Step 1 — Agree overall targets.**
- One speed metric + one quality metric, e.g., "median ticket→deploy from 20 to 15 days in 30 days with no increase in regression rate (reverted ÷ merged PRs)". Claude Code team target: most PRs merge with at most one person involved (author included) without more reverts/incidents; June–Sept merged PRs more than doubled while revert share fell >40%. Intercom used PRs merged per R&D head and downtime from breaking changes. PR counts are directional only; "effective output" metrics (Salesforce/Stanford) weigh quality, complexity, effort.
- **Risk tiers:** a senior engineer + control owner sort recent changes into exploration / routine / critical with rationale (regulation, blast radius, incident/revert history). Uniform review keeps the bottleneck; the aim is focusing reviewers on risky changes and lightening review on low-risk ones as data supports — not taking more risk. Strengthen safeguards first (monitoring, AI code review) before reducing approvals. A risk classifier (Claude Approvals, beta) and architectural isolation (shrinking the CLI startup path) helped. A human can still approve every change; tiers tell them how closely to look. Block: "We always leave merges to main and deploys to production up to people."
- **Small eval set** from incidents, reverts and fix-forwards, bugs review missed, review comments that found real problems (`/eval-builder` beta). Mine saved transcripts for tasks, corrections, models/settings/costs — corrections make good test cases. Keep it short.
- **Owners:** exec sponsor; product owner for specs/intent; tech lead who writes review policy; security lead from the start (`/security-review`, open-source security-review GitHub Action); platform engineer + release/change manager for approval gates.

**Step 2 — Find the bottleneck.** Measure 1–3 months of waits per stage (plan, design, build/test, CI incl. queue+reruns, review, release, maintain) from tracker/PR/CI/deploy data; pick the longest wait with a willing owner. Maturity ladder: Crawl = people prompt; Walk = people approve; Run = people set limits/policies. Per-stage progressions:
- *Plan:* PRD drafted with Claude → governed skill drafts `intent.md` accepted by product owner → org-defined intent format shipped as a plugin, merged into the feature branch as source of truth.
- *Design:* design doc with separate assessments → Claude writes one `spec.md` from the accepted intent applying security/compliance/privacy policies → plan more in PRs and prototypes than docs; low-risk launches self-approve security review.
- *Build:* agree approach (files, tests) before code, review each edit → build from spec in auto mode with shared skills/hooks/CLAUDE.md → several parallel sessions each in its own environment, with a clear definition of done.
- *Test:* inconsistent pre-PR checks → CLAUDE.md requires build/tests/lint before claiming done, Claude fixes and shows results → verification loops (`/code-review`, `/verify` in the app) before PR; evals on real tasks show whether setup changes help or hurt.
- *Deploy:* uniform CI, manual peer review → Claude diagnoses CI, reviews every PR against a `REVIEW.md`, `/ship` slash command, code owner approves, hook blocks Bash deploys until release manager approves → test impact analysis, PR Steward (beta) handles feedback/failed checks, Claude Approvals routes approvals by risk.
- *Maintain:* reactive → anomaly triggers read-only Claude investigation that writes an intent.md for the owner to triage; Claude Security scans → Claude opens PRs or runs pre-approved runbooks; Claude Tag first responder in Slack; add an eval per incident fixed.

**Step 3 — Fix it with one real change.** Workshop prep: one core feature on an existing repo with product owner present (8-feature PRD too big; one-person change too small for a 4–6 person pod); masked real inputs and ≥10 acceptance cases; policies in-repo with named owners; access, SSO and connector approvals; everyone co-located. Check two days ahead; swap the use case if artefacts are missing. Run: prompt steps by hand, then automate the reliable ones; "Write a policy as a skill before you enforce it"; one hook per rule with no exceptions. **Shadow mode** for new agents: grade on eval set, assess live changes without acting, compare with team decisions; rerun the eval on any rule/skill/model change. Compare to baseline; expand only if the speed target holds with flat reverts. Standardise intent format, review policy and approval gates across teams; move private laptop setups into shared skills, plugins and managed settings; shared plugins get 2–3 cross-team owners.

**Expect a new bottleneck** — commonly test/CI next.

**FAQ highlights:** keep existing trackers, pick one source of truth per artefact and link it to commits; some code may stop being read by humans; agents need context (repo map: areas, build/test per area, conventions, newcomer pitfalls) plus deterministic checks; if tests take more than ~2 minutes, find a faster subset; legacy: start with small tasks (coverage, triage, one migration); monorepo: launch from a package dir (local + root CLAUDE.md), per-area test/lint commands, block reads of generated/vendored code, code-intelligence plugin, plan cross-package changes in one session, one owner for shared setup; multi-repo: list where a change's information lives, let Claude query each under current access rules, test with questions senior engineers can answer; cross-team changes: one spec owner, sub-specs per team checked for gaps/overlap.

## Harness Relevance (Hypothesis — Unverified Locally)
- **Policy as skill before hook; hook for no-exception rules** matches our AGENTS.md "lesson → check" rule; useful as explicit guidance in the COS curation playbook.
- **Shadow mode for new reviewers/skills**: run a new or changed review skill in observe-only against past PRs before trusting it — maps onto `evals` + reviewer roster; verify by replaying N past diffs with known reverts.
- **Risk tiers (exploration/routine/critical)** could drive COS review depth (skip Sol review on exploration, require it on critical). Test: tag a sample of past beads by tier and compare review-finding yield.
- **One-command check** — `.repo-context/verification.md` already plays this role; confirm it is a single command per area and runs under ~2 minutes.
- **Eval set from reverts/corrections in transcripts** fits the reproducer runner (`harness_lifecycle` adopter reproducers).
- Overlap: none in GUIDE.md or `sources/anthropic/` (this is process, not prompting).

## Source
- Canonical URL: https://claude.com/resources/articles/the-path-to-an-ai-native-sdlc-where-and-how-to-start
