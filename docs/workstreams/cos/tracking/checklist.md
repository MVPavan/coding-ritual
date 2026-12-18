<!-- BD:GENERATED START -->
# Checklist — cos
_generated from bd @ 2026-12-18T23:55:40Z — DO NOT EDIT (run: BD_RENDER=1 bash <tracker-skill-dir>/scripts/bd-render-tracking.sh)_
_Roadmap: [roadmap.md](../roadmap.md) · Brainstorm: [2026-12-18-cos-architecture.md](../../../../docs/specs/2026-12-18-cos-architecture.md)_
## [C0] Entry gate closure & governance
- [x] `cr-j91t.1` C0.1: Baseline checks, governance rulings, workshop hygiene gate & committed local Phase 0 probes
- [x] `cr-j91t.2` C0.2: Live multi-provider identity, startup-safety & Lead lifecycle gates (0A, live 0B, 0C)
  - 📝 resume with: full-access T3 thread (t3_project_create denied in auto mode) to complete live 0A 5-topology + live 0B non-writer/writer-switch probes; offline 0A + live multi-provider 0C (Claude, Codex, Antigravity) already verified in docs/workstreams/cos/phase0-gates.md
- [x] `cr-j91t.3` C0.3: Interruption/correction gate (0D), real T3 runSetupScript (0W), matrix closure & sanitized Beads tooling sync
  - 📝 resume with: (1) full-access T3 thread for real 0W runOnWorktreeCreate probe (t3_project_create denied in auto mode), and (2) sanitized external delta snapshot at scratchpad/cos-c0/beads-delta-snapshot/manifest.sha256 for capabilities-1.3.0.md + upgrades.md; 0D recovery suite and bd-cli-reference.py hardening already passed

## [C1] Supervised COS MVP
- [x] `cr-c6hh.1` C1.1: Contracts, validators, authority-boundary guards, durable-effect ledger & safe worktree helper
- [x] `cr-c6hh.2` C1.2: Two-step restricted reviewer-actor helper & verified .beads/issues.jsonl delta gate
- [x] `cr-c6hh.3` C1.3: mvp-cos source profile, external 1-line when index & mvp-plugin Lead assignment mode + worker brief v1
- [x] `cr-c6hh.4` C1.4: Supervised 2-project disposable pilot (gated on >=1 0A-0E Go route)

## [C2] Trustworthy portfolio aggregation
- [x] `cr-s2i0.1` C2.1: Production generic Beads Hub (hub-sync, hub-query, cross-project holds, bd 1.3.0)
- [x] `cr-s2i0.2` C2.2: Production read-only metadata-only GitHub Forge Cache adapter
- [x] `cr-s2i0.3` C2.3: Portfolio digest integration, production 0F-0G fault suite & 0H deferral/exception gate

## [C3] Distribution, <cos-home> cutover & expansion
- [x] `cr-pflu.1` C3.1: mvp-harness two-profile publishing, installer, doctor & scrub guards
- [x] `cr-pflu.2` C3.2: Live private <cos-home> backup, cutover & rollback proof (owner-gated)
  - 📝 Prepared sanitized reversible cutover & rollback runbook in docs/workstreams/cos/cos-home-cutover.md; verified on disposable /tmp fixture (install=24, doctor exit 0, 0 private-state exposure, zero-spawn digest ok, 3/3 rollback SHA-256 match, clean post-rollback git status). Held OPEN pending explicit owner authorization before touching live <cos-home>.
- [ ] `cr-pflu.3` C3.3: Owner-gated staged repository enrollment & decoupled Beads 1.4.x cutover runbook  ← ready
  - 📝 Prepared sanitized per-batch enrollment plan (docs/workstreams/cos/rollout.md), retained digest-verified 0I evidence (docs/workstreams/cos/bd14-rehearsal-evidence.md + tests/cos/test_bd14_evidence_integrity.py), and decoupled bd 1.3.0->1.4.x (v66->v74) runbook in harness_lifecycle/beads/upgrades.md. Zero live repo enrollment or bd 1.4.x migration executed; held OPEN pending C3.2 live cutover and per-batch owner authorization.  /  Batch 1 (2 owner-authorized repos) enrolled in <cos-home>/enrollments.local.json (EnrollmentV1 validated): mvp-plugin v2.0.1 Lead mode updated (0 conflicts), 2 pinned Project Lead threads initialized & warm-context read check verified, live Beads Hub atomic sync (gen=1, 1615 rows, 0 source .beads mutations) & live zero-spawn portfolio digest verified (schema=1.0, metadata-only notice clean). Held OPEN pending first owner-directed retained change via a Batch 1 pinned Lead and any Batch 2+ authorization.


<!-- BD:GENERATED END -->

<!-- Human notes below this line are preserved across renders. Everything above is bd-generated; do not hand-edit it. -->
