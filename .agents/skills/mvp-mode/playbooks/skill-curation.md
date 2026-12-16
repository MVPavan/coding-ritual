# Skill curation

For adding, placing, reviewing for a merge, split or retirement, comparing,
updating or retiring a unit of this repository, reviewing an upstream harness
release, or maintaining `mvp-plugin` scripts and hooks. Evaluating one
capability or an ad-hoc external URL with no ruling wanted is
`harness-evaluate` alone, not this playbook. A change to a skill's wording that
changes no trait, placement or trigger is `authoring-for-agents` with the checks
in `.repo-context/verification.md` (and `registry.py hash` + `registry.py build`
for the hash entries), not this playbook; a critique of one skill's text is
`review`.

The registry (`harness_lifecycle/registry/README.md`) holds the records and the
tool; this file holds the method. Writing a skill's text follows the
`authoring-for-agents` skill. Commands run as
`uv run python harness_lifecycle/registry/registry.py <cmd>` and
`uv run python .claude/scripts/skill-catalog.py --check`; root hook sync
between `.claude/hooks/` and `.codex/hooks/` is
`uv run python .claude/scripts/sync-codex.py --write`, then `--check`
(Antigravity hooks live in `.agents/hooks.json` and `.agents/hooks/ag-hook.py`).

## 1. Roles

| Role | Does | Never |
|---|---|---|
| Owner | Decides every ruling, approves commits, merges, pushes and publishes | — |
| Author | Gathers evidence, drafts rulings and edits, runs the checks | Approves its own work |
| Critic | Reviews the author's evidence or edit from a separate context | Edits during review |

The owner picks which agent or model fills the author and critic roles.

## 2. One path for every change

| Step | What happens | Output |
|---|---|---|
| 1. Intake | A bead: `spike` for an upstream review, `bug` for an observed failure, `feature` for a new capability (or an explicit owner ruling when untracked) | The bead or ruling |
| 2. Evidence | The method for the operation (its reference in the table below; read only the references the applicable branches need, such as `placing.md` then `candidate-evaluation.md` for an upstream or external source) | A review or sealed report in `harness_lifecycle/registry/reviews/`, or the observed failure |
| 3. Ruling | The owner decides. Record `reject`, `defer`, `out-of-scope` or a pending trait `adopt` (`pending: <bead>`) in an open round now (`registry.py record`). Leave skill/playbook `add`, `update`, `merge`, `retire` and completing `adopt` events for step 5 once the edited files exist so `record` computes live hashes cleanly. Keep the round **unsealed** until step 5's critic passes | Owner authorization and any pre-build ledger events |
| 4. Building | Use a git worktree on its own branch when running unattended or when isolation is needed; attended workshop edits may build on the active working branch. Edit the unit, its `harness_lifecycle/registry/skills.yaml` entry when placement or boundary change, and its `harness_lifecycle/registry/traits/ours.yaml` entry (refresh `tree_hash` with `registry.py hash`; a playbook's `doc:<its path>` entry holds its traits and steps and no `tree_hash`, and its file never opens with a `---` block), regenerate catalog/sidecars with `skill-catalog.py --write` when skill metadata changes. Rewrite every borrowed idea in our words by `authoring-for-agents`; never paste upstream text. Writing ideas from a reference harness go into its `writing-principles.md`, never into `harness_lifecycle/prompting-guides/GUIDE.md` | A diff |
| 5. Verify and record | Run the behaviour checks (`authoring-for-agents`, `skill-catalog.py --check`, `sync-codex.py --check` when hooks changed). Record any post-build `add`, `update`, `merge`, `retire` or completing `adopt` (`--supersedes <pending id>`) event in the open round, then run `registry.py build` and `registry.py check`. Pass the router's cross-family review gate (this playbook's critic). Only **after the critic passes**, seal the round (`registry.py round seal <id>`) and re-run `registry.py check` | Recorded results and sealed round |
| 6. Delivery | Commits through `land`, then merge (when on a branch), then `sync-codex.py --check` (or `--write` then `--check` when hooks changed), then suggest `/harness-publish` to the owner when shipped units or hooks changed. Without approval for commits, invoke `land` for its commit plan and give it in Awaiting the owner | A committed change, or the commit plan |

A `reject`, `defer` or `out-of-scope` is recorded in step 3 when the owner rules.
An adoption takes the branch for its kind:

- **Trait adopt** (an upstream skill, ruled trait by trait): the owner's
  ruling; its `adopt` recorded pending (`pending: <bead>`, registry README
  §5b) in step 3, which authorizes step 4; build, then behaviour checks in step
  5; then the completing `adopt` (`record --supersedes <pending id>`) in the
  same change as the edit; then `registry.py build` and `check` (which fail
  while the target lists the trait without the completing event), critic review,
  and round seal.
- **Whole-capability `adopt` or `adopt-merged`** (a capability taken whole,
  or merged into one of ours, with one event): the owner's ruling in step 3,
  which authorizes step 4; build and behaviour checks; then the one event in step
  5 once the adopted state exists; then `registry.py build`, `check`, critic
  review, and round seal. No pending event: the registry allows `pending` only
  on a trait adopt.

Delivery runs one part at a time, each only with the owner's approval for
this change: the commits, the merge, a push, the publish. One approval does
not cover the next, and an instruction not to commit stands.

| Operation | Starts from | Method | Records |
|---|---|---|---|
| Place | a new or moved skill | `skill-curation/placing.md` | the skill's `skills.yaml` entry |
| Add | a new need; check overlap first (`skill-curation/placing.md`) | `skill-curation/placing.md`, then `skill-curation/candidate-evaluation.md` for any upstream or external source | `add` (citing nearest alternative `path:line`); a `skills.yaml` entry |
| Update | our own failure, lesson, or adopter-returned reproducer | `skill-curation/failure-update.md` (plus `skill-curation/plugin-maintenance.md` for plugin-only defects) | `update`, with the failure/reproducer as evidence (plugin-only defects record verification in `reproducer.yaml` + `CHANGELOG.md`) |
| Upgrade from upstream | a reference release | `skill-curation/upstream-review.md` | one ruling per changed or new trait, citing a sealed report |
| Compare | two or more skills that may overlap | `skill-curation/skill-review.md` | the skill review; then rulings |
| Merge or split | overlap, or a skill grown too big | `skill-curation/skill-review.md` | `merge` or `split` (citing the skill review); references fixed in the same change |
| Retire | unused or merged | — | `retire`; remove the folder, drop any `repo-owned` line, and for shipped skills note the breaking removal and replacement in `mvp-plugin/CHANGELOG.md` with a `major` bump at the next publish (Model B tombstones/orphan retire handle adopted repos without a stub release) |
| Maintain plugin | direct edits to `mvp-plugin` scripts, hooks or tests | `skill-curation/plugin-maintenance.md` | separate `mvp-harness` commit + `[Unreleased]` line in `mvp-plugin/CHANGELOG.md` |

### Plugin-only branch (`Maintain plugin`)

When a change touches only `mvp-harness/plugins/mvp-plugin/` scripts, hooks,
tests or plugin-owned skills — optionally alongside an adopter reproducer under
`harness_lifecycle/reproducers/<id>/` — and changes no registered root skill,
playbook or `doc:` holder, run Steps 1 (intake), 2 (`skill-curation/plugin-maintenance.md`,
plus `skill-curation/failure-update.md` steps 1–4 when driven by an adopter
reproducer), 4 (edit + `[Unreleased]` line in `mvp-plugin/CHANGELOG.md`), 5
(applicable plugin/hook test suites, `run_reproducers.py` / `acceptance.sh`, and
cross-family critic review), 6 (`land` in `mvp-harness`, optional pointer bump
in `coding-ritual`, push only on approval) and 7 (closeout). Explicitly skip
Step 3 ledger events, `traits/ours.yaml`, `registry.py build`/`check` and round
sealing unless a registered root unit also changed.

## 3. Close out

Step 7, on every exit, done or stopped: when tracked by a bead, note the bead
with the evidence reached and a resume line, or close it with the evidence when
done (when untracked, state the owner ruling instead); name the ledger state
(rulings recorded, round sealed or open, adoptions still pending, or none — or
`not applicable (plugin-only)`); and confirm nothing was built without the
owner's ruling, recorded first except for whole-capability adoptions,
post-build hashes and plugin-only maintenance, reporting anything that was.

## Reply

- **Done**, for a registered-unit change, only when its rulings are recorded,
  its skill, `skills.yaml` entry and trait list agree (`build` regenerates the
  record), the round is sealed, `registry.py check` and `skill-catalog.py --check`
  pass, step 5's review gate is closed, and the owner has approved the
  commit/merge; or, for a plugin-only change, when its applicable plugin/hook
  test suites and `CHANGELOG.md` `[Unreleased]` entry are verified, step 5's
  review gate is closed, and the owner has approved the commit. Report the
  commit, any rulings recorded, each check with its result, and the review
  verdict.
- **Recommendation only, or declined:** the evidence (the review or sealed
  report), the recommendation, any ruling recorded (`reject`, `defer`,
  `out-of-scope`), and that nothing was built.
- **Awaiting the owner:** the evidence, the drafted rulings or edit, which
  ruling or approval is needed (a ruling, the commits, the merge, a push, the
  publish), `land`'s commit plan when the commits await approval, and that
  nothing waiting on it was done.
- **Verification incomplete:** the change, each check run with its result,
  which check or critic finding did not pass or could not run and why, and
  what is still needed to call it done. Nothing is merged.

Every reply also gives the closeout's bead (or untracked ruling) and ledger state.
