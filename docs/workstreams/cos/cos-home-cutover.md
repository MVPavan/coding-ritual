# Private `<cos-home>` Cutover & Rollback Runbook (`C3.2`)

Status: **Live `<cos-home>` cutover COMPLETE and verified (2026-12-18, owner-authorized; `cr-pflu.2` closed).**
Governing spec: `docs/specs/2026-12-18-cos-architecture.md` (§2 Packaging, Authoring & Surface Split; Private operating home).
Governing roadmap: `docs/workstreams/cos/roadmap.md` (`C3.2`, bead `cr-pflu.2`).
Distribution artifact: `mvp-harness/plugins/mvp-cos/` (`v1.0.0`, published cleanly from workshop commit `b1c8a38c`, submodule commit `ea1361c`).

## 1. Hard Safety Gate (Owner Go-Ahead Required)

Do **not** modify live `<cos-home>` until all prerequisites below are confirmed and the owner records explicit go-ahead on `cr-pflu.2`:

- [ ] Owner explicitly authorizes mutating live `<cos-home>` (standing workshop grants do not authorize live sibling operational repo writes).
- [ ] All active sessions, hooks, or scheduled jobs targeting `<cos-home>` are paused.
- [ ] `git -C "${COS_HOME:?}" status --short` is inspected and any uncommitted work is accounted for before backup.
- [ ] `COS_HOME` points to the real `<cos-home>` checkout and `PLUGIN_ROOT="$PWD/mvp-harness/plugins/mvp-cos"` resolves to the verified `mvp-cos` plugin directory.

## 2. Step 1 — Capture Verified Reversible Pre-Cutover Backup

Capture an out-of-tree backup directory outside `<cos-home>` (never inside a tracked path) with a SHA-256 manifest covering legacy `.claude/`, `.codex/`, `CLAUDE.md`, `AGENTS.md`, `.gitignore`, and any existing private operational config:

```bash
export COS_HOME="<path-to-cos-home>"
export PLUGIN_ROOT="$PWD/mvp-harness/plugins/mvp-cos"
export BACKUP_DIR="<out-of-tree-backup-dir>/cos-home-pre-cutover-$(date -u +%Y%m%dT%H%M%SZ)"

mkdir -p "$BACKUP_DIR"
git -C "$COS_HOME" rev-parse HEAD > "$BACKUP_DIR/pre-cutover-head.txt"
git -C "$COS_HOME" status --porcelain > "$BACKUP_DIR/pre-cutover-status.txt"

# Copy legacy control files & local directories (preserving timestamps/permissions)
for item in CLAUDE.md AGENTS.md .gitignore .claude .codex; do
  if [ -e "$COS_HOME/$item" ]; then
    cp -a "$COS_HOME/$item" "$BACKUP_DIR/"
  fi
done

# Record verifiable SHA-256 manifest for every backed-up regular file
(
  cd "$BACKUP_DIR" && \
  find . -type f ! -name 'pre-cutover.sha256' ! -name 'pre-cutover-head.txt' ! -name 'pre-cutover-status.txt' \
    -print0 | sort -z | xargs -0 sha256sum > pre-cutover.sha256
)
(cd "$BACKUP_DIR" && sha256sum -c pre-cutover.sha256)
```

Keep `$BACKUP_DIR/pre-cutover.sha256` private (outside this public workshop repository).

## 3. Step 2 — Install `mvp-cos` Profile & Migrate Private Policy

1. If legacy root `CLAUDE.md` or `AGENTS.md` exists from the Oct 2026 setup and has been captured in `$BACKUP_DIR` with verified SHA-256 digests, move those legacy root entry files aside before fresh install (or retain them and reconcile any `.template-new` sidecars after install).
2. Run the fresh `mvp-cos` installer against `<cos-home>`:
   ```bash
   CLAUDE_PROJECT_DIR="${COS_HOME:?}" \
   CLAUDE_PLUGIN_ROOT="$PLUGIN_ROOT" \
   bash "$PLUGIN_ROOT/scripts/install-cos.sh"
   ```
   Expected result: `OK mvp-cos v1.0.0 install complete (installed=24, updated=0, preserved_conflicts=0)`, zero files under `.agents/skills/` or `.claude/skills/`, managed `.gitignore` block installed.
3. Migrate private `EnrollmentV1` entries and read-only owner policy into `<cos-home>`'s private config while keeping **all** runtime state in the canonical `mvp-cos` gitignored paths (outside Dolt replication):
   - Machine-local repo paths & read-only enrollment/policy config (`enrollments.local.json`, `policy.local.yaml`, `*.local.*`)
   - Live thread bindings (`thread-bindings.local.json`)
   - Producer holds, quarantine state, attempt journals, locks, and backup snapshots (`holds.json`, `quarantine.json`, `attempts/`, `*.lock`, `.cos/backups/`)
   - Local Beads Hub view (`hub.local/`) and Forge Cache view (`forge-cache/`)
4. Confirm zero private state exposure in Git:
   ```bash
   git -C "$COS_HOME" status --short -uall
   ```
   Verify none of `enrollments.local.json`, `policy.local.yaml`, `thread-bindings.local.json`, `holds.json`, `quarantine.json`, `hub.local/`, `forge-cache/`, `attempts/`, `.cos/backups/`, or `*.lock` appear as tracked or untracked entries.

## 4. Step 3 — Verify `doctor.sh` & Zero-Spawn Portfolio Status

Run the resolved distribution doctor binding both target and plugin roots:

```bash
CLAUDE_PROJECT_DIR="${COS_HOME:?}" \
CLAUDE_PLUGIN_ROOT="$PLUGIN_ROOT" \
bash "$PLUGIN_ROOT/scripts/doctor.sh"
```

Required verification outcomes:
- `doctor.sh` exits `0` with `0 failed` (24/24 stamped files verified, zero COS procedures under `.agents/skills/` or `.claude/skills/`, `cos/profile/index.md` byte-exact, `.gitignore` exclusions active and untracked, static AST/import check clean).
- Read-only zero-spawn portfolio digest runs cleanly against local `hub.local/`, `forge-cache/`, and `holds.json` without spawning any worker or mutating any target repository.

## 5. Step 4 — Reversible Rollback Procedure

### A. Rolling back a subsequent `mvp-cos --update`

When rolling back an `mvp-cos` update (already installed `<cos-home>`), pass the verified backup directory printed by `--update`:

```bash
CLAUDE_PROJECT_DIR="${COS_HOME:?}" \
CLAUDE_PLUGIN_ROOT="$PLUGIN_ROOT" \
bash "$PLUGIN_ROOT/scripts/install-cos.sh" --rollback "<cos-home>/.cos/backups/<timestamp-pid>"
```

Then re-run `doctor.sh` and confirm exit `0`.

### B. Rolling back the initial `C3.2` fresh cutover to pre-cutover backup

If the initial fresh cutover must be reverted completely:

1. Verify `$BACKUP_DIR/pre-cutover.sha256` is intact (`(cd "$BACKUP_DIR" && sha256sum -c pre-cutover.sha256)`).
2. Remove every file listed in `<cos-home>/.cos/cos-manifest.txt` (column 1, tab-separated), then remove `<cos-home>/cos/` and `<cos-home>/.cos/`.
3. Remove the `# >>> mvp-cos managed` block from `<cos-home>/.gitignore` (or restore the backed-up `.gitignore` if one existed prior to cutover).
4. Restore all files from `$BACKUP_DIR` into `<cos-home>` and verify byte-for-byte SHA-256 parity against `$BACKUP_DIR/pre-cutover.sha256`:
   ```bash
   (cd "$COS_HOME" && sha256sum -c "$BACKUP_DIR/pre-cutover.sha256")
   git -C "$COS_HOME" status --short
   ```

## 6. Disposable Fixture Rehearsal Evidence (2026-12-18)

Executed against a disposable temporary Git repository seeded with a legacy `.claude/settings.json` + `CLAUDE.md` baseline (zero writes to live `<cos-home>`):

- **Backup manifest:** 3 baseline files copied out-of-tree and hashed (`pre-cutover.sha256`).
- **Install:** `install-cos.sh` exited `0` (`OK mvp-cos v1.0.0 install complete (installed=24, updated=0, preserved_conflicts=0)`).
- **Doctor:** `doctor.sh` exited `0` (`6 passed, 1 warnings, 0 failed`; warning was expected `bd` optional check or `pydantic` env check depending on interpreter).
- **Private state isolation:** seeded `.cos/state/holds.json`, `.cos/state/thread-bindings.json`, `.cos/hub/`, `.cos/forge/`; `git status --porcelain` showed `0` exposed private-state entries.
- **Zero-spawn portfolio digest:** `cos.portfolio.build_portfolio_digest(...)` imported cleanly from the installed fixture and returned `schema=1.0`, `projects=0`, `untrusted_data_notice` verified (`zero raw` prose).
- **Full rollback drill:** removed all 24 manifest-tracked files + `cos/` + `.cos/` + generated `.gitignore`, restored all 3 backed-up files, verified 3/3 SHA-256 digest matches, and confirmed `git status --porcelain` returned completely clean (`POST_ROLLBACK_GIT_CLEAN: True`).

## 7. Live Cutover Sign-Off Record (2026-12-18 — Sanitized)

- **Owner authorization recorded:** Confirmed (explicit owner go-ahead on 2026-12-18 prior to any live `<cos-home>` write).
- **Pre-cutover baseline & reversible backup:** Captured out-of-tree backup of legacy `.claude/`, `.codex/`, `CLAUDE.md`, `AGENTS.md`, `.gitignore`, `.repo-context/`, `scripts/`, and machine-local project list (`183` regular files verified via `sha256sum -c pre-cutover.sha256`; manifest SHA-256 `069871cb582ca43fded781d7bd662941215d57c8a0cf3e38400ceab24e237903`; retired Oct-2026 skills/agents moved non-destructively into out-of-tree backup while preserving Beads `SessionStart` and safety `PreToolUse` hooks).
- **Live install (`mvp-cos v1.0.0` @ `b1c8a38c`):** Exited `0` (`installed=24, updated=0, preserved_conflicts=0`); zero COS procedures under `.agents/skills/` or `.claude/skills/`.
- **Private local state isolation:** Seeded canonical gitignored `enrollments.local.json` (read-only owner policy, 6 candidate repos unenrolled pending per-batch `C3.3` authorization), `holds.json`, `thread-bindings.local.json`, `hub.local/`, `forge-cache/`, and `attempts/`; `git status --short -uall` confirmed `0` exposed private-state entries.
- **Live rollback drill:** Executed `install-cos.sh --update` followed by `install-cos.sh --rollback <backup-dir>` (`3 file(s) restored, 0 added file(s) removed`); private local state remained untouched and gitignored.
- **Resolved live `doctor.sh`:** Exited `0` (`7 passed, 0 warnings, 0 failed`, including live isolated Python+Pydantic import check for all 13 manifest-verified `cos` modules and `bd 1.3.0`).
- **Live zero-spawn portfolio digest:** `cos.portfolio.build_portfolio_digest(...)` executed cleanly against canonical `hub.local/`, `forge-cache/`, and `holds.json` (`schema=1.0`, `hub_gen=0`, `projects=0`, metadata-only untrusted-data notice verified).
