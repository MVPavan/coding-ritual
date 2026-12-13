# Updating from our own failure

1. Record the failure before changing anything: the task, what the agent did,
   and what it should have done.
2. Find the owning skill by its coordinate (`placing.md`). Fix it there, not in a
   neighbour.
3. Pick the form that fixes the failure: `authoring-for-agents`, "Choose the
   surface", the paragraph "Fix a repeated mistake at the highest level that
   works".
4. Re-run the task, or a fresh-context test of it, and keep both results as
   the `update` event's evidence.
5. Update the skill's traits in `harness_lifecycle/registry/traits/ours.yaml` and
   refresh its `tree_hash` with `uv run python harness_lifecycle/registry/registry.py hash`.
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
