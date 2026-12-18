# Upgrading Beads across projects

How to reason about a `bd` upgrade that touches every Beads-backed project on
a machine. The goal is the thinking that produces a safe procedure, not a
fixed procedure. Each upgrade gets its own concrete plan in its Bead, derived
from these principles and the release's own upgrade notes.

Owner: MVPavan. Written 2026-09-30 while reviewing the 1.1.0 → 1.3.0 plan
(`<cos-home>` bead `<cos-bead>`). Vendor facts below are dated; re-verify them for each upgrade.

## Why this needs care

A `bd` upgrade can apply schema migrations. These are one-way:

- an older binary refuses a database migrated past the schema it knows;
- once a migrated schema is pushed to a Dolt remote, every clone of that
  remote has to follow;
- if two clones migrate independently, the schema forks, and upstream
  documents some forks as unrecoverable.

One shared binary serves every project at once, so a mistake is not limited
to one project.

## Principles

### 1. Map the real topology before trusting any plan

Plans go wrong when they assume a topology. Before planning, list every
`.beads` directory on the machine and record for each:

- storage mode (embedded or server);
- which database it resolves to (`bd where`);
- its Dolt remote (`bd dolt remote list`);
- whether it is its own clone or a git worktree of another clone.

A worktree shares its main clone's database. It is not a second clone, and
running clone procedures in it (for example `bd bootstrap`) is wrong. Also
list every `bd` on `PATH` (`which -a bd`), every long-running `bd` process,
and every *other* machine or cloud session that holds a clone of each Dolt
remote. Those clones are outside the local inventory, and they are the
source of the unrecoverable failures.

*Evidence (checked 2026-09-30):* the first plan counted worktrees as clones
and planned to bootstrap them. It also missed a second `bd` from a global npm
install, a database without a remote, and a legacy server-mode workspace
inside a reference checkout.

### 2. Know exactly what triggers the irreversible step

Find out which commands cause the migration. Do not assume only `bd migrate`
does. In 1.3.0 embedded mode, any command that opens the store (including
reads such as `bd list` and `bd prime`) applies pending migrations, and the
migration freeze does not stop that (upstream #6686, open 2026-09-30).
`bd version` and `bd where` do not open the store.

So installing the new binary where hooks can find it means the next
session-start hook, git hook or agent command migrates whichever project it
touches. Pausing agents is therefore a correctness requirement, not a
courtesy. It covers:

- agent sessions (local and cloud);
- git operations, which run the Beads git hooks;
- scheduled jobs;
- IDE integrations.

### 3. Capture everything the old binary can see, using the old binary

A backup taken with the new binary is post-migration and protects nothing.
Two backups per database, both taken with the old binary and with no `bd`
process running:

- a copy of the whole `.beads` directory, which keeps Dolt history, config
  and clone-local tables. This is the real rollback;
- a `bd export --all` JSONL, which is issue-complete and importable by any
  version. This is the audit trail.

Record a baseline (`bd stats --json`, `bd doctor`) to compare against
afterwards. Keep the old binary, and check its hash.

### 4. Converge every source of truth before migrating

Migrating a database that is missing commits from elsewhere can strand the
database permanently. In 1.3.0, migration 0062 makes a migrated store unable
to merge any un-pulled pre-migration commits (upstream #6727, P0,
open 2026-09-30).

So before migrating:

- push and pull with the old binary;
- confirm a second pull has nothing new;
- absorb any Beads changes that arrive by other channels, such as committed
  `issues.jsonl` from cloud sessions (`beads` skill, `references/usage.md`
  §19).

Also check for uncommitted clone-local state: dirty ignored tables block
migration with no loss-free recovery (upstream #5816).

### 5. Rehearse on faithful copies with the exact binary

Pin the target release. Download the asset, check it against the published
`checksums.txt`, and use that same file for the rehearsal and the real run.
Never install from a moving `main` script.

Rehearse on copies of every database, with production-like conditions,
because the gate behaves differently with and without a remote. Point each
copy's Dolt remote at a scratch `file://` remote seeded from the copy, never
at the real remote. Confirm with `bd where` that the command targets the
copy before running anything. The rehearsal passes only if these match the
baseline:

- stats;
- a diff of issues exported before and after (issues, dependencies,
  comments, memories);
- `bd doctor`, where the storage mode supports it.

It must also show what the upgrade changes in tracked files: hooks and the
auto-exported `issues.jsonl`. Reproduce each project's hook wiring
(`core.hooksPath`) in the copy, or the rehearsal installs hooks somewhere else
and reports no change. In 2026-09-30 that is exactly what happened: the
rehearsal showed no hook diff, and production rewrote every tracked hook.

Compare meaning, not bytes. Treat every difference as unexplained until
traced to its cause, and check that the tool you are relying on actually
works in this storage mode.

*Evidence (checked 2026-09-30, 1.1.0 → 1.3.0):*

- Migrations re-keyed every comment and dependency ID, so exports differed
  byte-for-byte while content was identical.
- `bd doctor` prints "not yet supported in embedded mode" in both versions,
  so it cannot serve as a check there.
- One database's blocked count moved by two with identical dependency rows.
  The migration had left the derived `is_blocked` flag wrong for two
  issues. 1.3.0's own `bd recompute-blocked` corrected exactly those two back
  to the baseline, so it is now a required post-migration step.

### 6. Separate the point of no return, and put verification before it

On a machine with one clone per remote, migrating locally is reversible
(restore the `.beads` copy and the old binary). Pushing the migrated schema
is not. Run the new binary by explicit path, one database at a time:

1. Migrate one low-stakes database first, as a canary.
2. Verify it against its baseline before touching the next.
3. Push only after the database verifies.
4. Switch the shared binary on `PATH` last, and remove or upgrade every other
   `bd` on `PATH`.

If anything is unexpected, stop. Already-migrated databases that have not
been pushed can still be restored.

### 7. Prefer fail-closed states and upstream's own gates

Never force past a gate (`--force`, `BD_ALLOW_REMOTE_MIGRATE`, a disabled
smart gate) to get unstuck. The gates exist because the forced path corrupts
data. When a gate stops the run, read its guidance and bring the decision to
the owner. A stale binary refusing a migrated store is the safe failure;
silently migrating is the unsafe one.

### 8. Decide whether to upgrade at all, and to which release

Upgrade for a present requirement, not because a release exists. Before
choosing a target:

- read the release notes and open issues about migration, gates and
  bootstrap;
- check whether a patch release with relevant fixes is close, and compare
  the risk of waiting with the risk of going now.

*Example (2026-09-30):* 1.3.0 lacks the data-behind gate fix (#6575), which
ships in the 1.3.1 release candidates.

### 9. Changes to other repositories are part of the upgrade

`bd hooks install` rewrites hook files, and a new export format can rewrite
the tracked `issues.jsonl`. Both are tracked in each project, so the upgrade
produces a diff in every project. Plan per-project commits with the owner,
alongside those projects' own in-flight work. Expect new untracked files too. 1.3.0 creates a permanent
`<root>/.beads.gate.lock` that must be gitignored (`*.gate.lock*`) and never
deleted (checked 2026-09-30). Surface pre-existing anomalies
(for example a project whose active hooks live in `.git/hooks` while a stale tracked copy sits unused) rather than silently
fixing them.

## Keeping this document current

After each upgrade, add what surprised you as a principle or as evidence
under an existing one. Machine-specific inventories (project paths, clone
lists) belong in a gitignored `*.local.*` file or `scratchpad/`, never here.
This repository is public.

## Decoupled `bd 1.3.0` → `1.4.x` (`v66` → `v74`) cutover runbook (2026-12-18)

Status: **Prepared and backed by retained `0I` rehearsal evidence; zero live `bd 1.4.x` migration is executed in COS Phase `C3.3`.**
Retained evidence: `docs/workstreams/cos/bd14-rehearsal-evidence.md` (verified by `tests/cos/test_bd14_evidence_integrity.py`).

Because `bd 1.4.0` advances the Dolt schema from `v66` to `v74` (one-way across clones and remotes), this upgrade is strictly decoupled from COS distribution (`C3.1`), `<cos-home>` cutover (`C3.2`), and repository enrollment (`C3.3`). Execute it only during its own explicitly owner-authorized maintenance window:

### 1. Preflight & pinned binary verification

1. Enumerate every local `.beads/` directory, its storage mode, `bd where` target, Dolt remote (`bd dolt remote list`), and worktree vs main-clone relationship (Principle 1). Group repositories by shared Dolt remote (**connected-remote groups**).
2. Confirm every `bd` binary on `PATH` (`which -a bd`), verify the baseline `1.3.0` binary SHA-256 (`fb387d28410390eb9f0ef81f242a0c789c632f0024f58fe6a8b02d3f06ea20ef` for `1.3.0` `f45b249ce`), and confirm no active `bd` processes are running.
3. Download the pinned target `1.4.x` release archive and verify its SHA-256 against upstream `checksums.txt` before touching any workspace (`beads_1.4.0_linux_amd64.tar.gz` rehearsed at `aa15ed0645ad56ccccfb152d636c88877a3b8715c5c0c4a517da72dab0b81c5d`, binary `f4c1bb234927f58cb591fe581f27187999fad378a7dca11f114cb27ded5c6d06`). Keep the new binary at an explicit non-`PATH` location until all databases are migrated and verified.

### 2. Connected-remote-group coordination & COS Beads Hub pause

1. Pause **all** agent sessions (local and cloud), Git hooks, scheduled jobs, and the **COS Beads Hub refresh job** (plus any `bead-mirror.py` syncs) before migrating any store. Confirm the Hub lock is idle so no read-only export races a schema migration.
2. For every connected-remote group, converge all clones on `bd 1.3.0` first: pull, push, absorb any committed `issues.jsonl` changes from cloud sessions, and confirm a second pull yields zero new commits (Principle 4).
3. Capture two `1.3.0` backups per database before any `1.4.x` invocation:
   - Full `.beads/` directory copy (reversible Dolt + config rollback).
   - `bd export --all` JSONL + `bd stats --json` baseline (semantic parity audit).

### 3. Canary migration, canonical parity & `recompute-blocked`

1. Migrate one low-stakes canary database first using the explicit non-`PATH` `1.4.x` binary. Do **not** push to the Dolt remote yet.
2. Run `bd recompute-blocked` with the `1.4.x` binary and compare canonical post-migration `bd export --all` rows against the pre-migration `1.3.0` export (excluding only known non-semantic volatile keys documented in `docs/workstreams/cos/bd14-rehearsal-evidence.md`: row `comment_count`, `compaction_level`, `dependency_count`, `dependent_count`, `updated_at`; dependency `created_at`; comment `created_at`, `id`). Verify custom statuses (`review:wip`) and dependency/comment records survive intact.
3. Confirm `bd 1.3.0` fails closed on the migrated `v74` store (expected safe refusal) and verify whether `bd hooks install` or `issues.jsonl` format changes produce tracked Git diffs (Principle 9).
4. Push the canary's Dolt remote only after parity passes, then proceed one connected-remote group at a time. Never use `--force` or `BD_ALLOW_REMOTE_MIGRATE` to bypass a gate (Principle 7).

### 4. Switch `PATH`, resume COS Hub & rollback

1. Only after every local database and connected-remote group passes parity and pushes cleanly, swap `bd` on `PATH` (updating or removing every secondary `bd` installation) and resume the COS Beads Hub refresh job.
2. Verify COS Hub staged import parity (`bd export` → Hub import; never `bd repo`, which `0I` confirmed writes machine-local absolute paths into tracked `config.yaml`) and confirm zero-spawn portfolio digests render cleanly.
3. **Rollback (before Dolt remote push):** Stop all `bd` activity, restore the pre-migration `.beads/` backup directory for any unpushed database, keep `bd 1.3.0` active on `PATH`, and verify canonical export parity against the pre-migration `1.3.0` JSONL baseline (verified in `docs/workstreams/cos/bd14-rehearsal-evidence.md`). Once a `v74` migration is pushed to a shared Dolt remote, rollback is no longer local — all sibling clones must upgrade to `1.4.x`.
