---
skill: playbook-pause-safely
domain: core
stage: X
substage: Continuity
secondary: []
family:
aliases: []
status: active
---
# playbook-pause-safely

an explicit request to stop now so a later session can resume ("stop for today", "save this for later"); "keep going" is no pause, finished work to commit is land, and an idea to keep is a deferred bead.

**Boundary:** Stops work now and leaves state a later session can resume; resuming that state is session-pickup.

<!-- registry:generated traits -->
- `explicit-pause-only`: Pause only on an explicit request to stop so a later session can resume, never on a request to keep going or on compaction alone.
- `no-irreversible-pause`: Take no irreversible action in order to pause (push, pull request, merge, amend, rewrite, destroyed work) and gain no authority from being asked to pause.
- `safe-boundary-stop`: Finish or back out of the atomic step, begin nothing else, cancel or wait for this run's children, stop or name its jobs, and name what is not this run's to stop.
- `running-playbook-exit`: When pausing inside a playbook, run its closeout whole and use its stopped reply where one truthfully fits; otherwise state the step reached, mark proof not reached rather than failed, and give the closeout's result.
- `authorized-wip-commit`: At a pause, make one wip commit naming this run's explicit paths, so a path someone else staged stays staged and a file also holding another's edit stays out, only under the owner's own words covering commits on this work, never where a gate or frozen tree bars it, never past a refused hook, and never amended unasked.
- `resume-note-tree-state`: Leave a note off-context holding the work's identity, the time and where it sits, every uncommitted path with its expected state (present or deleted) and what its edits claim, what was verified by which command, each finished step with its supporting artifact, and the first action on resume.
- `checkpoint-by-work-identity`: Key a machine-local or no-tracker resume file by the work's durable identity as one safe filename component, never its branch, in the Git common directory or outside Git in the working folder, a later pause of the same work replacing only its own file after reading that the file is this work's.
- `frozen-tree-checkpoint`: When a stop has frozen the tree, write only the checkpoint file outside it, leaving tracker writes and export pending and saying so with the reason.
- `pause-closeout`: On every exit of a pause, confirm no child of this run is running, or on the Not safe exit that a note names one left unresolved, and, where a note was written, read it back and confirm the tree, HEAD and each path's expected state match it, naming any difference; otherwise say no note was needed.
<!-- /registry:generated traits -->

<!-- registry:generated lineage -->
- **cursor_plugins:playbook:pstack/skills/poteto-mode/playbooks/pause-safely** `pstack/skills/poteto-mode/playbooks/pause-safely.md` @ 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe
  - merged from: reference_harnesses/cursor_plugins/pstack/skills/poteto-mode/playbooks/pause-safely.md
  - modified: No wip commit without the owner's own words covering commits on this work; the note records the uncommitted state (ruling 15). A playbook gate that commits nothing, and a frozen tree, bar it even with authority.
  - modified: The note lives on the bead, or in a checkpoint file keyed by the work's identity, in the Git common directory or outside Git in the working folder.
  - modified: After a refusal or partial undo the tree is frozen, tracker export included: only the checkpoint file is written, and the bead writes stay pending and named.
  - modified: Pausing inside a playbook runs its closeout whole; where its contract names no fitting stopped reply, Pause states the step reached and marks proof not reached (logged, B5).
  - modified: Each finished step is noted with the artifact that supports it, for Session pickup to check.
  - dropped: The unconditional wip commit. revisit_when: the owner grants standing commit authority (report decision 13).
  - dropped: The temporary-folder resume file and the compaction trigger: a vendor mechanism, and compaction alone starts no new run. revisit_when: cr-r2pa.2.12 shows state lost across compactions, or every vendor we ship on gives a pre-compaction signal.
<!-- /registry:generated lineage -->

<!-- registry:generated history -->
- `2026-12-12` **update** (2026-12-12-remove-workflow-interpreter:003): Bead cr-0cr1 (2026-12-12): follow implement renumbering, its closeout is now step 9 (was step 10). steps diff: no step changes.
- `2026-12-12` **update** (2026-12-12-review-gate-trivial-decouple:003): Owner ruling (cr-r2pa.3.37, 2026-12-12): align with the router review gate exemption instead of exempting trivial work. steps diff: calls pause-safely#3: skill…
- `2026-12-11` **update** (2026-12-11-adlc-placement:014): Placed as playbook-pause-safely at core · X · Continuity (ADLC change 1): its outcome is saved state a later session can resume: X · Continuity. Its `trigger` …
- `2026-12-10` **update** (2026-12-10-review-gate-wiring-r3:001): cr-r2pa.3.38 round 3 (scratchpad/council/traits-evals/round2/recheck-sol-r2.md): normal land also covers work the review gate exempts as trivial; only work wit…
- `2026-12-10` **update** (2026-12-10-review-gate-wiring-r2:001): cr-r2pa.3.38 recheck Unit 3 finding 1: a request to commit and stop lands only work whose owning playbook's review gate has closed; work with that gate open st…
- `2026-12-08` **update** (2026-12-08-playbook-metadata:011): Owner ruling 2026-12-08 (bead cr-r2pa.3.25): the playbook's metadata (trigger, traits, steps, with its comments) moved unchanged from the file's leading block …
- `2026-11-27` **update** (2026-11-27-prose-pass:011): Prose revision pass (bead cr-r2pa.3.4; owner ruling 2026-11-27 approving the ruling sheet as recommended). Wording, exits, conditions and routing lines revised…
- `2026-11-11` **update** (2026-11-11-implement-playbook:006): Owner ruling N4 of 2026-11-11 (scratchpad/mvp-stack/13/owner-rulings-2026-11-05.md:126), plan 40 U2 (scratchpad/mvp-stack/40/plan.md): with `implement` running…
- `2026-11-06` **update** (2026-11-06-renames:020): Owner ruling D of 2026-11-05 (scratchpad/mvp-stack/13/owner-rulings-2026-11-05.md), plan 14a U1. Prose names implement in place of execution; steps diff: no st…
- `2026-11-02` **update** (2026-11-02-pilot-3:009): Delta critic, steps unchanged in number and order. Two works can share a date and short name, so a matching identity line no longer proves a checkpoint is this…
- `2026-11-02` **update** (2026-11-02-pilot-3:007): Final critic, steps unchanged in number and order. The wip commit names its paths, so a path someone else staged stays staged and a file also holding another's…
- `2026-11-02` **adopt-merged** (2026-11-02-pilot-3:002): Map 2.22, ruling 15 and report 4.3: our stop around the Beads Pause rule, with no vendor mechanism.
- `2026-11-02` **add** (2026-11-02-pilot-3:001): New playbook, pilot 3. Steps: (1) own stop at the atomic step, children and jobs; (2) when a playbook is running, its closeout whole, with its stopped reply wh…
<!-- /registry:generated history -->

<!-- registry:generated reviews -->
None yet.
<!-- /registry:generated reviews -->

<!-- registry:generated sources -->
No adopted traits recorded.
<!-- /registry:generated sources -->

<!-- registry:generated declined -->
No declined traits recorded.
<!-- /registry:generated declined -->
