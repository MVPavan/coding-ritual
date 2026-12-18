# Private `<cos-home>` Cutover & Rollback Runbook (`C3.2`)

Status: **Prepared & rehearsed on disposable fixture; live `<cos-home>` cutover HELD pending explicit owner go-ahead (`cr-pflu.2` remains OPEN).**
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
3. Migrate private `EnrollmentV1` entries and read-only owner policy into `<cos-home>`'s private config while keeping **all** runtime state gitignored and outside Dolt replication:
   - Machine-local repo paths (`<cos-home>/.cos/state/` or `*.local.*`)
   - Live thread bindings (`thread-bindings.json`)
   - Attempt journals, producer holds (`holds.json`, `holds.lock`), and backup snapshots (`.cos/backups/`)
   - Local Beads Hub view (`.cos/hub/`) and Forge Cache view (`.cos/forge/`)
4. Confirm zero private state exposure in Git:
   ```bash
   git -C "$COS_HOME" status --short
   ```
   Verify none of `.cos/state/`, `.cos/hub/`, `.cos/forge/`, `.cos/backups/`, `holds.json`, or `thread-bindings.json` appear as tracked or untracked entries.

## 4. Step 3 — Verify `doctor.sh` & Zero-Spawn Portfolio Status

Run the resolved distribution doctor binding both target and plugin roots:

```bash
CLAUDE_PROJECT_DIR="${COS_HOME:?}" \
CLAUDE_PLUGIN_ROOT="$PLUGIN_ROOT" \
bash "$PLUGIN_ROOT/scripts/doctor.sh"
```

Required verification outcomes:
- `doctor.sh` exits `0` with `0 failed` (24/24 stamped files verified, zero COS procedures under `.agents/skills/` or `.claude/skills/`, `cos/profile/index.md` byte-exact, `.gitignore` exclusions active and untracked, static AST/import check clean).
- Read-only zero-spawn portfolio digest runs cleanly against local `.cos/hub/`, `.cos/forge/`, and `.cos/state/holds.json` without spawning any worker or mutating any target repository.

## 5. Step 4 — Reversible Rollback Procedure

### A. Rolling back a subsequent `mvp-cos --update`

When rolling back an `mvp-cos` update (already installed `<cos-home>`):

```bash
CLAUDE_PROJECT_DIR="${COS_HOME:?}" \
CLAUDE_PLUGIN_ROOT="$PLUGIN_ROOT" \
bash "$PLUGIN_ROOT/scripts/install-cos.sh" --rollback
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

## 7. Live Cutover Sign-Off Record (Pending Owner Authorization)

- Owner authorization recorded: **PENDING** (`cr-pflu.2` OPEN)
- Live backup manifest verified: **PENDING**
- Live `doctor.sh` exit 0: **PENDING**
- Live read-only portfolio digest verified: **PENDING**
- Live rollback drill verified: **PENDING**
