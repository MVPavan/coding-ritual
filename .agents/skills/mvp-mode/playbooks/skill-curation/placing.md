# Placing a unit

Every unit (skill, principle or playbook) has one primary coordinate:
domain · stage · sub-stage. Stages and sub-stages are defined in
`harness_lifecycle/adlc/GUIDE.md` §1; its mapping rules (§1, "Mapping skills
onto the lifecycle") decide placement. In
`harness_lifecycle/registry/skills.yaml` a skill is keyed by its folder name, a
principle `principle-<name>` and a playbook `playbook-<name>`.

1. Name the artifact the unit produces. The sub-stage that owns that
   artifact is the primary home. A unit that serves every stage belongs to X
   Crosscutting or U Utilities.
2. Check the definition and the boundary table in `harness_lifecycle/adlc/GUIDE.md` §1. A
   placement that needs a boundary exception is wrong.
3. Add at most two secondary tags, only for real spans.
4. Find the nearest existing alternative:
   - run `registry.py overlap <unit>` once the unit holds traits;
   - list the units of the same kind already in that sub-stage, in every domain
     (`harness_lifecycle/registry/INDEX.md`);
   - for a playbook, check `harness_lifecycle/registry/STEPS.md` §Recurrence for
     the same own action in two playbooks (a skill candidate, unit-kinds St4).

   Two active units of one kind in one sub-stage, in any domain, each state a
   `boundary` naming the nearest peer and the difference, or they are merge
   candidates (`skill-review.md`).
5. During `skill-curation.md` Step 4 (Building), write the placement and
   boundary in `harness_lifecycle/registry/skills.yaml`. What a skill does and
   when it fires is its `SKILL.md` description; a principle's or playbook's
   purpose is its router line. Then list its traits in
   `harness_lifecycle/registry/traits/ours.yaml` by the procedure in
   `upstream-review.md` step 2 (extract blind, then map): a skill's with its
   folder's `tree_hash` via `registry.py hash`, a playbook's as its
   `doc:<path>` entry. Leave `registry.py build` and `check` to
   `skill-curation.md` Step 5.
6. When `skill-curation.md` Step 5 records the `add` (before `registry.py build`
   and `registry.py check`), include the nearest existing alternative from step
   4 in its `evidence` as a repository `path:line` outside the new unit;
   `record` and `check` refuse an `add` dated 2026-12-11 or later without one.
