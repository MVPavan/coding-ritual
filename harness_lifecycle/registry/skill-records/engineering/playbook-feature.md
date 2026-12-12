---
skill: playbook-feature
domain: engineering
stage: Building
substage: Implementation
secondary: [Architecture, Testing]
family:
aliases: []
status: active
---
# playbook-feature

new behaviour to design and build, with no settled plan to execute; a build whose units or questions are unsettled goes to plan first, as does settled work that needs a plan written.

**Boundary:** Designs and builds new behaviour with no settled plan; settled work to run is implement, a behaviour-preserving structure change is refactoring, an ambitious multi-part change no narrower playbook fits is figure-it-out, and work whose units or questions are unsettled goes to plan.

<!-- registry:generated traits -->
- `lead-owns-design`: The lead settles the design and reviews the result, whoever writes the code.
- `contested-design-gate`: Start run-proven adversaries unasked only on a dispute raised by someone other than the lead, testable by a run and unsettled by evidence in hand, and let a dispute left open block landing.
- `throughput-checkpoint`: Before building, write blocking steps, independent work, shared state and the smallest safe split as four todos, keeping a reason on any that does not apply.
- `build-brief-shape`: Before code is written, state the paths, the data shape and the success criteria in the build brief.
- `implement-against-sketch`: Build against the sketch as the contract, surfacing any departure and revising the sketch first when the code must diverge.
- `shared-fix-ported`: Port a fix to shared code to every consumer and verify each one.
- `matching-surface-verify`: Verify a change on the surface where it will be used, treating an inconclusive result or a pass on another surface as no pass.
- `build-closeout`: On every exit of a build, remove temporary scaffolding, name what is unfinished in the tree and list the open decisions.
<!-- /registry:generated traits -->

<!-- registry:generated lineage -->
- **cursor_plugins:playbook:pstack/skills/poteto-mode/playbooks/feature** `pstack/skills/poteto-mode/playbooks/feature.md` @ 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe
  - merged from: reference_harnesses/cursor_plugins/pstack/skills/poteto-mode/playbooks/feature.md
  - modified: The build goes through delegation with a task brief, by the router's rule rather than always: no execution call and no run ledger (ruling 7).
  - modified: Design-it-twice stands in for several valid shapes and a review critic for a contested design, until batch 3 binds candidates-judge and adversarial-review (ruling 8).
  - modified: A delegate meeting several valid shapes returns to step 2 and does not choose alone, even inside one function (ruling 5).
  - modified: The sketch is design-only, so the build step implements against it and revises it first when the code must diverge (ruling 5).
  - modified: A closeout on every exit, with land after it on the finished exit only (ruling 2, plan N5).
  - dropped: The per-role model lines; delegation follows the local rule and roster.
  - dropped: Mandatory delegation with no skip, and the standing-by rules.
  - dropped: The arena call and its cross-judge, until batch 3; a council runs only if the user asks (ruling 3).
  - dropped: Commit liberally and rebase by default; land decides commits, with authority.
  - dropped: The Opening a PR run at the end of the playbook.
- **cursor_plugins:skill:pstack/skills/architect#implement-against-sketch** `pstack/skills/architect/SKILL.md` @ 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe
- **cursor_plugins:playbook:pstack/skills/poteto-mode/playbooks/feature** `pstack/skills/poteto-mode/playbooks/feature.md` @ 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe
  - merged from: reference_harnesses/cursor_plugins/pstack/skills/poteto-mode/playbooks/feature.md
  - modified: The build goes through delegation with a task brief, by the router's rule rather than always: no execution call and no run ledger (ruling 7).
  - modified: A delegate meeting several valid shapes returns to step 2 and does not choose alone, even inside one function (ruling 5).
  - modified: The sketch is design-only, so the build step implements against it and revises it first when the code must diverge (ruling 5).
  - modified: A closeout on every exit, with land after it on the finished exit only (ruling 2, plan N5).
  - modified: Two shapes take a design-it-twice comparison the lead picks from, and the build goes on; the reply says a council is available, and an explicit request runs one (owner rulings 2026-11-03).
  - modified: A contested design is a real dispute by the shipped test; it goes to `interrogate`, and a dispute left open blocks land.
  - dropped: The per-role model lines; delegation follows the local rule and roster.
  - dropped: Mandatory delegation with no skip, and the standing-by rules.
  - dropped: Commit liberally and rebase by default; land decides commits, with authority.
  - dropped: The Opening a PR run at the end of the playbook.
  - dropped: The mandatory arena call and its cross-judge (ruling 3); revisit when real sessions show design-it-twice picks shapes a council would have rejected.
<!-- /registry:generated lineage -->

<!-- registry:generated history -->
- `2026-12-12` **update** (2026-12-12-pre-publish-overhaul:008): Bead cr-r2pa.2.16 (2026-12-12): add Asking paragraph aligning feature design-choice questions with mvp-mode's canonical Attended or away rule. steps diff: no s…
- `2026-12-11` **update** (2026-12-11-adlc-placement:009): Placed as playbook-feature at engineering · Building · Implementation; secondary Architecture, Testing (ADLC change 1): its outcome is new behaviour built (a d…
- `2026-12-10` **update** (2026-12-10-unhobbling-cleanup:002): cr-r2pa.3.34: feature#1 how is skipped only when this session already holds current primary evidence of the subsystem's callers, behaviour and verification sur…
- `2026-12-10` **update** (2026-12-10-review-rule-r3:003): Round 3 (cr-r2pa.3.30): step 5 calls the router's review gate on the verified change, briefed against any sketch. steps diff since round 2: feature#5 condition…
- `2026-12-10` **update** (2026-12-10-review-rule-r2:002): Round 2 (cr-r2pa.3.30): the router's review moves from the build to the verified diff in step 5, the sketch briefing that same review; an unrunnable required r…
- `2026-12-10` **update** (2026-12-10-review-rule:002): Review trigger unified (bead cr-r2pa.3.30): the router's one fresh cross-family review covers every non-trivial unit, delegated or not, and trivial work gets n…
- `2026-12-08` **update** (2026-12-08-playbook-metadata:006): Owner ruling 2026-12-08 (bead cr-r2pa.3.25): the playbook's metadata (trigger, traits, steps, with its comments) moved unchanged from the file's leading block …
- `2026-11-27` **update** (2026-11-27-prose-pass:006): Prose revision pass (bead cr-r2pa.3.4; owner ruling 2026-11-27 approving the ruling sheet as recommended). Wording, exits, conditions and routing lines revised…
- `2026-11-14` **update** (2026-11-14-create-verification-skill:091): Bead cr-r2pa.2.28.1, plan 77 §4 (R8): step 5 gains one body line that drives the change through the project's verify skill for that surface when one exists and…
- `2026-11-11` **update** (2026-11-11-plan-playbook:003): Owner ruling N4 of 2026-11-11 (scratchpad/mvp-stack/13/owner-rulings-2026-11-05.md:126), plan 45 U1 (scratchpad/mvp-stack/45/plan.md): the pointer names the pl…
- `2026-11-11` **update** (2026-11-10-renames-splits:155): Owner rulings M1, M4 (2026-11-10) and N1, N2 (2026-11-11) (scratchpad/mvp-stack/13/owner-rulings-2026-11-05.md), plan 24 U8r. Settled work to plan stays to-pla…
- `2026-11-10` **update** (2026-11-10-renames-splits:122): Owner rulings C of 2026-11-05, I1 and I4 of 2026-11-06 and K of 2026-11-10 (scratchpad/mvp-stack/13/owner-rulings-2026-11-05.md), plan 14a U6. Calls re-pointed…
- `2026-11-06` **update** (2026-11-06-renames:017): Owner ruling D of 2026-11-05 (scratchpad/mvp-stack/13/owner-rulings-2026-11-05.md), plan 14a U1. Prose names implement in place of execution; steps diff: no st…
- `2026-11-03` **update** (2026-11-03-batch-3:153): Final critic: step 2 let a clear shape skip a requested council, and feature#2's codebase-design condition allowed a solo sketch after an empty council. A pers…
- `2026-11-03` **update** (2026-11-03-batch-3:152): Step 2's opening line said 'Otherwise', which read as if the table applied only when the change crossed no function boundary. It now says one clear shape takes…
- `2026-11-03` **adopt-merged** (2026-11-03-batch-3:150): Owner rulings of 2026-11-03: Feature's bindings are final; supersedes the interim merge.
- `2026-11-03` **update** (2026-11-03-batch-3:149): Batch 3 binds what was interim. feature#2 changes its condition, calls model-council when a person asked, and otherwise calls codebase-design, which compares t…
- `2026-11-02` **update** (2026-11-02-pilot-2:015): Pointer only, steps unchanged: a build whose units or questions are unsettled goes to the multi-phase-plan playbook first, and settled work to plan stays plann…
- `2026-11-01` **adopt** (2026-11-01-batch-1:285): Completes pending 2026-11-01-batch-1:141: implement-against-sketch is written at .claude/skills/mvp-mode/playbooks/feature.md:62-64, read against its definitio…
- `2026-11-01` **adopt-merged** (2026-11-01-batch-1:284) *(superseded)*: Map 2.7, plan 5.3 and owner rulings 2, 3, 5, 7 and 8: our order for new behaviour with no settled plan; execution and model-council are not called.
- `2026-11-01` **add** (2026-11-01-batch-1:283): New playbook, plan 5.3. Steps: (1) explain-code; (2) codebase-design when the change crosses a function boundary or a delegate returned several valid shapes; (…
- `2026-11-01` **adopt** (2026-11-01-batch-1:141) *(superseded)*: Owner ruling 2026-11-01: Lands in doc:.claude/skills/mvp-mode/playbooks/feature.md, Feature #4; Refactoring #4 and bug-fix#3 hold the same action through trait…
<!-- /registry:generated history -->

<!-- registry:generated reviews -->
None yet.
<!-- /registry:generated reviews -->

<!-- registry:generated sources -->
- `implement-against-sketch`:
  - `cursor_plugins:skill:pstack/skills/architect#implement-against-sketch` (adopted at 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe)
<!-- /registry:generated sources -->

<!-- registry:generated declined -->
No declined traits recorded.
<!-- /registry:generated declined -->
