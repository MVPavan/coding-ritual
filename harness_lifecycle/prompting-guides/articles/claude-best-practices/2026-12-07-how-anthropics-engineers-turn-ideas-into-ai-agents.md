<!-- Citation excerpt, not a verbatim capture. Source: https://claude.com/resources/articles/how-anthropics-engineers-turn-ideas-into-ai-agents — retrieved 2026-12-18. Independent restatement; source wording only inside quotation marks. -->

---
title: "How Anthropic's engineers turn ideas into AI agents"
url: "https://claude.com/resources/articles/how-anthropics-engineers-turn-ideas-into-ai-agents"
published: "2026-12-07"
retrieved: "2026-12-18"
section: "best-practices"
tags: [enterprise-agents, methodology, use-case-prioritization, acceptance-criteria, golden-dataset, hillclimbing, shadow-mode, sustain]
harness_surfaces: [eval, cos, worker]
status: "captured"
---

# How Anthropic's engineers turn ideas into AI agents

## What This Article Is About
The Anthropic forward deployed engineering (FDE) team's playbook (author Abby Sticha) for taking one enterprise agent from idea to production: five phases, 13 steps. Premise: a prototype takes days, but production takes far longer because of access, expert time and sign-offs; a repeatable process surfaces those dependencies early.

## Detailed Summary & Key Patterns

**Phases:** (1) Prioritize; (2) Discover and design; (3) Build, evaluate, prove in production; (4) Go live; (5) Sustain. Upstream: leadership sets ambition and pace (piecemeal, parallel, or an AI-native "mirror" organisation).

**Phase 1 — 01 Prioritize the use case.** Two checkpoints sort a use case into four buckets.
- *Agent-shaped?* First rule out alternatives: an existing Claude product; ML for prediction; OR solver for optimisation; plain code for fully deterministic flows; a single API call for one-pass classification/summarisation. Judge each process step; write code where rules suffice — a common failure is an agent for work that is deterministic once rules are written down. Technical checklist: orchestration across steps/systems with reasoning; judgement on context/ambiguity/policy; steerability (an SOP exists or can be written in days); verifiable structured output; definability (trigger, inputs, done — one sentence each). Commercial checklist: measurable business value; volume/frequency clearing ROI incl. per-case cost; error tolerance; layered compensating controls; durability (still worth it in a year, not obsoleted by next models).
- *Ready to build?* Each item in place or firmly dated: systems/APIs/credentials/network paths plus a production-mirroring test environment; process knowledge (SOPs, decision logic, instinctive edge cases); read access to live production data, ideally snapshottable; people (business DRI who settles disputes, SMEs with weekly time, connector engineer, exec sponsor, adoption-ready teams); security/compliance path started in parallel. Most schedule risk lives here — start access requests, provisioning and reviews on day one. Agent-shaped but not ready → "Delay" with a change list.

**Phase 2 — Discover and design.**
- *02 Discover:* knowledge is unwritten or stale and lives with busy people. Deep-dive sessions observing the workflow end to end; record baseline metrics (volume, cycle time, error rate, quality). Output: an **Agent Requirement Document (ARD)** — problem/impact, current workflow, proposed scope, guardrails and human review, eval/success criteria, security/governance, roles/risks/timeline. Start the ARD on day one: its gaps set each session's agenda; the draft shows whether scope is too narrow or too wide.
- *03 Architecture:* reimagine the process first (steps removed/added/reordered), define which steps are agent vs human, where humans review, what happens to cases the agent can't handle; write the target state at the same detail as the current state so SMEs can confirm nothing was dropped. Then triggers, tools, decision points, escalation, sub-agent/tool split.
- *04 Platform:* MCP servers (list reads/writes per step, group per source system, design tools around tasks not API endpoints), sandboxed runtime (isolation, credentials, network), container lifecycle, session state, observability. One platform per enterprise or business unit works; one per use case doesn't. Hosting choice is driven by data residency, existing ops and post-handover ownership.
- *05 Acceptance criteria:* accuracy targets with sampling and regression approach; a short **critical-errors list** agreed with risk/compliance (never made / always caught), with accuracy targets per risk tier; human checkpoints on high-risk/irreversible actions; entitlements (read, write, human-only); interaction (trigger, where output appears, escalation/override); business metrics with baselines. Agree in writing before build; adjust targets after real experiments, then **lock before production testing** — a moving bar is a common go-live delay. The bar is a gate, not a ceiling.

**Phase 3 — Build, evaluate, prove.**
- *06 Prototype* from SOP + ARD: system prompt, skills, tools, knowledge. SMEs react faster to a demo than a spec.
- *07 Evals:* a **golden dataset** of real cases. Best source: snapshots of every production system the agent reads, for all cases in a period, served via **mock MCP servers** shaped like production — avoids a second rework when meeting live data and front-loads prod setup. SMEs review output rather than author cases, via a simple review UI; a one-command harness runs, grades and scores each round. An agent turns SME feedback into proposed prompt/skill changes for engineer review; each correction becomes an eval case. Historical cases are a fallback (skew to common paths, rarely include reasoning); synthetic data only for first prototypes; prefer masked real data. Rules: freeze inputs as seen (no pre-cleaning/cherry-picking); match production proportions; keep the rationale, not just the label; version and lock the set (add to the next version; account for corrected cases before comparing runs); keep a **held-out set** checked before each release; settle sensitive-data handling first. Graders: code checks where answers match, model scoring against SME rubrics for judgement (SMEs sample-review); weight graders by error cost — in regulated work a miss usually costs more than a false alarm.
- *08 Hillclimb:* run full set with several trials; SMEs read outputs and full transcripts; use Claude Code to **cluster failures** across trajectories and feedback (e.g., stops before verifying, wrong tool) and fix the most common mode first, not the latest case — clustering before patching keeps tuning aimed at the workflow, not individual cases; patch prompt/tools/skills and rerun everything to confirm no regressions. Fix ground truth too (a label can be outdated after a policy change). Ship versioned releases. Set a budget and stop rule; use a small subset for quick checks, full runs for confirmations.
- *09 Prod setup:* deploy MCP servers/containers/runtime, repoint tools to systems of record, integrate upstream/downstream systems, trigger workflow, UI, agent identity and entitlements; run a production smoke test.
- *10 Production shadow mode:* run on live cases without acting; SMEs grade agent and current process on the same rubric; errors go into the golden set; measures cost/latency and surfaces integration issues. Reach shadow mode as early as possible — hillclimbing can continue there.

**Phase 4 — 11 Go-live sign-off** should be near-mechanical given pre-agreed criteria and gathered evidence. Common failures: no single decision owner; operations unready (no owner, rollback trigger, trained team; governance docs not updated).

**Phase 5 — Sustain (never ends until retirement).** *12 Rollout:* all-at-once, by case type (start where shadow results were best), or time-boxed pilot; reduce human review on agreed evidence; plan cutover incl. in-flight cases; a rollback trigger specific enough for on-call to act without a meeting; train users on what it does/doesn't do, escalation and override — overriding is expected, not failure; change management per user group (what gets easier, what changes, what stays). *13 Maintain:* named owner (tech lead + SME lead) keeps runbooks, evals, prompts, rollback current; agent changes go through the normal release process (reviewed, eval-tested, staged); sampled live QA, regression evals on every change incl. model upgrades (making upgrades routine), alerts on drift and cost per case; misses go into the golden set; keep agent instructions and SOP in lockstep both ways.

**Other outputs** of the process: prioritisation checkpoints, MCP servers, runtime, eval suite, acceptance framework, runbooks, and a team that has done the loop. The long pole is environment, access, experts, scope and sign-off — not the build.

## Harness Relevance (Hypothesis — Unverified Locally)
- **Rule out non-agent solutions per step** echoes our "deterministic inner loop, LLM at the seams" memory and the `build-a-lever` skill; the per-step agent-vs-code test could be a checklist line in `plan`/`to-spec`.
- **Lock the acceptance bar before testing; bar is a gate not a ceiling** — maps to bead `--acceptance` discipline; a delegate should not move acceptance mid-run.
- **Eval rules** (freeze inputs, production proportions, keep rationale, versioned set, held-out set, error-cost-weighted graders) are a ready rubric for our `evals/` and reproducer schema; check the reproducer schema stores rationale and a set version.
- **Cluster failures before patching; fix the most common mode, not the latest case** — directly applicable to skill hillclimbs and to how COS reacts to a single bad delegate run (avoid patching AGENTS.md for one incident).
- **Fix ground truth too** — eval fixtures can be wrong; our eval runner should support marking a case corrected with a note.
- **Keep instructions and SOP in lockstep** ≈ keeping skills and `.repo-context` docs in sync.
- Overlap: none in GUIDE.md / `sources/anthropic/`. Complements the 2026-12-14 infrastructure article (same FDE series).

## Source
- Canonical URL: https://claude.com/resources/articles/how-anthropics-engineers-turn-ideas-into-ai-agents
