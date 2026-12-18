# Coding Ritual Chief-of-Staff (COS) Architecture

Status: approved
Approved by: Owner on 2026-12-18 ("All as you recommend" approving governance rulings 1–4 and `cos` branch documentation commits) following the `[model.pro]` Model Council consolidation and `gpt-6.3-astra` high critic review (`PASS+NOTES`)

## Problem Statement

Managing 7–15 independent repositories with coding agents today forces the owner to switch manually across project threads, track Beads and GitHub PR/CI state separately per repo, and carry full human-interactive orchestration skills inside every worker session. A pure two-tier setup pushes per-repo integration, tracker claims, PR recovery, and worktree complexity into one overloaded orchestrator, while a rigid three-tier setup forces even quick read-only questions behind busy project threads. The owner now has a private sibling operational repository (`<cos-home>`) for personal fleet operations, a T3 Code runtime with native cross-project threads/delegation/setup scripts, and an existing single-source harness workshop (`coding-ritual` + `mvp-harness`) — making it the right moment to freeze one coherent Chief-of-Staff architecture before building.

## Solution

One owner-facing **Chief-of-Staff (COS)** thread running in the owner's private **`<cos-home>`** operational repository (installed from a new `mvp-cos` profile authored in `coding-ritual`) becomes the owner's single conversational front door across all enrolled repositories. COS answers portfolio status and blocker questions from local, read-only materialized views (**Beads Hub** and a metadata-only **Forge Cache**), handles read-only code inquiries either by asking an idle warm **Project Lead** or — strictly on environments and providers where startup hook safety is proven — by dispatching a direct read-only `delegate_task` scout (`isolation: "shared"`, never creating worktrees from COS), and routes **every retained project change** (code edits, Beads claims/writes, integration, PR creation, and continuing CI watches) to **one dedicated, permanently pinned T3 Project Lead thread per active repository** running `mvp-plugin` in a constrained assignment mode.

Project Leads keep warm rolling context across related continuations (using `freshContext: true` only for genuinely unrelated new topics or when warm context is visibly stale/confused), delegate work to subagents in the repo's main checkout by default, and create worktrees **only** for conflicting parallel edits or independent PR isolation from a dirty main checkout — backed by a per-repo worktree asset and teardown contract that isolates immutable shared assets via verified symlinks, keeps mutable caches per worktree, and blocks teardown whenever any unmerged commit, dirty/ignored output, or altered link could be lost. Canonical authoring stays in `coding-ritual`, distribution flows through `mvp-harness` (two profiles required for COS delivery — `mvp-cos` and `mvp-plugin` — alongside the separately deferred `mvp-minimal` draft in the three-profile target architecture), and each repository's own `.beads/` store remains the sole write authority for its work.

**Primary research basis:** `docs/research/2026-12-17-cos-reference-patterns.md`, `docs/research/2026-12-18-cos-surface-split-proposal.md`, and `docs/specs/2026-11-20-beads-github-mirror.md`.

## User Stories

1. As the owner, I want one Chief-of-Staff thread in my private `<cos-home>` operational repository to be my single point of contact across all projects, so that I do not manually juggle 7–15 repositories for status, priorities, and approvals.
2. As the owner, I want COS to answer cross-project status, ready work, blockers, and PR/CI health from local read-only snapshots without spawning project agents or mutating any target Beads database, so that portfolio checks are fast and never drift from source truth.
3. As the owner, I want COS never to create or manage worktrees and to use warm Project Lead memory when helpful — or direct shared-checkout read-only scouts on startup-safe routes when a Lead is busy or across many repos — so that read-only lookups stay lightweight and non-blocking without triggering hidden hook side effects.
4. As the owner, I want every retained repository change (even a single-bug PR), local Beads write, review gate, and continuing CI watch to be owned by that project's dedicated pinned T3 Project Lead thread, so that COS never accumulates repo-specific build/integration complexity.
5. As the owner, I want my Project Lead threads to retain warm context across related follow-up turns (relying on T3 compaction and prompt caching) and reset with `freshContext: true` only for genuinely unrelated new topics or when warm context is visibly stale/confused, while re-validating current assignment grants on every turn, so that continuations stay fast and safe.
6. As the owner, I want Project Leads to work in the main checkout by default and create git worktrees only for conflicting parallel edits or independent PR isolation from a dirty main checkout — sharing immutable large gitignored datasets via verified symlinks instead of copying them and refusing teardown before any deletion if unmerged commits or preserved ignored/untracked outputs could be lost — so that repos with large untracked assets stay fast and safe.
7. As the owner, I want all harness skills, procedures, contracts, and generic hub/forge adapters authored and tested once in `coding-ritual` and distributed through `mvp-harness`, so that `<cos-home>` and target repos never drift into stale forked copies.
8. As the owner, I want external GitHub issues and PR comments treated strictly as untrusted data — excluded from ordinary COS digests (no raw titles, bodies, comments, branch names, or raw error text) and never able to grant write or merge authority — so that cross-repo visibility never opens a prompt-injection channel.
9. As the owner, I want Beads upgrades (`1.3.0` → `1.4.x`, schema `v66` → `v74`) rehearsed independently on isolated copies with canonical row parity and rollback verification before touching any live store, so that COS delivery does not depend on an irreversible database cutover.

## Implementation Decisions

### 1. System Topology (Model C — Responsibility-Based Hybrid)

```mermaid
flowchart TD
    Owner["Owner (1 rolling T3 thread)"] -->|intent, priorities, grants| COS["Private COS Home (mvp-cos)"]

    COS -->|Route 1: local read| Views["Beads Hub (hub.local) + Forge Cache (metadata-only)"]
    COS -->|Route 2: delegate_task shared (startup-safe only)| Scout["Ephemeral Read-Only Scout (no worktrees, no writes)"]
    COS -->|Route 3: thread_send warm or freshContext| Lead["Per-Repo Pinned T3 Project Lead (mvp-plugin assignment mode)"]

    Lead -->|default shared checkout| Sub["Subagents: Implementer & Fresh Cross-Family Reviewer"]
    Lead -->|conflicting parallel edits or PR isolation from dirty checkout| WT["Opt-In Worktree (immutable symlinks + safe teardown)"]
    Lead -->|local claims & PR/CI watch| Target["Target Repo (.git + authoritative .beads + authorized PRs)"]

    Sub --> Target
    WT --> Target
    Scout -.->|bound read-only inspection| Target
    Target -.->|readonly bd export & gh metadata| Views

    Workshop["coding-ritual (Canonical Authoring)"] -->|publish COS profiles| Dist["mvp-harness (mvp-cos + mvp-plugin; mvp-minimal deferred)"]
    Dist -.->|adopt| COS
    Dist -.->|adopt| Target
```

- **COS (private `<cos-home>`, `mvp-cos`):**
  - *What it does:* Owns owner intake, portfolio rollups, cross-project coordination (private COS portfolio beads only when a durable multi-repo outcome exists), explicit approval grants, attempt journaling, routing to scouts or Project Leads, and final acceptance verification against primary receipts.
  - *How it is used:* Single rolling T3 thread bound to the private `<cos-home>` operational repository.
  - *What it depends on:* Local private project enrollment registry (`EnrollmentV1`), read-only Beads Hub and Forge Cache, T3 project/thread/delegation APIs, and the canonical `BriefV1`/`ReceiptV1` contracts.
  - *Internal independence:* COS internals (index layout, local journal format) can change without breaking target repos as long as `EnrollmentV1`, `BriefV1`, and `ReceiptV1` remain version-compatible.
  - *Hard constraint:* **COS never creates worktrees, never edits target repositories, and never directly writes target-repo Beads databases.**

- **Smart Read Routing (Route 1 & Route 2):**
  - **Portfolio status/counts/blockers:** Served from the local Beads Hub and Forge Cache with zero agent spawns.
  - **Project-specific read inquiry:** COS chooses between (a) asking the repo's **Project Lead** when it is idle and warm on recent/related project context, or (b) dispatching a direct read-only **`delegate_task(target.projectId, isolation: "shared")`** scout when the Lead is busy, when sweeping multiple repos in parallel, or when an independent unanchored check is needed.
  - **Conditional shared-scout eligibility (startup safety):** Direct `isolation: "shared"` scouts are **eligible only on environments and providers where Phase 0 Probes `0A` and `0B` prove zero startup hook mutations** (covering registered Claude, Codex, and Antigravity hooks, priming, workspace preparation, resume, compaction, and detached completion on both writer-switch and non-writer clones). Any environment/provider combination lacking verified startup safety is **disabled** for direct scouts rather than run on trust.
  - **Stable evidence subject:** A scout's self-reported dirty state is **not** an acceptable substitute for an independent baseline. Every direct read is bound to repository identity, base SHA, authorized input manifest, and independent before/after Git status and dirty/untracked content digests. Because endpoint digests alone cannot detect a transient `A → B → A` mutation while another writer edits the checkout, direct `isolation: "shared"` scouts additionally require either a **coordinated read lease** (no concurrent mutable writer on that checkout), an **immutable authorized snapshot**, or **verified content hashes of the exact bytes consumed**. If inputs change mid-read, the read is rejected as `stale_input`, and active-candidate inquiries route through the Project Lead or an immutable authorized snapshot instead. Scout findings never convey edit, commit, tracker-write, or PR authority.

- **Per-Repo Pinned T3 Project Lead (Route 3):**
  - *What it does:* Owns **every retained target change** — including single-bug fixes, tracker claims/writes, worktree lifecycle (when conflicting parallel edits or independent PR isolation from a dirty main checkout require one), local test/proof execution, fresh cross-family review dispatch, authorized PR opening, and continuing CI watches.
  - *Permanent sidebar pin + mandatory binding validation:* One reusable top-level T3 thread per active repository is **permanently pinned in T3's per-project sidebar** (`t3_thread_organize(action: "pin")`) once explicitly created on owner request. A pin is a visibility cue only, never proof of validity: **before every dispatch/reuse**, COS verifies the actual thread ID, environment, project registration, checkout root, Beads store identity, compatible `mvp-plugin` profile version, current assignment state, and idle state. Any mismatched or stale binding is quarantined immediately, and creating a replacement Lead thread requires explicit authorization. Runs full `mvp-plugin` in constrained **assignment mode** (no separate `mvp-project-lead` package).
  - *Warm context default + per-turn authority validation:* **Warm context by default (`freshContext: false`)** for continuations, follow-ups, same-epic tasks, and PR iterations — leveraging T3's automatic compaction and prompt caching. COS passes **`freshContext: true` only** for genuinely unrelated new topics or when warm Lead context is visibly stale/confused. **Warm memory never confers or extends authority:** every turn — including warm continuations and post-compaction recovery — carries a fresh validated `BriefV1` revision and current grant set; on any owner correction or narrowed grant, the Lead freezes new effects immediately, increments revision, acknowledges the new brief digest (`acked_correction_rev`), cancels superseded child delegates, rejects late receipts, and rechecks active authorization immediately before every durable operation.
  - *Structured join:* COS binds each dispatch to a run ID, passes `outputSchema` on structured turns where supported without steering, and joins via `t3_thread_wait(untilDelegatedWorkSettled: true, untilOutput: true)` (honoring the 45s bounded call + `next` handoff; never busy-polling). On a lost wake or timeout, COS inspects the run explicitly, marks the attempt `uncertain` if side-effect state is ambiguous, and holds unattended mutations rather than falling back to direct COS writes.
  - *Concurrency:* One mutable workflow per repository by default until conflicting parallel edits or independent PR isolation from a dirty main checkout require opt-in worktree isolation inside the Lead.

- **Project Lead Worktree, Shared-Asset & Safe-Teardown Contract:**
  - *Default execution:* The Project Lead delegates subagents in the project's **main checkout (`isolation: "shared"`)** for sequential work, reads, and reviews.
  - *Opt-in worktrees:* Created **only** for conflicting parallel edits within one repository or independent PR isolation from a dirty main checkout.
  - *Three-class worktree asset boundary:* Enrolled repos that opt into worktrees declare a per-repo asset policy wired into T3's project setup script (`runSetupScript`), verified in Phase 0 before worktree routes are enabled, strictly separating three classes:
    1. **Immutable shared assets** (e.g., large read-only ML/evaluation corpora): symlinked from an explicit resolved-path allowlist back to the main checkout with read-only permissions/enforcement (never copied); setup refuses on path collision or allowlist violation and aborts worktree creation on setup failure.
    2. **Mutable per-worktree assets & caches** (build directories, virtualenvs, scratch caches): created isolated inside each worktree and **never** symlinked to the main checkout.
    3. **Explicitly authorized local configuration** (e.g., `.env.local` when required for tests): declared on an explicit allowlist separate from datasets and caches, granted per project policy only, never inherited silently.
  - *Safe teardown gate (aligned with `worktree-cleanup` contract):* Before any removal, teardown inventories **both ignored and untracked content** (`git status --porcelain --ignored`), staged/unstaged diffs, active session/lock users, unmerged/unpushed commits against the resolved base, and verifies every declared shared path is **still a symlink resolving to its exact canonical allowed target** (refusing immediately on replacement directories, dangling links, redirected targets, or active users). Teardown **refuses before any deletion** when any check fails, revalidates immediately before removal, unlinks verified symlinks without touching targets, and runs ordinary `git worktree remove <path>` (never unconditional `--force` without separate post-refusal owner approval).

### 2. Packaging, Authoring & Surface Split

- **Single canonical authoring workshop (`coding-ritual`):** Authors and tests all shared rules, local playbooks, COS procedures, compact index generator, `EnrollmentV1`/`BriefV1`/`ReceiptV1` validators, worker brief templates, generic Beads hub/forge read adapters, and Beads audit/upgrade guides. Keeps public workshop commits and filenames free of private repository names, private bead prefixes, or machine-local paths, enforced by both workshop-level hygiene checks (from Phase 0) and distribution scrub checks.
- **Generated distribution (`mvp-harness` — 3-profile target architecture; 2 profiles required for COS delivery):**
  1. `mvp-plugin` *(COS delivery required)* — Full standalone engineering harness + Lead assignment-mode contract for target repositories.
  2. `mvp-cos` *(COS delivery required)* — Private COS home profile: compact external 1-line `when` index (stored outside auto-discovered `.agents/skills/` directories so it stays portable across Claude, Codex, and Antigravity without relying on Claude-only `user-invocable: false`; approved by dated 2026-12-18 owner ruling qualifying `.repo-context/unit-kinds.md` `R1–R3, R5–R8, P1/P5/P7, S7, B1/B11/B12` for `mvp-cos` while leaving standalone `mvp-plugin` unchanged), COS intake/portfolio/handoff/recovery procedures, read adapters, and `BriefV1` dispatcher.
  3. `mvp-minimal` *(separately deferred draft, outside COS delivery)* — Existing slim standalone draft with its own independent roadmap; never implied as a COS v1 deliverable and never implies Lead or worker capability.
- **Worker contract in v1 (defer installable `mvp-worker` catalog):** Because T3 Code does not yet provide verified per-session skill-catalog staging inside a repo that already carries standalone `mvp-plugin`, the worker contract ships in v1 as a **versioned brief/role-precedence template** shared by COS and Project Leads. Under the v1 worker contract, workers are **explicitly prohibited from landing/committing, publishing/pushing, writing Beads/tracker records, or spawning further subagents/delegates** unless an explicit operation-specific grant authorizes a bounded exception. Revisit an installable 4th `mvp-worker` catalog only after measured context/error evidence and proven per-session staging.
- **Private operating home (`<cos-home>`):** Private operational repository on GitHub (identifying mapping kept outside public workshop commits). Retires its stale Oct 2026 `.claude/`/`.codex/` copy once Phase 3 validates `mvp-cos`, installs `mvp-cos` from `mvp-harness`, and holds owner-approved enrollment metadata, read-only owner policy, private portfolio beads, and the local dashboard — while keeping machine-local paths, live thread bindings, attempt journals, and hub/forge caches gitignored and outside Dolt replication. Retain private-name leak checks across both workshop and distribution layers as a defense-in-depth guard.

### 3. Reference-Harness Laws, Authority & Recovery Contracts

- **Versioned minimum contract shapes:** Every enrollment, dispatch, and return uses versioned schemas (rejecting incompatible versions, unknown permission fields, unverified senders, changed inputs, and missing required evidence; denying absent capabilities):

```text
EnrollmentV1 = logical_key, environment, t3_project, expected_root, repo_identity,
  forge_host/account/node, tracker/store/authoritative_clone, binary_digest,
  policy_version, allowed_routes, lead_binding?, freshness_budget

BriefV1 = request_id, task_id, parent_id?, bead_id?, revision, attempt_id,
  return_to, role, purpose, attendance, enrollment_ref, branch, base_sha,
  inputs[path/ref, kind, mode, digest], policy/profile/contract_digests,
  authorized_intent_or_ref, intent_digest, cos_spec, local_addendum,
  criteria[id, outcome, proof_id], exclusions, dependencies, stop_conditions,
  grants[source, actor, operation, target, scope, expiry], roster_ref,
  proofs[id, cwd, argv_or_inspection, expected_signal, negative_control], deadline

ReceiptV1 = task_id, revision, attempt_id, brief_digest, acked_correction_rev,
  actual_environment/project/root/base/input_digest, actor, executed_model/options,
  state, produced_result_id, integrated_result_id, tree, head?, author_families,
  checks[id, subject, exit, observed_signal, evidence_ref, digest], criteria_results,
  review_ref, effects[operation_id, target, outcome, readback], pending, next_owner
```

- **Operation-specific grants (no generic `publish`):** Grants narrow at every hop by owner scope, parent scope, workflow, project, and runtime, naming the exact operation (`branch_push`, `pr_create`, `pr_mirror_enrol`, `pr_comment`, `pr_merge`, `tracker_write`, `worktree_remove`, etc.) rather than a generic `publish` boolean — preserving caller-sensitive distinctions across `pr` (may enroll its own mirror issue when opted in), `autopilot-full` (withholds enrollment and preserves claims on owner stop), and `babysit` (check vs. drive and positive proof of an empty required set).
- **Durable-effect reconciliation & recovery:** Before executing any permitted durable operation, record an `operation_id` and recheck current grants, target identity, and expected state immediately prior to execution. On ambiguous delivery, timeout, or lost acknowledgment, mark the attempt `uncertain`, inspect the actual run, checkout, claim, and remote object, adopt confirmed success, and **retry only after proving absence and current authorization** (otherwise hold). Explicit attempt states: `ready` (candidate only until COS verifies primary evidence), `uncertain`, `blocked`, `needs_escalation`, `stale_input`, `cancelled`.
- **Self-modification & confused-authority guard:** When a task edits `coding-ritual` or `<cos-home>` itself, launch against a previously approved control version, keep grants and evidence records outside candidate write scopes, prepend an explicit worker role-precedence header demoting repo supervisor rules to project content, and activate new harness versions only after independent verification.
- **Independent review & post-review export delta:**
  - Every retained change requires a fresh cross-family `delegate_task` reviewer inspecting the exact candidate tree (`produced_result_id` vs. `integrated_result_id`) and neutral evidence (checking actual executed model family against every author, including an editing Lead, unless an explicit owner exception applies).
  - Stop for diagnosis after two unsuccessful repair cycles unless the governing workflow stops sooner; no round cap ever confers approval.
  - Because recording a review verdict, linking a mirror issue, or running a commit hook can modify `.beads/issues.jsonl` after review, bind the reviewed code tree and any generated tracker export delta separately. Under the **2026-12-18 owner ruling (narrow verified bookkeeping exemption)**, a post-review commit may proceed without a second code review **only** when a deterministic check verifies that the sole post-review diff is a generated `.beads/issues.jsonl` export update matching that exact approved review verdict or mirror link; any other change invalidates the review and requires re-review.
- **Tracked-review actor boundary:** Preserves `shipping` playbook's existing coordinator-attributed verdict posting and same-tree reuse rules. Under the **2026-12-18 owner ruling (restricted reviewer-actor recording)**, ordinary tracked review beads satisfy distinct reviewer-actor claim, comment, and close attribution through a narrow, two-step helper without granting content reviewers broad tracker write authority:
  1. **Pre-review claim (`claim`):** Authorized strictly by a validated review dispatch `BriefV1` (not by the reviewer's free-form shell), verifies the review bead is open, unclaimed, linked to the reviewed bead in `review` state, and that the designated reviewer actor is distinct from every author actor, then claims *only* that review task under `<reviewer-actor>` (`bd update <review-id> --claim --actor <reviewer-actor>`).
  2. **Post-review receipt-locked recording (`record`):** Verifies the fresh cross-family reviewer's evidence-bound `ReceiptV1` (matching brief digest, candidate tree, and claimant identity) and executes *only* the verdict comment on the reviewed bead and the review-task close under that same `<reviewer-actor>`; on a failed verdict, the Project Lead returns the reviewed bead to `in_progress`.
- **Startup hook & mirror isolation:** All three runtimes (Codex, Claude, Antigravity) wire session-start hooks that can trigger `bead-mirror` or `.beads/hooks/post-checkout` when a writer switch is present in the shared common git directory. Read-only scouts must never trigger unintended outbound mirror writes or working-tree mutations; verify from workspace preparation through detached hook completion in Phase 0 (`0B`).
- **Memory separation:** Keep owner policy read-only to agents, COS-only standing directions separate from project/worker-visible directions, and historical notes dated with source commit/revision citations. No historical note ever grants action authority.

### 4. Cross-Repo Beads Hub, Forge Cache & Beads `1.4.x` Boundary

- **Beads Hub (sole write authority stays in each target repo):**
  - Reuses the isolated nested-repo hub architecture proven in the private COS home (`hub.local/`, seeded prefix `hub`, zero git/Dolt remotes, `BD_NO_REMOTE_ADOPT=1`).
  - **Serialized refresh & pre-mutation separation checks:** Serialize hub refreshes under a single local lock and verify disjoint physical stores and zero hub git/Dolt remotes immediately before every mutation.
  - Resolves each enrolled project via `bd --readonly --directory <root> where`, deduplicating linked worktrees to one physical store while distinguishing separate clones of the same logical store, and runs parallel `bd --readonly --directory <db_parent> export` (never `bd show`, never waking source stores to tidy counts).
  - Validates schema, counts, source generation, provenance, and global ID uniqueness; suppresses all deletions and retains the last verified hub generation on any missing mount, failed export, ID collision, unexplained count drop, or inconsistent snapshot.
  - Diffs full rows against actual cache contents, imports only changed rows with `--allow-stale` (zero Dolt commits on unchanged syncs), verifies parity before atomic publication, and **publishes failed-attempt health independently of the last verified snapshot** (recording expected vs. observed coverage, per-project observation timestamps, last success, and overdue/failure flags).
  - Deterministically surfaces known `bd 1.3.0` query and lease anomalies: backlog vs. due snoozes (`deferred` with `defer_until <= now`), dependency-blocked vs. stored-only `status=blocked`, human decisions, squash pairs (without double-counting), and unknown/potentially expired 5-minute leases (without ever reclaiming from the hub). Explicitly treat raw Beads prose as **untrusted private data**.
- **Cross-project dependency records & live revalidation:**
  - Cross-project holds are stored as private producer-criterion records (`producer_project`, `criterion`, `accepted_artifact_revision`, `consumer`) — never overloading `external_ref` owned by `bead-mirror`.
  - Missing or stale producer proof **blocks consumer dispatch even when the consumer bead is locally ready**. Before dispatching any retained work, the Lead revalidates live eligibility, acceptance state, and claim ownership directly against the target repo's own `.beads/` store.
- **Read-Only Forge Cache (GitHub first; future trackers via same adapter):**
  - Separate from each repo's opt-in `bead-mirror` writer clone; never invokes mirror sessions or writes back to Beads or GitHub.
  - Projects strictly typed, validated metadata only: `provider`, `repo_node_id`, `number` (integer), `kind` (`pr` | `issue`), enum `state`, ISO-8601 `updated_at`, hex `head_sha` and `base_sha`, enum `check_state` and `review_state`, deterministic `linked_refs`, and canonical `url`.
  - **Excludes all untrusted prose** from ordinary digests: no raw titles, descriptions, comments, **branch names**, labels, check names, logs, or raw error text. Reading untrusted prose remains disabled until an OS/host-enforced confined reader boundary exists (return validated links only).
  - Cursor-tracked with a 5-minute overlap lookback on run start, full pagination, deduplication by stable ID/revision, independent head/check reconciliation (re-reading head/base after collection to invalidate mid-fetch races), and explicit reconciliation of expected repo IDs so revoked permissions are immediately quarantined from active views and flagged as access-denied rather than looking like "0 open PRs".
  - Separates ingestion checkpoints from notification delivery acknowledgments so failed alerts survive a subsequent no-change refresh and overdue jobs appear visibly on independent status checks.
- **Beads `1.3.0` → `1.4.x` Upgrade Policy:**
  - Keep COS MVP and Phases 0–2 on **`bd 1.3.0`**.
  - Reconcile `coding-ritual`'s existing Beads reference/upgrade tooling (`harness_lifecycle/beads/`) once against a sanitized delta snapshot of the private COS home's tooling improvements (fixing help-exit checking in the CLI reference generator).
  - Rehearse a pinned `bd 1.4.x` release (`v66` → `v74` mandatory one-way migration; Dolt ≥ 2.6.0 where applicable) strictly in a sanitized, isolated `HOME` on disposable copies — verifying wrong-reader refusals, full canonical row parity across migration/restore/hub import, real `review`-status bead survival, genuine `export:` → `bd ship` external-dep controls, and `bd repo` across current/stale/absent JSONL fixtures. Any live cutover is a separately authorized machine-wide event coordinated by connected remote group while pausing single-binary hub refreshes across the mixed interval.

## Success Criteria

- **Happy path — portfolio overview:** Given 2+ enrolled projects with mixed Beads states (open, ready, due snooze, stored-only blocked, dependency-blocked, squash pairs) and validated GitHub PR metadata, when COS runs a portfolio status check, then COS answers from verified local views with per-project observation timestamps, distinct anomaly buckets, zero target-repo mutations, zero untrusted prose (including zero branch names), and zero spawned project threads.
- **Happy path — startup-safe scout & warm Project Lead:** Given an active project with a permanently pinned, binding-verified Project Lead thread: (a) on a `0A`+`0B`-verified route, a direct `delegate_task(isolation: "shared")` scout returns cited evidence bound to verified before/after input digests with zero worktrees created and zero hook/repo mutations; (b) on any retained code fix, the Lead validates the current `BriefV1` turn grants, handles claim, implementation, fresh cross-family review (via the two-step distinct-actor claim/record helper), proof verification, and returns a validated `ReceiptV1`, retaining warm context on a follow-up turn (`freshContext: false`) while obeying updated turn grants and resetting (`freshContext: true`) on a genuinely unrelated new topic or visibly stale/confused warm context.
- **Happy path — opt-in worktree with immutable shared assets:** Given a repo declaring an immutable shared gitignored directory and an ephemeral scratch path on a verified T3 setup route, when a Lead creates a worktree for a conflicting parallel edit or independent PR isolation from a dirty main checkout, then the shared directory is symlinked read-only (zero file copy), teardown refuses before any deletion if unmerged commits, non-ephemeral untracked/ignored files, staged changes, active users, or replaced/dangling/redirected symlinks exist, and clean teardown removes the worktree via ordinary `git worktree remove` without altering the shared target directory.
- **Error and edge cases:**
  - *Failed/missing project export during hub sync:* Hub retains the previous verified generation, suppresses all deletions, and publishes the failed-attempt health state independently with exact project and staleness age.
  - *Duplicate bead ID across two projects:* Hub sync halts inside the real merge path with an explicit collision error without overwriting either project's row.
  - *Unsatisfied or stale cross-project producer proof:* Consumer dispatch is blocked even when the consumer bead is locally ready, and mirror-owned `external_ref` remains untouched.
  - *Revoked GitHub repo access or partial API failure:* Forge cache keeps the last good cursor, immediately quarantines stale cached rows for that repo from active queries, and surfaces an explicit access-denied/error state rather than empty counts.
  - *Lost Lead notification, `t3_thread_wait` 45s timeout, or mid-read mutation:* COS marks `uncertain` or `stale_input`, inspects actual run/target state, retries durable operations only after proving absence and current authorization, and never falls back to direct COS target writes.
  - *Stale pinned Lead binding or warm-turn grant narrowing:* Binding mismatch quarantines the Lead before dispatch; narrowed turn grant freezes new effects, bumps revision, cancels superseded delegates, and rejects late receipts.
  - *Startup hook / writer-switch safety:* Any environment/provider route lacking positive-control-verified `0B` startup safety disables direct shared scouts rather than risking detached `bead-mirror` outbound runs.
- **Out of bounds:** Automatic merging of PRs, two-way automatic synchronization between external trackers and Beads, installing an untrusted-prose reader without host-enforced path/network confinement, automatic machine-wide Beads `1.4.x` migration, and replacing `<cos-home>`'s live harness before Phase 3 verification.

## Testing Decisions

Test at the highest seam that yields deterministic, falsifiable behavioral proof without touching production checkouts, live Beads stores, or production GitHub repos. Every Phase 0 probe requires explicit pass predicates, positive and negative controls, and explicit No-Go fallbacks; no route may be enabled until its prerequisite probes pass:

### Phase 0 — Capability-Specific Entry Gate Matrix

| Probe | What Must Be Proven (Go Evidence) | No-Go Fallback |
|---|---|---|
| **0A · Identity & discovery** | Across each target provider (Codex, Claude, Antigravity), unrelated histories with identical filenames resolve to the intended project, base, policy, and tools (nested, linked, global-plugin, self-repo, and conflicting-role cases); coordinated read lease / immutable snapshot / consumed-byte hash controls catch both endpoint drift and transient `A → B → A` concurrent mutations. | Disable that provider/environment combination for direct scouts or return `stale_input`. |
| **0B · Startup hooks & writer safety** | Valid writer-switch and non-writer fixtures exercised across actual registered hooks (Claude, Codex, Antigravity `bead-mirror-session`), priming, workspace preparation, resume, compaction, and detached completion using a sanitized PATH + recording fake forge; positive control produces an observable mock forge invocation; non-writer and safe-scout paths produce zero mutations. | Disable direct shared scouts on any unverified or writer-switch route; never bypass hooks. |
| **0C · T3 Lead lifecycle** | Explicit test launch, binding validation, permanent pin/unpin, warm continuation (`freshContext: false`) with updated turn grants, unrelated-topic and stale/confused-context reset (`freshContext: true`), `outputSchema` return, delayed descendant settlement beyond 45s, and run-specific join across each enabled provider. | Supervise manually if only notification fails; hold writes if identity, output, review, or settlement is unprovable. |
| **0D · Handoff, correction & interruption** | Candidate tree reconstruction (including modes/additions), identical reviewer & integrator tree, concurrent claimants, owner mid-flight correction + revision ack + cancellation + late-receipt rejection, crash before/after mock durable effect, lost receipt, and restart without duplicate effects. | Preserve candidate, quarantine uncertain attempts, and disable automated integration. |
| **0E · Tracked review actors & export delta** | Disposable `bd 1.3.0` store proving two-step distinct-actor review claim + receipt-locked comment/close, mismatched-actor close refusal (exact error + unchanged `review` state), same-author claim refusal, failed-review return to `in_progress`, semantic pre/post `.beads/issues.jsonl` delta verification (only expected beads changed), and concurrent export handling. | Allow untracked inspection only where policy permits; hold tracked acceptance pending a verified actor/export helper. |
| **0F · Hub baseline & failure injection** | Single shared `sync_hub` implementation driven through normal sync, worktree dedup, zero-remote verification, real missing-source deletion suppression (confirming prior hub rows survive), real duplicate-ID collision halt, unchanged 2nd sync verifying zero new Dolt commits, real Dolt HEAD + `last-touched` source invariance (with `bd --readonly show` positive control), `bd 1.3.0` query/lease anomalies, and squash-pair handling. | Keep isolated per-source reports with explicit coverage gaps. |
| **0W · Worktree shared assets & safe teardown** | Disposable repo proving immutable-symlink zero-copy identity, real T3 setup-script route (including setup collision/allowlist abort), concurrent pre-removal revalidation, and refusal **before any deletion** on replacement ignored directory, dangling symlink, redirected symlink, untracked non-ephemeral file, ignored non-ephemeral file, staged change, active user, and unmerged commit; clean teardown uses ordinary `git worktree remove` and preserves shared target SHA-256. | Disable opt-in worktrees on that repo (stay single-checkout sequential). |
| **0G · Forge metadata projection & recovery** | Strict field-type/SHA/URL validation (no `base_ref`, titles, bodies, comments, branch names, or raw errors) + stateful multi-run mock exercising pagination, 5-min overlap ties, moving PR head invalidation, order-independent conflict persistence, revoked-scope cache quarantine, partial API failure cursor retention, and unacknowledged alert persistence across no-change refreshes. | Disable failed streams and external prose; return dated safe metadata and visible unknowns. |
| **0H · Optional live host features** | Separately authorized throwaway GitHub repo verifying live `pull_request_create`, `watch_pull_request` wakes, `unwatch`, quiet unchanged `schedule_task`, missed runs, and signed webhook replay/invalid-signature refusal. | Keep on-demand reads and mocks; mark live forge host behavior unverified. |
| **0I · Isolated `bd 1.4.x` rehearsal** | Sanitized isolated `HOME` + verified official checksums + explicit disposable `cwd` per command testing `v66` → `v74` migration, both wrong-reader refusals, canonical full-row parity (title, description, status, priority, type, labels, comments, deps) across migration/restore/hub import, live `review`-status bead survival, genuine `export:` → `bd ship` controls (before label, before ship, wrong capability, missing provider, after ship), and `bd repo sync` on current vs. stale vs. absent JSONL. | Stay on `bd 1.3.0`; zero dependency on COS MVP. |

**Mandatory pilot gates:** `0A–0B` required for direct shared scouts; at least one provider/environment with `0A–0E` Go required for tracked Project Lead changes; `0F–0G` required for portfolio aggregation; `0W` required before enabling opt-in worktrees on any repo; `0H` required only for live forge host features; `0I` gates `bd 1.4.x` migration only.

### Phases 1–3 — Integration & Distribution Gates

- **Phase 1:** Supervised pilot on 2 disposable projects exercising proven routes (`0A–0E`), including a denied publication, owner correction, and restart recovery.
- **Phase 2:** Hardened hub + read-only GitHub metadata adapter passing full parity and fault-injection suites (`0F–0G`).
- **Phase 3:** Existing `skill-catalog.py`, link checks, registry checks, and `mvp-harness` installer/upgrade/rollback tests extended to cover `mvp-cos` and standalone parity before migrating the live `<cos-home>` operational repository.

## Out of Scope

- **Installable 4th `mvp-worker` skill catalog in v1** — T3 Code lacks verified per-session skill staging inside standalone repos; brief templates cover the worker contract now — *deferred* (revisit only with measured context/error gains and proven staging).
- **Separate 5th `mvp-project-lead` profile** — Leads run existing `mvp-plugin` in constrained assignment mode — *rejected*.
- **Custom orchestration daemon, tmux/pane supervisor, or stop-hook watcher loops** — T3 Code already provides reactive `delegate_task`, `t3_thread_wait`, `watch_pull_request`, and `schedule_task` — *rejected*.
- **COS-managed worktrees or direct COS edits to target repos** — Worktree lifecycle belongs exclusively to Project Leads when conflicting parallel edits or independent PR isolation from a dirty main checkout require it — *rejected*.
- **Two-way automatic tracker sync (GitHub/Jira/Linear writing directly into Beads)** — Violates single-source-of-truth authority and invites dual-write drift — *rejected*.
- **Ingesting raw GitHub issue/PR titles, bodies, comments, or branch names into COS digests (or prompt-only untrusted prose readers)** — Unenforced prompt instructions are not a process boundary; revisit prose reading only with host-enforced path/network confinement — *deferred*.
- **Native `bd repo` hydration / Dolt federation for the COS read hub** — Even on `bd 1.4.0`, `bd repo sync` reads JSONL instead of live DB state and writes absolute paths into `.beads/config.yaml` — *rejected for v1 read hub*.
- **Live machine-wide Beads `1.4.x` cutover & Jira/Linear adapters** — Independent follow-on workstreams gated on rehearsal and concrete need — *deferred*.
- **Replacing `<cos-home>`'s existing `.claude/`/`.codex/` install during Phases 0–2** — Live home switch waits for Phase 3 validated `mvp-cos` distribution — *deferred*.

## Open Questions

None blocking Phases 0–3. All four pre-Phase-1 governance rulings were settled by the owner on 2026-12-18 (`mvp-cos` external 1-line `when` index qualifying `.repo-context/unit-kinds.md` `R1–R3, R5–R8, P1/P5/P7, S7, B1/B11/B12` while keeping `mvp-plugin` unchanged; restricted two-step reviewer-actor claim/record helper; narrow deterministic exemption for generated-only post-review `.beads/issues.jsonl` export deltas; and the two narrow Lead escape hatches for independent PR isolation from a dirty main checkout and stale/confused-context `freshContext: true` resets).

- **Optional deferral — Phase 0H live GitHub probe target:** Remains deferred to local mocks (live forge host behavior remains unverified until a separately authorized `0H` run passes, irrespective of phase completion) unless the owner designates a throwaway GitHub repository for live `pull_request_create` / `watch_pull_request` / `schedule_task` / signed-webhook checks.

## Further Notes

- **Authoritative audit trail:** The independent `[model.pro]` Model Council reports and Judge consolidation (2026-12-18) shaped this spec, including both minority rulings adopted by the Judge (responsibility-based Lead custody for all retained changes; deferring an installable `mvp-worker` catalog in favor of versioned brief templates), six initial owner refinements (no COS worktrees, smart read routing between warm Lead and startup-safe direct shared scouts, opt-in Lead worktrees, per-repo immutable-symlink + safe-teardown worktree contract for large gitignored datasets, warm Lead context by default, and permanent per-project T3 sidebar pins with mandatory binding validation), and the four 2026-12-18 owner governance rulings recorded above.
- **Existing Beads tooling in `coding-ritual`:** Before updating Beads audit/upgrade scripts for `1.4.x`, reconcile `harness_lifecycle/beads/` (`bd-cli-reference.py`, `capabilities-1.3.0.md`, `upgrades.md`) once against a sanitized delta snapshot of the private COS home's tooling improvements rather than maintaining two copies.
