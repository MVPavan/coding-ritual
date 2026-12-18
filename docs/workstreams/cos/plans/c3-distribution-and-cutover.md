# Phase C3 Implementation Plan: Distribution, `<cos-home>` Cutover Prep & Rollout (`cr-pflu`)

Governing spec: `docs/specs/2026-12-18-cos-architecture.md` (approved 2026-12-18)
Governing roadmap: `docs/workstreams/cos/roadmap.md` (`C3` epic `cr-pflu`)

## Stages & Hard Stop Boundaries

| Stage | Bead | Scope | Stop Gate |
|---|---|---|---|
| `C3.1` | `cr-pflu.1` | Extend `publish-scrub.txt` & `genericize.sh` (local private denylist hook); publish synced standalone `mvp-plugin` (Lead assignment mode + worker brief v1); build, publish, test (`publish`, `install`, `--update`, `--rollback`, `doctor`, acceptance, Docker clean-room `from-zero`), and cross-family review `mvp-harness/plugins/mvp-cos/` alongside unchanged `mvp-plugin` (`mvp-minimal` untouched); commit submodule + root pointer and close `cr-pflu.1` | Fully authorized under standing grant |
| `C3.2` | `cr-pflu.2` | Author sanitized reversible `<cos-home>` cutover & rollback runbook (`docs/workstreams/cos/cos-home-cutover.md`) verified against a disposable `<cos-home>` rehearsal fixture | **HARD STOP before mutating live `<cos-home>`** — `cr-pflu.2` stays OPEN pending explicit owner go-ahead |
| `C3.3` | `cr-pflu.3` | Author sanitized `docs/workstreams/cos/rollout.md` (per-batch owner-gated enrollment plan), retained digest-verified `docs/workstreams/cos/bd14-rehearsal-evidence.md` + `tests/cos/test_bd14_evidence_integrity.py`, and decoupled `bd 1.3.0 -> 1.4.x` (`v66 -> v74`) cutover runbook in `harness_lifecycle/beads/upgrades.md` | **HARD STOP before enrolling live target repos or running `bd 1.4.x` migration** — `cr-pflu.3` and `cr-pflu` stay OPEN pending explicit owner go-ahead |

## Verification Gates (`C3.1`)
- `bash -n` on all changed/new shell scripts in `mvp-harness/`
- `bash mvp-harness/plugins/mvp-plugin/scripts/test-publish-plugin.sh`
- `bash mvp-harness/plugins/mvp-plugin/scripts/test-build-template.sh`
- `bash mvp-harness/plugins/mvp-plugin/test/installer-b-test.sh`
- Isolated host run of `mvp-harness/plugins/mvp-plugin/test/run-tests.sh`
- `bash mvp-harness/plugins/mvp-plugin/test/acceptance.sh --plugin mvp-harness/plugins/mvp-plugin`
- `bash mvp-harness/plugins/mvp-cos/test/test-publish-cos.sh`
- `bash mvp-harness/plugins/mvp-cos/test/acceptance-cos.sh --plugin mvp-harness/plugins/mvp-cos`
- Docker clean-room `from-zero.sh` for BOTH `mvp-plugin` AND `mvp-cos`
- `uv run python .claude/scripts/skill-catalog.py --check`, `sync-codex.py --check`, `registry.py check`, `uv run pytest -q tests/curation tests/checks tests/cos/test_public_hygiene.py`
- Cross-family `codex/gpt-6.3-astra` (high) critic review before committing `C3.1`
