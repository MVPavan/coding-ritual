# Updating from our own failure

1. Record the failure before changing anything: the task, what the agent did,
   and what it should have done.
   When the failure comes from an adopted repository, accept its human-reviewed
   reproducer (produced with `doctor.sh --reproducer`, never auto-exported),
   place it at `harness_lifecycle/reproducers/<id>/reproducer.yaml` (plus an
   executable `check.sh` when `kind: deterministic`), and validate schema and
   sanitization without running outstanding checks:
   `uv run python harness_lifecycle/reproducers/run_reproducers.py --reproducers harness_lifecycle/reproducers --validate-only`.
   Before the fix, running with `--plugin` is expected to fail with exit 1 for
   `kind: deterministic` reproducers; for `kind: behavioral` reproducers,
   `run_reproducers.py` emits `WARN  manual-verify` (exit 0) and pre-fix
   reproduction is recorded as fresh-context evidence.
2. Route to the owning layer:
   - **Registered skill, principle, or playbook (ledger-capable):** find the
     owning unit by its coordinate (`placing.md`), fix it there (not in a
     neighbour), and complete Steps 3–5 below.
   - **Non-playbook root document (`AGENTS.md`, `.repo-context/*.md`):** fix it
     at that document; the registry refuses ledger `update` events on
     non-playbook `doc:` subjects (`harness_lifecycle/registry/README.md` §4b),
     so record the rationale in the commit and (when applicable) `reproducer.yaml`
     `resolved_in`. When the document is registered in `traits/ours.yaml`,
     always refresh its `tree_hash` with
     `uv run python harness_lifecycle/registry/registry.py hash`, and edit its
     trait list only if its traits changed.
   - **Plugin-only script, hook, installer, or doctor defect (no registered root
     unit changed, even when `harness_lifecycle/reproducers/<id>/` is updated):**
     follow `skill-curation/plugin-maintenance.md` for the edit, test suites,
     and `mvp-plugin/CHANGELOG.md` `[Unreleased]` entry, then complete Step 4
     below and skip Step 5 (exempt from `traits/ours.yaml` and ledger events).
3. Pick the form that fixes the failure: `authoring-for-agents`, "Choose the
   surface", the paragraph "Fix a repeated mistake at the highest level that
   works".
4. Re-run the task, or a fresh-context test of it, and keep both results as
   verification evidence. For an adopter reproducer under
   `harness_lifecycle/reproducers/<id>/`, rerun it against the candidate package
   (deterministic reproducers via `run_reproducers.py` / `acceptance.sh`,
   behavioral reproducers via fresh-context verification), record its path as
   evidence (on the `update` event for registered skills/principles/playbooks,
   or in `resolved_in` and the commit / `CHANGELOG.md` for plugin-only or
   non-playbook root `doc:` fixes), and set `status: resolved` with
   `resolved_in` only after the fix passes.
5. For registered skills, principles, and playbooks (skip for plugin-only fixes;
   for registered non-playbook root `doc:` holders always refresh `tree_hash`
   via `registry.py hash` and edit the `traits/ours.yaml` trait list only when
   traits change, with no ledger `update` event): update the unit's traits in
   `harness_lifecycle/registry/traits/ours.yaml` and refresh its `tree_hash`
   with `uv run python harness_lifecycle/registry/registry.py hash`.
   Before naming a new trait, check existing definitions (T6 in
   `.repo-context/unit-kinds.md`), then run
   `uv run python harness_lifecycle/registry/registry.py overlap <unit>`: it lists the
   unit's traits other units hold, its cross-unit `distinct_from` neighbours
   and its `.repo-context` co-holders. Act on any overlap it shows before
   recording.
   If the fix drops a trait we adopted from upstream, the `update` event
   lists that upstream trait in `withdraws`; an upstream ruling never removes
   it for us. A playbook's trait list is in its own `traits/ours.yaml` entry
   (`doc:<its path>`, with its steps, no `tree_hash`), and
   `record` stores its hash on an `update` of `doc:<its path>`
   (`harness_lifecycle/registry/README.md` §4b).
