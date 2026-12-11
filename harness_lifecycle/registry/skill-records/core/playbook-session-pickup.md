---
skill: playbook-session-pickup
domain: core
stage: X
substage: Continuity
secondary: []
family:
aliases: []
status: active
---
# playbook-session-pickup

a request to resume work a prior session or agent left, where this conversation does not hold its state ("where were we", "pick up cr-abc"); a "continue" that it does hold just goes on, and a settled plan to run is implement.

**Boundary:** Resumes work a prior session or agent left when this conversation does not hold its state; leaving such state is pause-safely, and a settled plan to run is implement.

<!-- registry:generated traits -->
- `pickup-read-only-gate`: End a resume request at a named resume point, changing nothing, tracker included, and treating a note as a claim that authorizes nothing.
- `locate-prior-trail`: Find a prior run's trail from what the request names, a tracker search covering paused work, resume files, then what they point at and Git, taking a search hit only when something ties it to this work, never searching across projects, and reconciling the selected work's tracker trail with its resume file, newest first, naming any conflict.
- `verify-inherited-state`: Check the state a trail claims by reading first, with one branch in Git and one outside it with its limit stated, stop before running anything on a contradiction, and only then rerun a relied-on check, one that may write only in a disposable copy or else reported unavailable.
- `skip-needs-proof`: Count a step a note calls finished as done only after opening its supporting artifact and confirming it supports the claim and applies to the current contents; otherwise redo the step or stop.
- `resume-point-named`: Compare what was planned with what exists, name the first thing left, and list a running playbook's steps as proved done, open or to redo.
- `pickup-verdict`: Pick one verdict for the resumed work (carry on, finished, uphold or reverse a conclusion, look into a failed run) and name the unit that takes it, as a selection and not a call.
- `resumed-run-handover`: Tell the run taking resumed work on how to list its steps: a proved step as a skip with evidence, an open call invoked again whole, a gate held as new, and that it owns the work's checkpoint file.
- `read-only-closeout`: On every exit of a read-only run, confirm against the starting state, by a checksum for a path already dirty, that nothing changed but an explicitly requested reply artifact, and name the scratch files kept.
<!-- /registry:generated traits -->

<!-- registry:generated lineage -->
- **cursor_plugins:playbook:pstack/skills/poteto-mode/playbooks/session-pickup** `pstack/skills/poteto-mode/playbooks/session-pickup.md` @ 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe
  - merged from: reference_harnesses/cursor_plugins/pstack/skills/poteto-mode/playbooks/session-pickup.md
  - modified: The trail is reused but not authoritative: consequential claims are checked before anything relies on them, and that check moves before the resume point (report 4.3).
  - modified: Our trail is Beads notes, checkpoint files, what they point at and Git, with a Git branch and a no-Git branch.
  - modified: A skip needs its supporting artifact opened and shown to apply to the current contents; otherwise the step is redone or the run stops.
  - modified: A note authorizes nothing. The run writes nothing, tracker included, and hands on by selection, not a call.
  - dropped: Cursor transcripts and cloud-agent URLs. revisit_when: an attended, workspace-scoped event record is verified.
  - dropped: Per-subagent reasoning level and speed: the router's delegation rule and the roster hold it. revisit_when: delegation's roster gains those fields.
<!-- /registry:generated lineage -->

<!-- registry:generated history -->
- `2026-12-11` **update** (2026-12-11-adlc-placement:019): Placed as playbook-session-pickup at core · X · Continuity (ADLC change 1): its outcome is a resumed session from left state: X · Continuity. Its `trigger` is …
- `2026-12-08` **update** (2026-12-08-playbook-metadata:016): Owner ruling 2026-12-08 (bead cr-r2pa.3.25): the playbook's metadata (trigger, traits, steps, with its comments) moved unchanged from the file's leading block …
- `2026-11-27` **update** (2026-11-27-prose-pass:015): Prose revision pass (bead cr-r2pa.3.4; owner ruling 2026-11-27 approving the ruling sheet as recommended). Wording, exits, conditions and routing lines revised…
- `2026-11-06` **update** (2026-11-06-renames:022): Owner ruling D of 2026-11-05 (scratchpad/mvp-stack/13/owner-rulings-2026-11-05.md), plan 14a U1. Prose names implement in place of execution; steps diff: no st…
- `2026-11-02` **update** (2026-11-02-pilot-3:008): Final critic, steps unchanged in number and order. Step 2 reads first and stops before any check runs; a check that may write runs only in a disposable copy or…
- `2026-11-02` **adopt-merged** (2026-11-02-pilot-3:005): Map 2.21 and report 4.3: one pickup procedure over the existing owners, none of which changes. The session-trail contract of map row 13 is the two playbooks' o…
- `2026-11-02` **add** (2026-11-02-pilot-3:004): New playbook, pilot 3. Steps: (1) own search for the trail, delegation's explorer role when the router's rule sends a long trail to a subagent; (2) own check o…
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
