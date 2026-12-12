# Implement: the stage contractor and child workflows

Repo-owned: this repository's `workflow_interpreter` engine. Read at the Implement
playbook's step 6 (Phase loop) when a phase runs here, and at its step 7 for
parallel independent graphs. When the `workflow_interpreter` command is not
importable, there is no contractor: use the playbook's own steps and skip this
file (`skip: no contractor`).

## Phase loop with the contractor

These steps replace the Phase loop's steps 3 and 4; its steps 1 and 2 run first.
Inside this section, "step N" names these numbered steps.

3. Select a ready direct child from `bd ready --parent <epic> --json`, keeping
   only beads whose `parent` is the epic (the query returns every descendant).
   Match deep-phase `Stage:` plan tasks to stage IDs and dependency order first;
   correct missing or unmatched mappings. A stage with unit beads (any children,
   open or closed: `bd list --parent <stage> --all --json`) takes step 4; any
   other takes step 5. With no ready stage, go to step 7 if all stages are
   closed; otherwise report the blockers.
4. **Stage with unit beads:** never call the contractor for it. First read its
   trace, read-only: step 5's command with `--trace`. Proceed only on `state`
   `result` with `relation` and `relation_error` null. `blocked`, `refused` or
   unreadable output stops or enters step 6's recovery; an empty `blocking_ids`
   does not clear `blocked` (an unfinished admitted sibling blocks with an empty
   list). A non-null `relation` means the contractor already admitted this stage:
   run none of its units by hand; stop and report the recovery case. Otherwise
   release the phase claim with a resume note, run the stage through the Task loop
   (its child rule drains the units), verify the stage's aggregate acceptance and
   close it. Render through `tracker` where authorized and refresh the Beads
   export: every write comes before the handoff. Then hand off: check that the
   invocation's authority covers this handoff commit and stop with the handoff
   below if it does not; invoke `land`
   (commit authority checked by `land`, `land/SKILL.md:49`) for the stage's
   verified owned changes and tracked bookkeeping
   (the Beads export and rendered tracking too) and return to step 3, confirming
   `git status` is clean immediately before the next contractor call; without it,
   preserve the work and stop with a precise handoff (stage, files, checks, the
   commit due), never stashing, discarding or reporting it as a contractor result.
   The contractor refuses a checkout with any dirt beyond its own stage's
   `.wf/export/<stage>.jsonl` and `.wf/repo-id` (`refused`, "coordinator checkout
   is not clean"); on resume, uncommitted work of a closed coordinator stage is
   that handoff, still owed, in the same order.
5. Call the contractor. Immediately before each call `git status` must be clean.
   If coordinator writes since the last handoff left it dirty (the claim's Beads
   export, a plan from `to-plan`, corrected mappings, a newly minted
   `.wf/repo-id`), hand them off first in step 4's order: render where
   authorized and refresh the export, then `land` them by path (generated
   bookkeeping takes the router's bookkeeping handoff; any non-bookkeeping edit
   clears the router's review gate first). Without commit
   authority, preserve the work and stop with step 4's handoff. Before the call,
   check that the invocation's authority covers the contractor landing this
   stage; stop with step 4's handoff if it does not. Then check that the router's
   review gate can hold inside the contractor: the configured graph's role
   bindings put its review role in a model family other than the implementer's,
   or the owner has accepted a same-family review (`delegation`'s Roster). If
   neither holds, do not call the contractor: stop with the stage open and report
   the binding that fails.
   `uv run python -m workflow_interpreter.foreman --config <foreman-config.toml> contract <epic_id> <stage_id>`.
   The contractor claims atomically and owns execution through closure; do not
   claim or close the stage separately.
6. Read the contractor's one JSON result. `phase-exhausted` means proceed to
   the close gate; `blocked` names work to clear or bypass with another ready
   stage; `result` means the stage landed and closed; hand off before the next
   stage in step 4's order. Render through `tracker` where authorized and refresh
   the Beads export, then invoke `land` under the router's generated-bookkeeping
   handoff for the bookkeeping (the rendered
   tracking, the Beads export, this stage's `.wf/export/<stage>.jsonl` and a newly
   minted `.wf/repo-id` still owed, staged by path) and return to step 3,
   confirming `git status` is clean immediately before the next contractor call.
   Landing leaves that export in the checkout, so the commit is due even with
   nothing rendered. Without commit authority, preserve the work and stop with
   step 4's handoff. On resume, a closed contractor stage's uncommitted
   bookkeeping is that handoff, still owed, in the same order. `refused` (exit 2)
   names an invalid request: fix its reason before retrying; exit 1 is a crash to report. Use
   `--trace` for read-only evidence, and `--retry` only to mint an eligible new
   attempt. Never edit generated tracking by hand.
7. **Close:** reclaim the phase if step 4 released it, run the roadmap exit
   criterion, then close by `tracker`'s close gate with its evidence.

## Child workflows

The `docs/usage/` documents named here are this project's; read them when present.

For parallel independent graphs, the orchestrator chooses inputs, models and
an admitted coordination owner; the foreman makes one declared decision per
tick, the inspector contains activations, and the crew runs its vendor CLI.
Follow `docs/usage/children.md` for bounded `admit`,
`drive`, `status` and `collect`. Collection is evidence, not stage closure.
Select receipts with `integration prepare`, then use the contractor's `contract`
command for combined review, checks and landing (`docs/usage/contractor.md`).
Replace a changed graph/model through trusted `children replace`; ordinary
decisions retain admitted pins and human gates. Do not invent child dependencies
or automatic result binding.
