<!-- Index of citation excerpts. Each linked file is an independent restatement, not a verbatim capture; source wording appears only inside quotation marks. Retrieved 2026-12-18. -->

# Claude Best Practices articles: 2026-09-18 to 2026-12-18

Source listing: https://claude.com/resources/articles#best-practices (paginated as `https://claude.com/resources/best-practices?types=article&page=N`). Retrieved 2026-12-18.

**How the set was built.** The Best Practices listing reported 158 article entries. Pages 1–4 were read, newest first, until entries fell before 2026-09-18. That gave **38 unique articles inside the window**, and all 38 are captured below. Every fetch returned HTTP 200. Nothing was blocked: no CAPTCHA, Cloudflare challenge or anti-bot gate was met. claude.dev posts were read from their site markdown (`<url>.md`). claude.com and anthropic.com posts were read from rendered HTML.

**Dates.** `published` is the date on the article page where it shows one, otherwise the listing date. There are three discrepancies, each noted in its file's frontmatter:
- `2026-10-15-solving-code-review-at-anthropic.md`: the page says 2026-10-15; the listing says 2026-10-16.
- `2026-10-19-redesigning-source-control.md`: the listing says 2026-10-19; the page carries an "Updated October 15" note.
- `2026-09-28-automating-eval-design-and-hillclimbing.md`: the listing shows this URL twice, at 2026-09-28 and 2026-10-07.

**Convention.** These are citation excerpts that match `../../sources/anthropic/unhobbling-agent-harnesses.md`. Each "Harness Relevance" section is a hypothesis that has not been tested locally. Official vendor captures in `../../sources/` and GUIDE.md's precedence rules still govern.

## 1. Captured articles (38)

| Date | Title | File | Source URL | Tags (first 5) | Target harness surfaces | Overlap with GUIDE.md / sources |
|---|---|---|---|---|---|---|
| 2026-12-17 | The path to an AI-native SDLC: where and how to start | [2026-12-17-the-path-to-an-ai-native-sdlc-where-and-how-to-start.md](2026-12-17-the-path-to-an-ai-native-sdlc-where-and-how-to-start.md) | https://claude.com/resources/articles/the-path-to-an-ai-native-sdlc-where-and-how-to-start | sdlc, rollout, bottlenecks, risk-tiers, evals | cos, worker, eval, tooling, hooks | None — (this is process, not prompting). |
| 2026-12-17 | How to evaluate new models: four best practices from six teams | [2026-12-17-how-teams-evaluate-new-models.md](2026-12-17-how-teams-evaluate-new-models.md) | https://claude.com/resources/articles/how-teams-evaluate-new-models | evals, effort-levels, model-migration, cost, consistency | eval, worker, prompting-guide | GUIDE.md §3 Opus 5.5 notes on effort; `sources/anthropic/claude-opus-5-5.md` covers effort guidance but not these customer data. |
| 2026-12-16 | Rethinking Claude Code best practices | [2026-12-16-rethinking-claude-code-best-practices.md](2026-12-16-rethinking-claude-code-best-practices.md) | https://claude.dev/blog/rethinking-claude-code-best-practices/ | claude-code, claude-md, auto-mode, deny-rules, sandbox | cos, worker, hooks, tooling, prompting-guide, eval | GUIDE.md §3 "Harness structure" and `sources/anthropic/unhobbling-agent-harnesses.md` (verification rituals, fixed process guidance); `claude-opus-5-5.md` on removing emphasis. This article adds the permission/sandbox/CI/orchestration layer they lack. |
| 2026-12-16 | How the Claude Code team uses Artifacts | [2026-12-16-how-the-claude-code-team-uses-artifacts.md](2026-12-16-how-the-claude-code-team-uses-artifacts.md) | https://claude.com/resources/articles/how-the-claude-code-team-uses-artifacts | artifacts, living-documents, scheduled-tasks, review-briefs, midputs | cos, tooling, memory | None |
| 2026-12-14 | Don't let infrastructure slow down your agent build | [2026-12-14-dont-let-infrastructure-slow-down-your-agent-build.md](2026-12-14-dont-let-infrastructure-slow-down-your-agent-build.md) | https://claude.com/resources/articles/dont-let-infrastructure-slow-down-your-agent-build | enterprise-agents, infrastructure, evals, observability, mcp-gateway | eval, tooling, memory | None |
| 2026-12-11 | Giving defenders the advantage in the AI transition | [2026-12-11-giving-defenders-the-advantage-in-the-ai-transition.md](2026-12-11-giving-defenders-the-advantage-in-the-ai-transition.md) | https://claude.com/resources/articles/giving-defenders-the-advantage-in-the-ai-transition | security, cyber-defense, patching, authentication, standing-access | tooling, memory | None — the `security` skill is the nearest local unit. |
| 2026-12-08 | Unhobbling agent harnesses | [2026-12-08-unhobbling-agent-harnesses.md](2026-12-08-unhobbling-agent-harnesses.md) | https://claude.dev/blog/unhobbling-agent-harnesses/ | harness-design, anti-patterns, verification-rituals, sub-agents, resource-signals | cos, worker, prompting-guide, eval | **Full capture already in** `sources/anthropic/unhobbling-agent-harnesses.md`; folded into GUIDE.md §3 (C-12, C-13). This file is a pointer. |
| 2026-12-08 | Our PRs doubled every 45 days. Here's how code review kept up. | [2026-12-08-our-prs-doubled-every-45-days.md](2026-12-08-our-prs-doubled-every-45-days.md) | https://claude.dev/blog/our-prs-doubled-every-45-days/ | code-review, approval-policy, risk-classifiers, outcome-evals, outer-loop | cos, eval, hooks, worker | None — Companion to the 2026-10-15 "How the Claude Code team does code review" capture. |
| 2026-12-07 | How Anthropic's engineers turn ideas into AI agents | [2026-12-07-how-anthropics-engineers-turn-ideas-into-ai-agents.md](2026-12-07-how-anthropics-engineers-turn-ideas-into-ai-agents.md) | https://claude.com/resources/articles/how-anthropics-engineers-turn-ideas-into-ai-agents | enterprise-agents, methodology, use-case-prioritization, acceptance-criteria, golden-dataset | eval, cos, worker | None — Complements the 2026-12-14 infrastructure article (same FDE series). |
| 2026-11-25 | Migrating our Messages API to Rust | [2026-11-25-migrating-api-to-rust.md](2026-11-25-migrating-api-to-rust.md) | https://www.anthropic.com/research/migrating-api-to-rust | verification, migration, shadowing, fingerprints, inner-outer-memory-loops | cos, worker, eval, memory | None |
| 2026-11-23 | The enterprise guide to securing coding agents | [2026-11-23-enterprise-guide-to-securing-coding-agents.md](2026-11-23-enterprise-guide-to-securing-coding-agents.md) | https://claude.com/resources/articles/enterprise-guide-to-securing-coding-agents | security, prompt-injection, permissions, hooks, sandbox | hooks, tooling, cos | None — the `security` skill is the local owner. |
| 2026-11-17 | Using a "chaos loop" to harden the Claude Docs launch: 60 server errors across billions of requests | [2026-11-17-chaos-loop-claude-docs-launch.md](2026-11-17-chaos-loop-claude-docs-launch.md) | https://claude.dev/blog/chaos-loop-claude-docs-launch/ | long-running-loops, load-testing, telemetry, legibility, invariants | cos, worker, tooling | None |
| 2026-11-16 | How the Claude Code team thinks about verification | [2026-11-16-how-the-claude-code-team-thinks-about-verification.md](2026-11-16-how-the-claude-code-team-thinks-about-verification.md) | https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/ | verification, e2e-tests, property-tests, differential-tests, verify-skill | worker, eval, hooks, cos, prompting-guide | GUIDE.md §3 "Harness structure" covers verification-ritual removal (from unhobbling); this article adds the positive verification design. `tdd` skill overlaps on test types. |
| 2026-11-13 | The Claude Tag guide for startups | [2026-11-13-claude-tag-guide-for-startups.md](2026-11-13-claude-tag-guide-for-startups.md) | https://claude.com/resources/articles/claude-tag-guide-for-startups | claude-tag, slack, on-call, thread-to-pr, company-brain | cos, memory, prompting-guide | None |
| 2026-11-13 | Building always-on agents | [2026-11-13-building-always-on-agents.md](2026-11-13-building-always-on-agents.md) | https://claude.com/resources/articles/building-always-on-agents | always-on-agents, event-inbox, timers, memory, permissions | cos, memory, tooling | None |
| 2026-11-12 | Using Claude Opus 5.5 as your daily driver for knowledge work | [2026-11-12-using-claude-opus-5-5-as-your-daily-driver-for-knowledge-work.md](2026-11-12-using-claude-opus-5-5-as-your-daily-driver-for-knowledge-work.md) | https://claude.com/resources/articles/using-claude-opus-5-5-as-your-daily-driver-for-knowledge-work | opus-5-5, model-selection, effort, prompting-habits, knowledge-work | prompting-guide, worker | GUIDE.md §3 Opus 5.5; `sources/anthropic/claude-opus-5-5.md`. |
| 2026-11-10 | How Curative is building a national provider network with agents on Claude | [2026-11-10-how-curative-is-building-a-national-provider-network-with-agents-on-claude.md](2026-11-10-how-curative-is-building-a-national-provider-network-with-agents-on-claude.md) | https://claude.com/resources/articles/how-curative-is-building-a-national-provider-network-with-agents-on-claude | customer-story, agent-hierarchy, reviewer-agent, judge-agent, run-isolation | cos, worker, memory, eval | None |
| 2026-11-09 | Which Claude model should you build with? | [2026-11-09-which-claude-model-should-you-build-with.md](2026-11-09-which-claude-model-should-you-build-with.md) | https://claude.dev/blog/which-claude-model-should-you-build-with/ | model-selection, effort, cost-per-task, subagent-models, advisor-tool | cos, worker, prompting-guide, eval | GUIDE.md §3 Opus 5.5 (effort defaults); `sources/anthropic/claude-opus-5-5.md`, `claude-fable-5-1.md`. New: cost-per-task data, advisor-tool caution, compat notes. |
| 2026-11-09 | Safely scaling multi-agent teams with Claude Fable 5.2 | [2026-11-09-safely-scaling-multi-agent-teams-with-fable-5-2.md](2026-11-09-safely-scaling-multi-agent-teams-with-fable-5-2.md) | https://claude.dev/blog/safely-scaling-multi-agent-teams-with-fable-5-2/ | multi-agent, coordination, shared-database, lead-helper, task-tree | cos, worker, tooling | `sources/anthropic/unhobbling-agent-harnesses.md` (FLT figures, narrow-tool argument) and GUIDE.md §3 "Harness structure". This is the primary source for that FLT example. |
| 2026-10-27 | Manage costs and demonstrate ROI for Claude Code on Google Cloud | [2026-10-27-how-to-manage-costs-and-demonstrate-roi-for-claude-code-on-google-cloud.md](2026-10-27-how-to-manage-costs-and-demonstrate-roi-for-claude-code-on-google-cloud.md) | https://claude.com/resources/articles/how-to-manage-costs-and-demonstrate-roi-for-claude-code-on-google-cloud | cost-governance, telemetry, opentelemetry, roi-metrics, spend-caps | tooling, eval | None |
| 2026-10-22 | Building agents: When to fold subagents into your main agent loop | [2026-10-22-building-agents-when-to-fold-subagents-into-your-main-agent-loop.md](2026-10-22-building-agents-when-to-fold-subagents-into-your-main-agent-loop.md) | https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop | subagents, single-agent-loop, progressive-disclosure, skills, tool-search | cos, worker, prompting-guide, eval | `sources/anthropic/unhobbling-agent-harnesses.md` ("Mis-calibrated sub-agents"; +55% cost when forcing a specialist) and GUIDE.md §3 "Harness structure". This is the fuller primary article on that point. |
| 2026-10-19 | Redesigning source control at Anthropic | [2026-10-19-redesigning-source-control.md](2026-10-19-redesigning-source-control.md) | https://www.anthropic.com/engineering/redesigning-source-control | source-control, monorepo, agent-scale-infrastructure, scion, adversarial-review | tooling, cos | None |
| 2026-10-16 | How an Anthropic BDR in Japan runs his day with Claude Managed Agents | [2026-10-16-how-an-anthropic-japan-business-development-representative-runs-his-day.md](2026-10-16-how-an-anthropic-japan-business-development-representative-runs-his-day.md) | https://claude.com/resources/articles/how-an-anthropic-japan-business-development-representative-runs-his-day | managed-agents, agent-fleet, single-responsibility, shared-memory, coordinator-agent | cos, memory, worker | None |
| 2026-10-15 | How the Claude Code team does code review | [2026-10-15-solving-code-review-at-anthropic.md](2026-10-15-solving-code-review-at-anthropic.md) | https://claude.dev/blog/solving-code-review-at-anthropic/ | code-review, layered-review, finding-verification, review-convergence, risk-tiers | cos, worker, eval, hooks, prompting-guide | None — Companion to 2026-12-08 "Our PRs doubled every 45 days" and 2026-11-16 "verification". |
| 2026-10-08 | Building effective agent automations | [2026-10-08-building-effective-agent-automations.md](2026-10-08-building-effective-agent-automations.md) | https://claude.dev/blog/building-effective-agent-automations/ | scheduled-agents, managed-agents, bookmarks, idempotency, ledger | cos, memory, tooling, hooks | None |
| 2026-10-06 | Claude Code in the cloud: a field guide to cloud sessions | [2026-10-06-claude-code-in-the-cloud.md](2026-10-06-claude-code-in-the-cloud.md) | https://claude.dev/blog/claude-code-in-the-cloud/ | cloud-sessions, parallelism, isolation, teleport, routines | delegation, verification, hooks, settings, cos | None — Cross-reference: the enterprise securing-agents guide (2026-11-23) covers network levels. |
| 2026-10-05 | How Cresta turned CX expertise into an agent builder on the Claude Agent SDK | [2026-10-05-how-cresta-turned-cx-expertise-into-an-agent-builder-on-the-claude-agent-sdk.md](2026-10-05-how-cresta-turned-cx-expertise-into-an-agent-builder-on-the-claude-agent-sdk.md) | https://claude.com/resources/articles/how-cresta-turned-cx-expertise-into-an-agent-builder-on-the-claude-agent-sdk | customer-story, meta-agent, agent-sdk, deterministic-vs-flexible, eval-on-model-upgrade | eval, skills, memory | None |
| 2026-10-01 | Getting started with Claude Code mods | [2026-10-01-getting-started-with-claude-code-mods.md](2026-10-01-getting-started-with-claude-code-mods.md) | https://claude.dev/blog/getting-started-with-claude-code-mods/ | mods, plugins, hooks, middleware-chain, ui-render | hooks, plugin, tooling, settings | None — Related: the built-in `plugin-authoring` skill. |
| 2026-09-30 | How Anthropic's sales team rebuilt inbound with Claude Managed Agents | [2026-09-30-how-anthropics-sales-team-rebuilt-inbound-with-claude-managed-agents.md](2026-09-30-how-anthropics-sales-team-rebuilt-inbound-with-claude-managed-agents.md) | https://claude.com/resources/articles/how-anthropics-sales-team-rebuilt-inbound-with-claude-managed-agents | managed-agents, goal-not-rules, less-is-more, prompt-versioning, staging-agent | prompting, eval, cos | GUIDE.md §1 (goal plus rationale over rule lists). Nothing in `sources/anthropic/`. |
| 2026-09-29 | Agents you can coach: how Asana builds human-agent teams with Claude | [2026-09-29-agents-you-can-coach-how-asana-builds-human-agent-teams-with-claude.md](2026-09-29-agents-you-can-coach-how-asana-builds-human-agent-teams-with-claude.md) | https://claude.com/resources/articles/agents-you-can-coach-how-asana-builds-human-agent-teams-with-claude | customer-story, human-agent-teams, shared-memory, memory-write-authority, role-scoped-access | cos, memory, tracker, permissions | None |
| 2026-09-28 | Building with Claude Sonnet 5.5 | [2026-09-28-building-with-claude-sonnet-5-5.md](2026-09-28-building-with-claude-sonnet-5-5.md) | https://claude.dev/blog/building-with-claude-sonnet-5-5/ | sonnet-5-5, model-selection, effort, between-tools, migration | model-routing, settings, verification, prompting | GUIDE.md §3 covers Opus 5.5 and Fable but has no Sonnet 5.5 section. Candidate gap. Nothing in `sources/anthropic/`. |
| 2026-09-28 | Automating eval design and hillclimbing with Claude | [2026-09-28-automating-eval-design-and-hillclimbing.md](2026-09-28-automating-eval-design-and-hillclimbing.md) | https://claude.dev/blog/automating-eval-design-and-hillclimbing/ | evals, hillclimbing, grader-validation, overfitting, held-out-set | eval, worker, prompting-guide | GUIDE.md §3 "Harness structure" and `sources/anthropic/unhobbling-agent-harnesses.md` (audit results); the `hillclimb` playbook / `decision-trail` locally. |
| 2026-09-25 | What a task costs on Opus 5.5 | [2026-09-25-what-a-task-costs-on-opus-5-5.md](2026-09-25-what-a-task-costs-on-opus-5-5.md) | https://claude.dev/blog/what-a-task-costs-on-opus-5-5/ | cost, opus-5-5, fable-5-1, turns, prompt-caching | model-routing, delegation, settings, instruction-files, cost | GUIDE.md §3 (Opus 5.5 effort defaults; Fable for hard work) and `sources/anthropic/claude-opus-5-5.md`. The pricing and caching mechanics are new. |
| 2026-09-25 | Using Claude Code: Spending your effort | [2026-09-25-spending-your-effort.md](2026-09-25-spending-your-effort.md) | https://claude.dev/blog/spending-your-effort/ | effort, opus-5-5, fable-5-1, terminal-bench-3, edge-cases | model-routing, delegation, verification, settings | GUIDE.md §3 (Opus 5.5 effort guidance) and `sources/anthropic/claude-opus-5-5.md` cover effort levels. This article adds empirical, per-domain evidence. |
| 2026-09-24 | Claude Opus 5.5: built for coding sessions that use more context | [2026-09-24-claude-opus-5-5-built-for-coding-sessions-that-use-more-context.md](2026-09-24-claude-opus-5-5-built-for-coding-sessions-that-use-more-context.md) | https://claude.com/resources/articles/claude-opus-5-5-built-for-coding-sessions-that-use-more-context | opus-5-5, cost, prompt-caching, usage-trends, long-sessions | cost, settings, delegation | largely the same ground as `2026-09-25-what-a-task-costs-on-opus-5-5.md`. GUIDE.md §3 Opus 5.5 and `sources/anthropic/claude-opus-5-5.md` cover the model, not these cost mechanics. |
| 2026-09-23 | How we made claude.ai 3x faster in two weeks | [2026-09-23-how-we-made-claude-ai-faster.md](2026-09-23-how-we-made-claude-ai-faster.md) | https://claude.dev/blog/how-we-made-claude-ai-faster/ | hillclimbing, measurement, deterministic-benchmarks, ratchets, ci-guardrails | eval, verification, cos, hooks | None — Related: `2026-09-28-automating-eval-design-and-hillclimbing.md` and the hillclimb playbook. |
| 2026-09-23 | How to prepare for AI-driven code modernization projects | [2026-09-23-how-to-prepare-for-ai-driven-code-modernization-projects.md](2026-09-23-how-to-prepare-for-ai-driven-code-modernization-projects.md) | https://claude.com/resources/articles/how-to-prepare-for-ai-driven-code-modernization-projects | code-modernization, certificate, promotion-policy, tiered-review, adversarial-review | verification, review, delegation, workflow, cost | None — Related: `2026-11-25-migrating-api-to-rust.md` and `2026-12-17-the-path-to-an-ai-native-sdlc-where-and-how-to-start.md`. |
| 2026-09-22 | Getting the most out of Opus 5.5 in Claude and Claude Code | [2026-09-22-getting-the-most-out-of-opus-5-5.md](2026-09-22-getting-the-most-out-of-opus-5-5.md) | https://claude.dev/blog/getting-the-most-out-of-opus-5-5/ | opus-5-5, finish-line, stop-rules, no-think-hard, subagent-fanout | instruction-files, delegation, review, prompting | **high** with GUIDE.md §3 Opus 5.5 (C-01 completion and stop conditions; C-15 checklist) and `sources/anthropic/claude-opus-5-5.md` (official prompting guide: unattended runs, effort, thinking instructions, safeguard refusals, frontend design defaults). This article is the consumer-facing companion. GUIDE.md's precedence rule says the official capture wins. New points here: the CLAUDE.md stop rule wording, the evidence-check on fan-out, and "mark unconfirmed". |

**Overlap summary.**
- One article is already captured in full: *Unhobbling agent harnesses* is in `sources/anthropic/` and is folded into GUIDE.md §3. Its file here is a pointer.
- Five overlap substantially with GUIDE.md §3 and the official Opus 5.5 / Fable captures, and add evidence or consumer-facing detail rather than new rules: *Getting the most out of Opus 5.5*, *Spending your effort*, *What a task costs on Opus 5.5*, *Which Claude model should you build with?* and *Using Opus 5.5 as your daily driver*.
- *Building with Claude Sonnet 5.5* has no counterpart: GUIDE.md has no Sonnet 5.5 section and `sources/` has no Sonnet capture.
- The rest are process, operations and customer-story material that GUIDE.md doesn't cover.

## 2. Not captured

### Older than the window (before 2026-09-18)
These are the Best Practices articles seen on listing page 4 just past the cutoff. The remaining listing entries beyond page 4 are all older and were not enumerated one by one.

| Listing date | Title |
|---|---|
| 2026-09-17 | Working at the frontier: Balyasny evaluates and governs Fable 5 |
| 2026-09-15 | Building an AI-native revenue organization |
| 2026-09-14 | How healthcare organizations use Claude Tag |
| 2026-09-14 | Agentic coding is straining CI: test impact analysis at Anthropic |
| 2026-09-08 | Reducing cost and improving performance with Claude Platform |
| 2026-09-02 | Building commerce agents with Claude |
| 2026-09-02 | A guide to the anatomy of effective commerce agents |
| 2026-08-28 | How Anthropic employees use Claude Tag |
| 2026-08-26 | How Warp builds self-improving agents on Claude |
| 2026-07-21 | How Anthropic secures its AI-native SDLC |
| 2026-07-16 | Working with Claude Fable 5 in Claude Cowork |

### In the window but not articles (excluded by type)
- Video, 2026-12-10: "Claude Code Review, explained"
- Video, 2026-12-15: "Hill climbing with Claude Code"
- Webinars: the 2026-12-14 Tenex cyber workshop, the 2026-12-18 Connectors session, and upcoming sessions dated 2026-12-22, 2027-01-20 and 2027-01-27.

### Undated or unreachable
None. Every in-window article had a date and returned HTTP 200.

## 3. Harness utilization and synthesis

These are hypotheses. Each is a candidate to test against this repository, not a change already adopted. Read the per-article "Harness Relevance" sections for detail.

### Cross-article themes

1. **Verification is the bottleneck, and the proof has to be real.**
   - The model must run a check that exercises the change. "A check that failed to start doesn't count", and if no check could run, the model says so.
   - Briefs name the command that proves the work is done.
   - Tests must fail on the original bug and on half-finished fixes.
   - Higher effort mostly buys more edge-case verification. It doesn't fix a wrong approach.
   - Sources: *Sonnet 5.5*, *Spending your effort*, *Cloud sessions*, *Verification*, *Code modernization*, *Rust migration*.
2. **Review has to converge.**
   - Layered review, with findings verified before they reach a person.
   - Blockers only, each with file:line, why it's wrong, and how to show it fails.
   - Re-review only the diff, never repeat a finding, and cap rounds.
   - Recurring findings get fixed at their source (workflow, brief or check) rather than reviewed one by one.
   - Risk tiers decide how much human review a change gets.
   - Sources: *Code review* (×2), *Code modernization*, *Getting the most out of Opus 5.5*, *AI-native SDLC*.
3. **Fewer, better-scoped agents.**
   - A single main loop with skills, delegating to keep context clean rather than to split roles.
   - Parallel workers are split along file boundaries. A worker that finds something out of scope reports it and doesn't fix it.
   - Check each subagent's evidence before accepting it.
   - Fresh-context adversarial review stays independent. Forked subagents reuse the parent's cache but carry its anchoring.
   - Sources: *Fold subagents*, *Fable 5.2 teams*, *Cloud sessions*, *Opus 5.5 built for context*.
4. **Remove instructions written for older models, and enforce hard rules mechanically.**
   - Goals over rule lists. No "think hard" lines and no ritual steps (mandatory procedures, verify-twice rules, contradictory rules).
   - Every always-loaded line is resent on every turn and costs money.
   - Hard rules become deny rules, hooks, mods or CI. Text-matching guards are safety nets, not permission systems.
   - Sources: *Rethinking best practices*, *Unhobbling*, *What a task costs*, *Sales inbound*, *Mods*, *Securing coding agents*.
5. **Measure first, then climb.**
   - Deterministic proxies that have been shown to track the real outcome.
   - CI ratchets that can only tighten.
   - Fixed task suites rerun on every model or harness change, scoring execution path as well as outcome.
   - Held-out sets and noise checks.
   - Sources: *claude.ai 3x faster*, *Eval design and hillclimbing*, *Cresta*, *Evaluating new models*, *Engineers turn ideas into agents*.
6. **Correctness for unattended and scheduled agents.**
   - Bookmarks instead of time windows. A failed read isn't a quiet day.
   - Assert a status or drop the item.
   - Make posting idempotent.
   - Owner preferences live in a store the agent can only read. Only owners commit to permanent memory.
   - Escalations state their reason, and those reasons become improvement signals.
   - Sources: *Agent automations*, *Always-on agents*, *Asana*, *Sales inbound*, *Japan BDR*.
7. **Cost comes from turns, caching and model choice.**
   - Raise effort, or add a check, before switching to a bigger model.
   - Small models handle lookups, not code-writing.
   - Escalate to a stronger model after the same failure happens twice.
   - Keep the session stable so the cache stays warm. Compact before breaks and say what to keep.
   - Sources: *What a task costs*, *Opus 5.5 built for context*, *Spending your effort*, *Which model*.

### Highest-leverage improvements to test (ranked)

1. **Add a proof-command field and a "real check" clause to worker briefs** (the `delegation` skill, bead acceptance). Require the named command that proves the work is done. A check that failed to start doesn't count. If no check could run, the worker says which one and why. *Test:* rerun a few recent implementer tasks with and without the clause and count reports of "done" with no check output.
2. **Make review findings converge.** Ask for blocking findings only, each with file:line, why, and how to show it fails. Cluster findings that recur across rounds or beads and fix the brief, playbook or check that produced them. *Test:* on the next few Sol review loops, track the number of rounds and the share of findings repeated from earlier rounds.
3. **Audit always-loaded weight and ritual instructions.** Run `/claude-api prompt-audit` against AGENTS.md, `.claude/` skills and auto-memory, then judge each finding. Consider a CI ratchet on the line or token count of always-loaded files. *Test:* compare `/usage` (cache-read and output tokens) on a fixed task before and after the audit.
4. **Run an effort sweep by phase.** Implementers at low or medium when the spec is complete and high when it is thin. Verification and review at high. Explorers on a smaller model. Escalate to a stronger model after the same failure twice. *Test:* a fixed suite of about five beads scored on outcome, execution path and tokens. This applies the Cresta and eval-design pattern to our own roster.
5. **Harden scheduled jobs and the COS against silent failure.** The bead-mirror digest and future COS routines should keep bookmarks, report a failed read as a failure, and assert-or-drop status lines. They should publish only once confirmed and keep the owner's rules in a store the agent can read but not write. *Test:* break `bd` or `gh` on purpose before a digest run and confirm the digest reports the failure and doesn't say "no changes".

### Gaps worth recording upstream
- GUIDE.md has no Sonnet 5.5 section. Capture the official Sonnet 5.5 prompting guide into `sources/anthropic/` before adding rules.
- Mods (Claude Code ≥ 2.1.287) are a new enforcement and UI surface. They are Claude-only, so the dual-manifest plugin would need a fallback before shipping one.
