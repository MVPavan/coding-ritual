# Retained Phase 0I Evidence: Beads `1.3.0` → `1.4.0` (`v66` → `v74`) Rehearsal

Status: **Retained sanitized evidence (zero live `bd 1.4.x` migration executed in `C3.3`).**
Governing spec: `docs/specs/2026-12-18-cos-architecture.md` (§4 Beads `1.3.0` → `1.4.x` Upgrade Policy).
Governing roadmap: `docs/workstreams/cos/roadmap.md` (`C3.3`, bead `cr-pflu.3`).
Operational runbook: `harness_lifecycle/beads/upgrades.md` (§"Decoupled `bd 1.3.0` → `1.4.x` (`v66` → `v74`) cutover runbook").

## 1. Artifact Integrity & Pinning

Rehearsal executed `2026-12-18T06:05:37Z` in isolated temporary workspaces (`all_pass: true`), comparing the pinned `1.3.0` host binary against the checksum-verified official `1.4.0` release tarball:

| Artifact | Value |
|---|---|
| Rehearsal timestamp (UTC) | `2026-12-18T06:05:37Z` |
| Baseline binary (`bd13`) | `bd version 1.3.0 (f45b249ce: HEAD@f45b249ce6b4)` (`<bd-1.3.0-bin>`) |
| Baseline binary SHA-256 (`bd13`) | `fb387d28410390eb9f0ef81f242a0c789c632f0024f58fe6a8b02d3f06ea20ef` |
| Target release tarball | `beads_1.4.0_linux_amd64.tar.gz` |
| Tarball SHA-256 (verified vs upstream `checksums.txt`) | `aa15ed0645ad56ccccfb152d636c88877a3b8715c5c0c4a517da72dab0b81c5d` |
| Target binary (`bd14`) | `bd version 1.4.0 (98652e20e: HEAD@98652e20e06d)` |
| Target binary SHA-256 (`bd14`) | `f4c1bb234927f58cb591fe581f27187999fad378a7dca11f114cb27ded5c6d06` |
| Upstream `checksums.txt` verified | `true` |
| Overall rehearsal verdict (`all_pass`) | `true` |

## 2. CLI Surface Diff (`1.3.0` → `1.4.0`)

- **Added commands in `1.4.0`:** `connect`, `versions`
- **Removed commands in `1.4.0`:** none (`[]`)
- **Check result:** `pass: true`

## 3. Schema Migration (`v66` → `v74`), Refusals, Canonical Parity & Rollback

Rehearsed on a faithful copy seeded with rich issue fields (labels, dependencies, comments, custom statuses `review:wip`):

| Check | Observed result |
|---|---|
| `bd 1.4.0` read-only refusal on unmigrated `v66` store | `true` (fail-closed diagnostic confirmed) |
| `bd 1.4.0` read-write refusal on unmigrated `v66` store | `true` (fail-closed diagnostic confirmed) |
| `v66` store preserved untouched after refusals | `true` |
| Explicit `bd 1.4.0` migration exit code (`migrate_rc`) | `0` (`✓ Schema already at v74` confirmed post-upgrade) |
| Canonical full-row parity after `v66` → `v74` migration | `true` |
| Custom status `review:wip` bead survived migration | `true` |
| `bd 1.3.0` refusal on migrated `v74` store | `true` (fail-closed diagnostic confirmed) |
| Pre-migration `.beads` backup restore rollback parity | `true` (canonical full rows matched pre-migration baseline) |

Non-semantic volatile keys excluded during canonical row comparison:
- Row level: `comment_count`, `compaction_level`, `dependency_count`, `dependent_count`, `updated_at`
- Dependency level: `created_at`
- Comment level: `created_at`, `id`

## 4. Behavioral Parity Controls on `bd 1.4.0`

### A. Blocked & Snoozed Issue Semantics

- Stored `status=blocked` (without dependency edge) missed by `bd blocked`: `true` (matches `1.3.0`; COS hub query must continue unioning stored `blocked` status + dependency-blocked rows).
- Dependency-blocked issue seen by `bd blocked`: `true`.
- Due snoozed issue shown in read-only `bd ready`: `false` (remains `deferred` in export; COS hub query must continue computing `due_snoozed` from `defer_until`).
- Check result: `pass: true`.

### B. Cross-Repo External Dependency & `bd ship` Controls (6/6 Passed)

Exercised genuine `export:` → `bd ship` (`provides:cap-ok`, `ship_cmd_rc: 0`) against a consumer bead:

1. Consumer blocked before provider label: `true`
2. Consumer still blocked after `export:` label before `bd ship`: `true`
3. Consumer still blocked after provider close before `bd ship`: `true`
4. Consumer unblocked after `bd ship` (`provides:cap-ok`): `true`
5. Wrong capability name stays blocked: `true`
6. Missing provider stays blocked: `true`

Check result: `pass: true`.

### C. COS Beads Hub Import Parity & `bd repo sync` Controls

- Hub import canonical parity on `1.4.0`: `true`
- Current-JSONL control absent from hub pre-sync: `true`; verified & hydrated post-sync: `true`
- Stale-JSONL control verified pre-sync: `true` (kept old title `Exported V1`, missed live bead: `true`)
- Absent-JSONL control verified pre-sync: `true` (missed live bead: `true`)
- `bd repo` writes machine-local absolute path to tracked `config.yaml`: `true` (confirms COS must **not** use `bd repo` mutating tracked config; continue staged `bd export` → hub import architecture from `C2.1`)
- Check result: `pass: true`.
