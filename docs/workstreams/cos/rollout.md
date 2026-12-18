# Owner-Gated Staged Repository Enrollment Plan (`C3.3`)

Status: **Batch 1 (2 repos) enrolled & live Hub/Lead verified (2026-12-18, owner-authorized); Batch 2+ HELD pending Batch 1 retained-change verification and separate per-batch owner authorization (`cr-pflu.3` remains OPEN).**
Governing spec: `docs/specs/2026-12-18-cos-architecture.md` (§2 Target project repos & Lead assignment mode; §3 Portfolio Aggregation; §4 Beads `1.3.0` → `1.4.x` Upgrade Policy).
Governing roadmap: `docs/workstreams/cos/roadmap.md` (`C3.3`, bead `cr-pflu.3`).

## 1. Enrollment Invariants & Authorization Gates

Every enrollment batch requires **separate, explicit owner authorization** recorded before any of the following actions occur:

- Creating a pinned Project Lead thread for a repository.
- Installing or updating `mvp-plugin` (`v2.0.1`, Lead assignment mode + worker brief v1) in a target repository.
- Applying optional `0W` non-code asset/worktree policy in a target repository.
- Enabling Beads Hub read-only export sync or Forge Cache polling for a target repository.

Non-negotiable invariants across every batch:
- **Zero private identifiers in this public workshop:** Repository names, local filesystem paths, GitHub slugs, and thread IDs live exclusively in private `<cos-home>` configuration (`EnrollmentV1` + gitignored local state), never in `coding-ritual`.
- **No silent adoption:** Target repos without explicit owner enrollment remain outside COS scope and are never mutated.
- **No live `bd 1.4.x` upgrade during enrollment:** Beads `1.3.0` → `1.4.x` (`v66` → `v74`) remains decoupled and runs only under its own owner-authorized maintenance window per `harness_lifecycle/beads/upgrades.md` and `docs/workstreams/cos/bd14-rehearsal-evidence.md`.

## 2. Staged Batch Plan

| Batch | Target count | Prerequisite gate | Entry actions (only after owner go-ahead) | Exit verification before requesting next batch |
|---|---|---|---|---|
| **Batch 1 (Initial canary)** | 2 active repositories (`repo-01`, `repo-02` in private `<cos-home>`) | `C3.2` live `<cos-home>` cutover verified & owner authorizes Batch 1 | Record `EnrollmentV1` entries in `<cos-home>`; install/verify `mvp-plugin` (`v2.0.1`) + optional `0W` asset policy where approved; create pinned Project Lead threads for Batch 1 repos; enable Hub + Forge Cache read-only adapters | All 3 Batch 1 acceptance checks pass (see §3 below); zero unapproved mutations; zero private-state exposure in Git |
| **Batch 2 (Early expansion)** | +3–5 active repositories (total 5–7) | Batch 1 exit checks recorded + separate owner authorization for Batch 2 | Repeat enrollment, `mvp-plugin` verify, Lead pinning, and Hub/Forge adapter enablement for approved Batch 2 list | Hub atomic refresh parity, Forge Cache per-repo cursor isolation, and zero-spawn digest latency stay within spec budgets |
| **Batch 3+ (Full active portfolio)** | Remaining approved repositories (up to 7–15 active repos) | Prior batch exit checks recorded + separate owner authorization per batch | Onboard remaining approved repos in bounded batches (max 4–5 repos per batch) | Full portfolio digest renders without spawning workers; overdue-job and quarantine alerts behave cleanly on fault drills |

## 3. Batch 1 Exit Verification Checklist (Required Before Requesting Batch 2)

Each check below must pass on the live cut-over `<cos-home>` against Batch 1 repositories before requesting Batch 2 authorization:

1. **Live read routing:** Read-only inquiry for a Batch 1 repo routes via bounded direct read worker (or local cache) with zero target-repo mutations and valid `ReceiptV1`.
2. **Pinned-Lead retained change:** One owner-authorized bounded change executes through a Batch 1 repo's pinned Project Lead thread, passing review gates (distinct reviewer-actor attribution where tracked review bead applies) with clean Git/Beads state.
3. **Zero-spawn portfolio status check:** COS portfolio status request answers strictly from local Beads Hub + Producer Holds + Forge Cache (`build_portfolio_digest`), spawning **zero** subagents/Leads, surfacing zero raw untrusted GitHub prose, and leaving every source `.beads/` Dolt store untouched.
4. **Rollback / unenroll check:** Removing a test repo from `EnrollmentV1` drops it cleanly from subsequent Hub/Forge refreshes without touching the target repository's Git or Beads state.

## 4. Per-Batch Owner Authorization Log

| Batch | Authorized repos (opaque count only; names kept in `<cos-home>`) | Owner authorization | Exit verification status |
|---|---|---|---|
| Batch 1 | 2 active repos (recorded in `<cos-home>/enrollments.local.json`) | **AUTHORIZED (2026-12-18)** | **IN PROGRESS** — `mvp-plugin v2.0.1` (`Lead` mode + `worker-brief-v1.md`) updated cleanly (`0 conflicts`), 2 pinned Project Lead threads initialized & warm-context read check verified, live Beads Hub atomic sync (`gen=1`, `1,615` rows, `0` source `.beads/` mutations) & live zero-spawn portfolio digest verified (`schema=1.0`, metadata-only notice clean). Pending first owner-directed retained change via a Batch 1 pinned Lead before requesting Batch 2. |
| Batch 2 | TBD (3–5 repos) | **PENDING** | **NOT STARTED** |
| Batch 3+ | TBD (up to 7–15 total) | **PENDING** | **NOT STARTED** |
