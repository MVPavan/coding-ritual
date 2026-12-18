# COS Surface Split & Unit Classification Proposal (2026-12-18, Rev 3)

> **Branch:** `cos` (base `c11eb5af`) · **Status:** Revised v3 addressing Round 1 (`C1–C4`, `M1–M11`, `N1–N5`) and Round 2 (`MAJOR 1–6`, `MINOR 1–2`) findings from cross-family `gpt-6.3-astra` high reviews. No implementation authorized until owner rules and Phase 1 runtime verification passes.
> **Companion research:** [2026-12-17-cos-reference-patterns.md](./2026-12-17-cos-reference-patterns.md)

---

## 1. Executive Summary

Today on `cos@c11eb5af`, the workshop holds **66 skills** (**38** model-invocable = `12,755` description chars; **28** `disable-model-invocation: true` = `6,439` chars), **21 playbooks**, and **17 principles** under `.agents/skills/` (the shipped `mvp-plugin` payload holds **62** skills: **35** MI = `11,733` description chars, **27** DMI, plus **3** plugin-owned DMI installer commands `adopt`/`update`/`doctor`).

Both our reference research and the Round 1–2 `gpt-6.3-astra` high reviews converge on:
1. **Recommended direction, pending owner decision (Option 1 for authoring, separate operational directories at runtime):** Author canonical sources in **one repository (`coding-ritual`)** and distribute **four distinct profiles** (`mvp-plugin` full standalone, `mvp-minimal` slim standalone under `cr-0r3j`, `mvp-worker` managed execution, and `mvp-cos` dedicated operational home `~/cos/`) rather than splitting into two Git repos prematurely or breaking standalone users.
2. **Startup contracts, shared policy, and recorded owner rulings must be settled before moving `mvp-mode`:** `AGENTS.md:109-114` and `template/AGENTS.md:101` unconditionally invoke `mvp-mode`, which currently owns the independent review gate (including its two owner-approved handoffs and bookkeeping exemption at `mvp-mode/SKILL.md:80-88`) and attended/away authority rules (`mvp-mode/SKILL.md:95-126`). Moving `mvp-mode` or principles also touches recorded owner rulings in `.repo-context/unit-kinds.md` (`R1, R3, R5, P1, P5, P7, B1`), which require explicit owner supersession/qualification by profile (§6).
3. **Compact COS indexing — do NOT rely on `user-invocable: false`:** Claude Code documents `user-invocable: false`, whereas Codex documentation, Antigravity documentation, and the Agent Skills specification do not establish equivalent portable semantics; in-memory reproduction against `.claude/scripts/skill-catalog.py:283-291,551-555` confirmed our local generator produces `allow_implicit_invocation: true` for all 66 skills when DMI is replaced by `user-invocable: false`. Instead, target compact natural-language COS routing by placing long COS procedures **outside auto-discovered `.agents/skills/`** (e.g., `cos/procedures/*.md`) behind an explicit 1-line `when` index — verifying actual provider runtime behavior in Phase 1 and keeping existing manual controls until per-unit routing & authority tests pass.
4. **Resolve cross-surface callers, task-purpose vs permission-scope, & specialist bundles before moving files:** Keep all **17 principles** as shared lazily-read references (relocating them only after owner ruling and profile-aware tooling support), separate task purpose from permission scope (`unslop` on read-only answers; `prototype` with scratch-artifact execution), deliver specialist verification/architecture procedures as complete task-scoped bundles, keep `skill-curation` as a workshop-only extension (20 distributable playbooks in `mvp-cos`), and require zero unresolved slash or semantic references per profile.

---

## 2. Exhaustive Classification of All 66 Skills (With Cross-Surface Dependencies)

> All 66 skills under `.agents/skills/*/SKILL.md` (`cos@c11eb5af`) occur exactly once (`38 MI / 28 DMI`, `19,194` total description chars; `12,755` MI in workshop, `11,733` MI in the 62-skill shipped payload).

### 2.1 Bucket A — Worker Core Execution (`18` skills · `6,463` all desc chars / `6,064` current MI chars)

**Separate task purpose from permission scope:** Task purpose (`research/investigate`, `experiment`, `implement`, `review`, `verify`) is orthogonal to permission scope (`read-only`, `scratch-exec`, `prod-edit`, `commit`, `tracker-write`). For example, `unslop` operates on answer prose during a `read-only` investigation without conferring production-edit authority (`investigation.md:14-29`), and `prototype` receives explicitly scoped `scratch-exec` permissions to build and run throwaway experiments (`prototype/SKILL.md:8-15,29-39`, `settle-open-questions:38-40`) without conferring production-edit authority.

| Skill | Current | Purpose · Permission Scope | Cross-Surface Dependency & Required Contract Fix |
|---|---|---|---|
| `tdd` | MI | `implement` · `prod-edit` | References `sequence-verifiable-units` (`tdd:43`) → resolved by keeping all 17 principles shared. |
| `systematic-debugging` | MI | `investigate`/`implement` · `read-only` or `scratch-exec` (plus explicitly scoped temporary instrumentation, distinct from corrective `prod-edit`) | Exhausted hypotheses escalate to critic (`systematic-debugging:53-56`); embeds principle path (`:24`) → make critic escalation an explicit worker return state; update principle path after tooling supports extraction; include a regression case proving scratch-only diagnosis succeeds without `prod-edit` authority. |
| `review` | MI | `review` · `read-only` | Critic eligibility/dispatch belongs to `delegation` (`review:10-17`) → keep review technique on Worker; COS owns reviewer-family independence & dispatch. |
| `interrogate` | MI | `review`/`verify` · `scratch-exec` (isolated copy) | Currently dispatches adversaries via `delegation` (`interrogate:17-35`) → **split**: COS owns adversary fan-out/orchestration; Worker holds the single-adversary break-it procedure (or returns work owed to parent). |
| `security` | MI | `implement`/`review` · `read-only` or `prod-edit` | Self-contained boundary controls & threat review. |
| `performance-optimization` | MI | `investigate`/`implement` · `read-only`/`scratch-exec`/`prod-edit` | Self-contained measurement & profiling methodology. |
| `codebase-design` | MI | `implement` · `read-only` or `prod-edit` | Shared with specialist `improve-codebase-architecture` bundle. |
| `build-a-lever` | MI | `implement` · `prod-edit` or `scratch-exec` | Self-contained rerunnable tool/codemod craft. |
| `prototype` | MI | `experiment` · `scratch-exec` (no `prod-edit`) | Dispatched from `settle-open-questions` (`:38-40`) with explicit scratch-artifact & execution permission (never conflated with read-only or production-edit). |
| `how` | MI | `investigate` · `read-only` | Wide investigations may delegate (`how:31-36`, sequential fallback exists); remove `/codebase-research` slash ref → preserve sequential fallback & route further delegation / durable codebase research as explicit COS handoff. |
| `why` | MI | `investigate` · `read-only` | Remove `/recall` / cross-surface slash suggestions (`why:21-24`) → replace with explicit COS handoff when chat history is needed. |
| `research` | MI | `investigate` · `read-only` | Conditional delegation & `/codebase-research` suggestion (`research:11,26`) → preserve single-worker mode & explicit COS handoff. |
| `statechart` | MI | `verify` · `scratch-exec` | Shared dependency of specialist formal-verification bundles. |
| `unslop` | MI | `investigate`/`implement` · `read-only` (answer prose) or `prod-edit` (docs) | Explicitly permitted on read-only investigation answers (`investigation.md:14-29`) without granting code-edit authority. |
| `html-artifact` | MI | `implement` · `scratch-exec` or `prod-edit` | Self-contained standalone HTML deliverable craft. |
| `no-comments` | **DMI** | `implement` · `prod-edit` (**bounded dispatch only**) | Edits code, handles suppressions & untracked files (`no-comments:15-35`) — invoke only under explicit scope/write authorization in brief. |
| `check-invariants` | **DMI** | `verify` · `scratch-exec` (**bounded dispatch only**) | Executes repository commands listed in `.repo-context/invariants.md` (`check-invariants:9-19`); invoke only under authorized verification scope. |
| `authoring-for-agents` | MI | `implement` · `prod-edit` (harness/skill repos) | Instruction craft when editing `AGENTS.md`/skills; optional in non-harness worker profiles. |

### 2.2 Bucket B — Dual / Brief-Authorized Mechanics (`5` skills · `1,369` desc chars)

**Explicit authority contract (resolves M11):** Default worker roles carry **no commit authority and no Beads/tracker write authority** (reconciling `mvp-mode/SKILL.md:46-48` and `delegation/SKILL.md:18-23`). A worker executes commits or tracker mutations **only** when its versioned brief explicitly authorizes the exact target repository, actor, and scope, and the independent review gate remains mandatory before authorized landing.

| Skill | Current | Ownership & Required Contract Fix |
|---|---|---|
| `land` | MI | COS owns landing by default; worker runs `land` only on explicit commit-authorized brief after review gate (`land:17-24,39` depends on `sequence-verifiable-units` + review gate). |
| `pr` | MI | Worker may draft PR body inside worktree while preserving `pr:8-9` publication boundary (no unauthorized push/merge). |
| `beads` | MI | COS owns tracker state (`tracker`/`triage`). Note that a Beads comment/note is a durable write: workers are read-only on Beads unless the brief explicitly authorizes specific updates. |
| `domain-modeling` | MI | Dual: COS frames glossary/ADRs; worker edits glossary/ADR files when explicitly authorized in brief. |
| `decision-trail` | MI | **C2:** Requires independent critic dispatch (`decision-trail:57-67`) → COS owns authoritative trail & critic audit; workers return structured evidence rows. |

### 2.3 Bucket C — COS Orchestrator-Only (`23` skills) + Dispatched Specialist Procedures (`7` skills) = `30` skills (`9,023` desc chars)

To keep COS context compact **portably across Claude, Codex, and Antigravity (resolves C3)**, long COS procedures live **outside auto-discovered `.agents/skills/`** (e.g., `cos/procedures/<name>/`) behind a compact 1-line `when` index in `cos/AGENTS.md` (or `cos/index.md`) with explicit file paths — NOT relying on Claude-only `user-invocable: false`.

#### C.1 Pure COS Orchestrator Procedures (`23` skills)
- **Routing, Delegation & Fleet Loops (8):** `mvp-mode` *(re-scoped to COS router + 20 general playbooks; shared policy extracted out while preserving its two owner-approved handoffs and bookkeeping exemption at `mvp-mode/SKILL.md:80-88`)*, `delegation`, `wake`, `control-loop` *(consent gate before creating recurring schedules/PR loops)*, `tracker`, `triage` *(preserve bare vs item-specific invocation distinction and explicit tracker-write approval, `triage:48-63`)*, `wayfinder` *(explicit tracker-write approval, `wayfinder:45-55`)*, `recall` *(explicit scope for historical chat reads, `recall:22-34`)*.
- **Human-Interactive Discovery, Specs & Framing (9):** `settle-open-questions` *(dispatches `how`/`why`/`research` read-only and `prototype` with scoped `scratch-exec` permission)*, `grilling`, `to-spec`, `to-plan`, `to-roadmap`, `design-evolve`, `restate` *(halts normal task execution — requires explicit user intent, `restate:11`)*, `sharpen` *(halts normal task execution — requires explicit user intent, `sharpen:10`)*, `brief-me` *(changes reply formatting across subsequent turns — model as standing preference or explicit intent, `brief-me:3`)*.
- **Deliberative Councils (2):** `model-council`, `perspective-council` *(retain explicit-request-only trigger rule)*.
- **Human Learning & Visual Chat (3):** `teach` *(distinguishes walkthrough vs durable course, `teach:10-18,30-45`)*, `socratic-tutor`, `show-me` *(natural-language triggering with explicit learning-loop, durable-course, and visualization boundaries)*.
- **Session Retrospective (1):** `reflect` *(explicit historical-chat scope + independent review + approval before applying findings, `reflect:32-45`)*.

#### C.2 Explicitly Dispatched Specialist Procedures (`7` skills)
`create-verification-skill`, `maintain-verification-skill`, `create-formal-verification-skill`, `maintain-formal-verification-skill`, `migrate-claude-to-codex`, `codebase-research`, `improve-codebase-architecture`.
- **Why separated from pure COS:** These procedures require target-local execution, bundled references (`statechart`, `codebase-design`), durable repo artifacts, or tool installation consent (`create-formal-verification-skill:63-74`, `maintain-verification-skill:124-149`); `migrate-claude-to-codex:13-22` specifically separates inventory, application, and overwrite authority.
- **Contract:** COS owns initiation, scope/install/overwrite consent, and acceptance; the worker receives the **complete specialist procedure bundle and its dependencies** through a verified task-scoped resource mechanism — never a bare path pointing into private `~/cos/`.

### 2.4 Bucket D — Workshop / Repo-Owned Only (`4` skills · `1,368` desc chars)
`harness-scan` (MI), `harness-evaluate` (MI), `harness-skill-compare` (MI), `harness-publish` (**DMI**).
- Stay strictly bound by canonical unit identity as workshop-only extensions (`.repo-context/harness-settings.txt`, `AGENTS.md:103-104`).
- Retain manual initiation on `harness-publish` (`harness-publish:17-27`) until automated authorization tests cover publication, commit, tag, and push independently.

### 2.5 Bucket E — Retire / Merge / Hold Candidates (`9` skills · `971` desc chars)

| Skill | Current | Disposition & Mandatory Guard |
|---|---|---|
| `document-review`, `grill-me`, `receiving-code-review`, `verification-before-completion` (4) | DMI | **Retire after pointer migration:** update all callers/refs first; preserve document, interview, feedback, and verification contracts. |
| `cost-estimate` (1) | DMI | **Retire entrypoint** while preserving its calibrated-evidence / uncertainty guidance (`cost-estimate:13-17`). |
| `implement`, `grill-with-docs`, `teach-session` (3) | DMI | **Hold until authority table + negative regression tests pass:** `/implement all phases` grants per-phase commits (`implement:12-22`) whereas ordinary phase requests withhold commits (`workstream-mode.md:22-32`); `/grill-with-docs` grants doc/ADR write permission (`grill-with-docs:9-12`); `/teach-session` authorizes a **walkthrough only** and expressly requires a separate request before writing learning records (`teach-session:9-11`, `teach:10-18,30-45` — add a negative test proving neither `/teach-session` nor its natural-language equivalent writes learning records without separate authorization). |
| `resolving-merge-conflicts` (1) | MI | **Keep active:** Active on `cos@c11eb5af` (`skills.yaml:529-537`; removal was only drafted in stashed `dev` WIP). Retain until its 4 duties (`resolving-merge-conflicts:6-15`: conflict capture, dual-intent preservation, abort gate, whole-index check) have an explicit owner disposition. |

### 2.6 Complete Accounting of All 28 Workshop DMI Skills + 3 Installer DMI Commands (Resolves N2)
- **Workshop 28 DMI:** 5 low-risk retirements (after pointer migration) + 3 authority-bearing entrypoints held until replacement authority tests pass (`implement`, `grill-with-docs`, `teach-session`) + 2 bounded worker skills (`no-comments`, `check-invariants`) + 17 COS/specialist procedures (with per-skill risk bounds in §2.3) + 1 workshop-only `harness-publish` (kept manual until tested).
- **Installer 3 DMI commands (`mvp-harness/plugins/mvp-plugin/skills/{adopt,update,doctor}`):** Accounted for **separately** as plugin lifecycle commands — outside the COS zero-`/only` aspiration.
- **Zero-`/only` framing (M8):** Treat zero manual slash dependency as a **UX aspiration for everyday COS tasks** — natural-language selection must always remain independent of execution/write/publish authority!

---

## 3. Playbooks (`21`), Principles (`17`), and Verified Context-Budget Baselines

### 3.1 Playbooks (`20` Distributable COS + `1` Workshop-Only Extension — resolves M10)
- **20 general playbooks** belong to the distributable `mvp-cos` profile (`feature`, `bug-fix`, `refactoring`, `implement`, `figure-it-out`, `perf-issue`, `visual-parity`, `autonomous-run`, `autopilot-full`, `babysit`, `shipping`, `hillclimb`, `plan`, `investigation`, `runtime-forensics`, `trace-forensics`, `session-pickup`, `pause-safely`, `worktree-cleanup`, `eval`).
- **`skill-curation`** stays strictly a **workshop-only extension** loaded only when operating on `coding-ritual`, excluded from distribution by canonical unit identity (not fragile path prefixes).
- **Playbook call rewrites (C2):** Before splitting, rewrite playbook calls (`investigation:20-25`, `bug-fix:22-24,41-45,94`, `hillclimb:32,62,120`, etc.) so COS playbooks dispatch explicit worker briefs and specify acceptance/integration checks rather than assuming worker skills live locally in COS.

### 3.2 Principles (`17` Shared, Lazily-Read References — resolves M7)
- Extract **all 17 principles** out of `.agents/skills/mvp-mode/principles/` into a shared, lazily-read principles location (e.g., canonical shared reference dir copied into both `mvp-worker` and `mvp-cos` profiles) and update all consumer paths (`tdd:43`, `land:17-24,39`, `systematic-debugging:24`, etc.).
- Keep all 17 available initially (`sequence-verifiable-units` is directly required by worker skills; presence on disk as a lazily-read file imposes zero always-on token cost).

### 3.3 Description-Character Baselines (Estimated, `chars / 4`)

> Note: `mvp-mode/SKILL.md:37-45` already loads individual playbooks conditionally, not uniformly. Always-on savings come from removing non-worker skill descriptions and eliminating mandatory `mvp-mode` startup loading on worker sessions. Neither table includes changed descriptions, startup contracts, the principle index, or provider metadata; actual provider token counts must be measured empirically in Phase 6.

| Proposed Worker Profile | All Desc Chars (if `no-comments` & `check-invariants` exposed) | Reduction vs Workshop MI (`12,755`) / Shipped MI (`11,733`) | Current MI Chars Only (if both stay hidden) | Reduction vs Shipped MI (`11,733`) |
|---|---:|---|---:|---:|
| **18 core worker skills** | `6,463` (~1,616 tok) | **-49.3%** / **-44.9%** | `6,064` (~1,516 tok) | **-48.3%** |
| **18 core + `domain-modeling` + `decision-trail` (20)** | `7,053` (~1,763 tok) | **-44.7%** / **-39.9%** | `6,654` (~1,664 tok) | **-43.3%** |
| **All 23 (18 core + 5 dual)** | `7,832` (~1,958 tok) | **-38.6%** / **-33.2%** | `7,433` (~1,858 tok) | **-36.6%** |

---

## 4. Clean Surface Split Architecture: Option 1 (Authoring) + 4 Distribution Profiles

### 4.1 Option 1 vs Option 2 Verdict (Recommended Direction, Pending Owner Decision)
**Recommend Option 1 for authoring (`coding-ritual` single canonical source repo), separate operational directories at runtime (`~/cos/` vs target project checkouts/worktrees), and preserving standalone installation as a first-class product.**

- **Why Option 1 beats Option 2 right now:** Brief formats, worker contracts, review gates, shared principles, and curation/registry records evolve together atomically in one repo and one review. Option 2 (a second Git repo) pays cross-repo versioning/sync overhead without solving self-repo role confusion or runtime isolation (both depend on installation & launcher mechanics regardless of repo count). Revisit Option 2 only if COS later acquires an independent release lifecycle, access boundary, or custom host application.
- **Target catalog isolation (acceptance target for Phase 1, not yet proven):** Because Codex, Claude Code, and Antigravity support ancestor and nested discovery (`AGENTS.md` / skills), **authoring sources for `cos/` and `worker/` must sit outside live runtime discovery conventions** (e.g., `surfaces/` generating installable trees, never a live discoverable `.agents/skills/` mix). Treat **tested catalog isolation** (to be proved in Phase 1 across root, nested, self-repo, global-plugin, and linked-worktree cases) as distinct from filesystem/tool sandboxing, which remains a separate host control. Self-repo workers require Firstmate's explicit role-precedence header (`fm-dod-lib.sh:148-163`), and COS skills must **never** be installed in user-global `~/.{claude,codex,agents}/skills/`.

### 4.2 Four-Profile Distribution Model (Resolves M1, M2)

> `mvp-minimal` (`docs/specs/2026-12-16-mvp-minimal-plugin.md`, `cr-0r3j`) does **not** converge with `mvp-worker`: Minimal retains 13/30 COS skills (routing, planning, delegation, councils, tracking) and excludes 8/18 proposed worker-core skills. Treat them as distinct profiles sharing canonical sources!

| Profile | Intended Consumer | Contents | Startup Contract |
|---|---|---|---|
| **Full `mvp-plugin`** | Existing standalone users (preserved intact) | Local orchestration (`mvp-mode` + 20 playbooks) + execution skills + 17 principles | Local standalone router |
| **`mvp-minimal`** (`cr-0r3j`) | Team members wanting a lighter standalone daily harness | Slim local orchestration + selected daily execution skills | Slim standalone router |
| **`mvp-worker`** | COS-managed execution sessions in target repos | Worker startup contract + 18–23 execution skills + 17 shared principles + specialist-bundle loading | Lean worker entrypoint (no `mvp-mode`!) |
| **`mvp-cos`** | Dedicated COS operational home (`~/cos/`) | COS `AGENTS.md` + compact 1-line `when` index + 23 COS procedures (outside auto-discovery) + 20 general playbooks + versioned brief templates + private state outside managed template paths | COS orchestrator contract |

> **Coexistence note:** If a target project already has full `mvp-plugin` installed for human/team standalone use, a COS-dispatched worker needs a **tested launcher or staging mechanism** to receive the reduced `mvp-worker` catalog without overwriting the team's committed installation!

### 4.3 Existing Tooling Scope (Honest Cost Accounting — resolves M1)
This is a **substantial tooling migration**, not a quick manifest tweak. Profile-aware support is required across:
1. `mvp-harness/plugins/mvp-plugin/publish-manifest.txt` & `scripts/publish-plugin.sh` (multi-profile sources, counts, marketplace metadata, canonical-ID workshop exclusions)
2. `.claude/scripts/skill-catalog.py` (per-profile pointer checking without requiring `mvp-mode` in `mvp-worker`)
3. `curation/registry/config.py` (decouple fixed router/playbook/principle paths)
4. `mvp-harness/plugins/mvp-plugin/scripts/install-harness.sh`, `scripts/lib/doctor-check.py`, `scripts/doctor.sh:596-611` (currently reads `delegation/scripts/models.py`), and `scripts/lib/fork-unit.py` (currently requires installed router)
5. Migration/rollback tests covering clean adopt, customized upgrade, interrupted update, downgrade, and mixed-version coexistence.

### 4.4 Versioned Brief & Evidence Protocol
Every COS → Worker dispatch carries a versioned brief contract specifying (with negative tests for every failure scenario below):
- **Identity & revision:** `task_id`, `brief_rev`, `acked_correction_rev`, `project_id`, `target_repo`, and **separate** `base_revision`, `produced_result_id` (commit SHA or diff digest), and `integrated_result_id` (final merged/integrated tree identity).
- **Immutable input manifest:** exact hashes/paths of every required input, including any required dirty or untracked artifacts (so a changed untracked file never silently mismatches a constant Git HEAD).
- **Privacy-safe intent:** `## User intent` (redacted or passed via authorized resource references when sensitive — never putting secrets verbatim into `task`, honoring `AGENTS.md:80` and T3 dispatch rules) separated from `## COS spec`.
- **Purpose & explicit permissions:** task purpose (`investigate` | `experiment` | `implement` | `review` | `verify`) paired with independently scoped permissions naming the exact actor and target (`read-only` / `scratch-exec` / `prod-edit` / `commit: false` default / `tracker-write: false` default / `publish: false` default / specialist bundle if any).
- **Evidence & lifecycle states:** named `done_evidence` (commands, artifacts, diff checks) and explicit worker return states (`ready`, `blocked`, `needs_escalation`, `stale_input`, and **`uncertain`** — requiring live state reconciliation before any retry/replay when a durable action may have succeeded before disconnect).
- **Integration gate:** correction acknowledgment, cancellation, stale-result rejection (rejecting obsolete `brief_rev`, mutated input manifest, or superseded target base), and **renewed verification + independent cross-family review** whenever integration alters reviewed content.

---

## 5. Revised 6-Phase Execution Plan (Registry-Safe & Gate-Ordered)

1. **Phase 1 — Prove runtime behavior (bounded feasibility spike):** Exercise T3 Code cross-project `delegate_task` (`target.projectId` + `isolation: "worktree"`) and CLI discovery across Claude, Codex, and Antigravity, proving: project identity, actual checkout & base SHA, dirty/untracked input visibility, loaded policy/skills (root, nested, self-repo, global-plugin, linked-worktree), tool availability, follow-up/correction delivery, restart behavior, evidence return, result integration, and a **negative control** with deliberately conflicting role instructions. Mark any failing provider combination unsupported until fixed.
2. **Phase 2 — Define ownership, startup, authority, and owner-ruling amendments:** Settle the owner rulings in `.repo-context/unit-kinds.md` (`R1, R3, R5, P1, P5, P7, B1`) by profile; write the separate Worker, COS, and Standalone startup contracts (extracting shared policy out of `mvp-mode` while preserving the review-gate exceptions at `mvp-mode/SKILL.md:80-88`), the per-skill authority table (preserving `/implement all phases`, `/grill-with-docs`, `/teach-session` walkthrough-only, `triage` bare-vs-item, and `migrate-claude-to-codex` boundaries), and the §4.4 versioned brief protocol.
3. **Phase 3 — Dependency inventories, candidate layouts, fixtures & failing migration tests (no canonical moves yet):** Produce exact per-profile dependency inventories (accounting for the 4 worker and 15 COS slash refs found on unchanged source bodies plus semantic callers), candidate directory layouts, specialist-bundle staging specs, and failing migration/pointer/caller/authority tests — leaving live canonical paths intact until Phase 4 tooling supports them.
4. **Phase 4 — Build profile-aware distribution & registry tooling:** Update `curation/registry/{config.py,loaders.py,checks/records.py}`, `.claude/scripts/skill-catalog.py`, `publish-plugin.sh`, `install-harness.sh`, `doctor.sh`/`doctor-check.py`, and `fork-unit.py` so the new canonical/profile layout resolves cleanly BEFORE moving canonical units (or land Phase 4 + canonical moves as one atomic migration group), with clean-adopt, customized-upgrade, rollback, and mixed-version tests; keep private `~/cos/` state outside managed template paths.
5. **Phase 5 — Move units incrementally with per-unit gates:** Preserve full standalone `mvp-plugin` while validating `mvp-worker` and `mvp-cos`. Extract the 17 principles and migrate callers/units; **each migrated unit and each retirement must pass its positive/negative routing tests, authority regression tests, pointer checks, and an independent cross-family review before acceptance** (retiring `implement`/`grill-with-docs`/`teach-session` only after replacement authority regression tests pass, and keeping `resolving-merge-conflicts` active until its 4 duties have an explicit owner disposition).
6. **Phase 6 — Aggregate measurement & final validation:** Measure real provider discovery and end-to-end context consumption across Claude, Codex, and Antigravity, run aggregate cross-profile routing & integration suites, and publish final validation evidence.

---

## 6. Open Owner Decisions Before Phase 1
1. **Authorize Phase 1 runtime feasibility spike** (T3 Code cross-project `delegate_task` + Claude/Codex/Antigravity discovery & negative control) under the recommended Option 1 + 4-profile direction?
2. **Supersede/qualify recorded `.repo-context/unit-kinds.md` rulings by profile** (`R1, R3, R5` sticky router; `P1, P5, P7` principle location/mapping inside `mvp-mode/principles/`; `B1` playbook location) while preserving existing review-gate exceptions (`mvp-mode/SKILL.md:80-88`) in the extracted shared policy?
3. **Dual skills (`beads`, `land`, `pr`, `domain-modeling`, `decision-trail`):** Confirm default no-commit / no-tracker-write worker authority (explicit brief opt-in only) and whether all 5 stay installed in `mvp-worker` (`-33.2%` / `-36.6%` vs shipped MI) or only `domain-modeling` + `decision-trail` (`-39.9%` / `-43.3%` vs shipped MI).
4. **`resolving-merge-conflicts`:** Keep active on `cos`, preserve its 4 duties (`resolving-merge-conflicts:6-15`) in a short shared rule, or explicitly approve dropping them?
5. **Separate housekeeping — `.delegation/roster.toml`:** Update `[roles.reviewer]` and `[roles.critic]` from `gpt-6.2-sol` to `gpt-6.3-astra` (`reasoningEffort = "high"`) while continuing to enforce author-family independence at dispatch time?
