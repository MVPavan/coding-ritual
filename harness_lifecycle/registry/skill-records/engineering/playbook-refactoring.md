---
skill: playbook-refactoring
domain: engineering
stage: Building
substage: Implementation
secondary: [Architecture]
family:
aliases: []
status: active
---
# playbook-refactoring

a focused structure change that must keep behaviour unchanged, with no settled plan to execute, including a focused redesign of internals; changed behaviour is a feature; staged work across many modules goes to plan first, whether or not its units are settled.

**Boundary:** Changes structure while keeping behaviour unchanged, with no settled plan; changed behaviour is feature, a UI migration proven by image diff is visual-parity, and staged work across many modules goes to plan first.

<!-- registry:generated traits -->
- `structure-only-gate`: Keep a refactoring to structure, splitting out any bug or missing feature as its own request instead of folding it in.
- `behaviour-pin-gate`: Capture current behaviour in a check before moving structure, where a type check or lint does not count.
- `branch-deleting-reshape`: Name the structure the code lacks and accept a reshape only if it deletes branches or invalid states.
- `named-target-shape`: Before moving code, state the module layout, types and call graph as if built today.
- `pin-green-moves`: Move structure in small steps that each keep the behaviour check green.
- `rename-spot-check`: Read every rename against the real files, strings and prose included.
- `implement-against-sketch`: Build against the sketch as the contract, surfacing any departure and revising the sketch first when the code must diverge.
- `behaviour-equivalence-proof`: Prove behaviour unchanged on the real artifact, with an old-against-new output diff for a larger move.
- `reader-load-keep-or-revert`: Keep a finished restructuring only if reader load dropped, and otherwise revert it.
- `build-closeout`: On every exit of a build, remove temporary scaffolding, name what is unfinished in the tree and list the open decisions.
<!-- /registry:generated traits -->

<!-- registry:generated lineage -->
- **cursor_plugins:playbook:pstack/skills/poteto-mode/playbooks/refactoring** `pstack/skills/poteto-mode/playbooks/refactoring.md` @ 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe
  - merged from: reference_harnesses/cursor_plugins/pstack/skills/poteto-mode/playbooks/refactoring.md
  - modified: Subtraction and same-wave legacy removal are cited principles, not own actions; the second applies only under its own conditions (P6, T3).
  - modified: A focused redesign of internals that keeps the contract stays here; changed behaviour routes to feature, and staged work across many modules to planning.
  - modified: A bug or missing feature is split out and named as the next request through the router.
  - modified: Running the command is the own action on our surfaces, in place of the drive-surface control skills.
  - modified: The sketch is design-only, so the move step implements against it (ruling 5); a closeout on every exit, with land after it on the kept exit only (ruling 2, plan N5).
  - dropped: The foundational-thinking, laziness-protocol and prove-it-works citations, which our router does not hold.
  - dropped: The per-role model line; delegation follows the local rule and roster.
  - dropped: The parallel exploration in the design call; design-it-twice stays optional.
  - dropped: Rebase into commits, and the Opening a PR run at the end of the playbook.
<!-- /registry:generated lineage -->

<!-- registry:generated history -->
- `2026-12-12` **update** (2026-12-12-review-gate-trivial-decouple:006): Owner ruling (cr-r2pa.3.37, 2026-12-12): align closeout diagnostic-removal exemption to the router mechanical-edit exemption. steps diff: calls refactoring#7: …
- `2026-12-11` **update** (2026-12-11-adlc-placement:017): Placed as playbook-refactoring at engineering · Building · Implementation; secondary Architecture (ADLC change 1): its outcome is a behaviour-preserving struct…
- `2026-12-10` **update** (2026-12-10-review-gate-wiring-r4:002): cr-r2pa.3.38 round 4 (scratchpad/council/traits-evals/round2/recheck-sol-r3.md): closeout applies the router's review gate to the final retained change (delta …
- `2026-12-10` **update** (2026-12-10-review-gate-wiring-r3:003): cr-r2pa.3.38 round 3 (scratchpad/council/traits-evals/round2/recheck-sol-r2.md): the closeout fix-delta review runs only on a run still headed for Finished wit…
- `2026-12-10` **update** (2026-12-10-review-gate-wiring-r2:004): cr-r2pa.3.38 recheck Unit 3 finding 3: on a kept change, removing scaffolding or a temporary adapter in closeout passes the router's review gate as a fix delta…
- `2026-12-10` **update** (2026-12-10-review-gate-wiring:002): cr-r2pa.3.38: step 6's kept branch passes the router's review gate before the change is called finished; a confirmed finding returns to step 4; a gate that can…
- `2026-12-10` **update** (2026-12-10-unhobbling-cleanup:005): cr-r2pa.3.34: refactoring#4 no longer hands every mechanical edit to delegation; it follows the router's delegation rule, so one deterministic script for a mec…
- `2026-12-08` **update** (2026-12-08-playbook-metadata:014): Owner ruling 2026-12-08 (bead cr-r2pa.3.25): the playbook's metadata (trigger, traits, steps, with its comments) moved unchanged from the file's leading block …
- `2026-11-27` **update** (2026-11-27-prose-pass:014): Prose revision pass (bead cr-r2pa.3.4; owner ruling 2026-11-27 approving the ruling sheet as recommended). Wording, exits, conditions and routing lines revised…
- `2026-11-11` **update** (2026-11-11-plan-playbook:004): Owner ruling N4 of 2026-11-11 (scratchpad/mvp-stack/13/owner-rulings-2026-11-05.md:126), plan 45 U1 (scratchpad/mvp-stack/45/plan.md): the pointer sends staged…
- `2026-11-11` **update** (2026-11-10-renames-splits:156): Owner rulings M1, M4 (2026-11-10) and N1, N2 (2026-11-11) (scratchpad/mvp-stack/13/owner-rulings-2026-11-05.md), plan 24 U8r. Settled staged work to plan stays…
- `2026-11-10` **update** (2026-11-10-renames-splits:125): Owner rulings C of 2026-11-05, I1 and I4 of 2026-11-06 and K of 2026-11-10 (scratchpad/mvp-stack/13/owner-rulings-2026-11-05.md), plan 14a U6. Calls re-pointed…
- `2026-11-06` **update** (2026-11-06-renames:021): Owner ruling D of 2026-11-05 (scratchpad/mvp-stack/13/owner-rulings-2026-11-05.md), plan 14a U1. Prose names implement in place of execution; steps diff: no st…
- `2026-11-06` **update** (2026-11-06-renames:003): Owner ruling D of 2026-11-05 (scratchpad/mvp-stack/13/owner-rulings-2026-11-05.md), plan 14a U1. Calls re-pointed to the renamed skill; steps diff: calls refac…
- `2026-11-02` **update** (2026-11-02-pilot-2:016): Pointer only, steps unchanged: staged work across many modules goes to the multi-phase-plan playbook first when its units or questions are unsettled, and settl…
- `2026-11-01` **adopt-merged** (2026-11-01-batch-1:287): Map 2.8, plan 5.2 and owner rulings 2 and 5: our order for a focused change that keeps behaviour; subtraction and same-wave removal stay with their principles.
- `2026-11-01` **add** (2026-11-01-batch-1:286): New playbook, plan 5.2. Steps: (1) explain-code and pin behaviour in a check, through test-driven-development when no check pins it; (2) name the missing struc…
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
