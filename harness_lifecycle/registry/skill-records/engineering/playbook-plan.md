---
skill: playbook-plan
domain: engineering
stage: Design
substage: Decomposition
secondary: [Clarification, Specification]
family:
aliases: []
status: active
---
# playbook-plan

a request to get work ready to build without building it: plan a change or feature, settle its open questions first, split an approved spec into phases, or plan one phase, one change or a batch of units, ending in approved, tracked planning documents; a request for only a spec is to-spec and for only decisions is settle-open-questions, settled tracked work to run is implement, and a build that needs no plan is feature.

**Boundary:** Takes work to approved, tracked planning documents without building it, sequencing settle-open-questions, to-spec, to-roadmap, to-plan and tracker; a request for only one of those documents is that skill, and settled work to build is implement.

<!-- registry:generated traits -->
- `planning-run-gate`: End a planning run at its planning documents: implement nothing, and write only the decision record (with the index its folder requires), spec, roadmap or plan its steps produce, gitignored scratch, and tracker writes made under approval with their export and renders, leaving what was already dirty as found.
- `small-change-plan-skip`: Skip the plan for a change of a file or two whose method is plain when no plan file was asked for, saying so and naming the change as the next request.
- `settle-by-observation`: Sort each question that changes a plan: observe by running what a run can answer, decide and record a routine choice, and ask the owner a material one with options and a recommendation, writing the tasks that do not depend on it and marking those that do as blocked.
- `plan-route-by-shape`: Route work to be planned by its shape: open decisions are settled first, a multi-phase effort with no approved spec gets one and its approval before anything else, several phases become a roadmap, and one phase, change or batch of units becomes a plan.
- `planning-run-closeout`: On every exit of a planning run, confirm against the starting state, by a checksum for a path already dirty, that only the documents the run wrote (a decision record's required index included), the tracker's export and renders and ignored scratch differ, name anything else, and leave the documents uncommitted.
<!-- /registry:generated traits -->

<!-- registry:generated lineage -->
- **cursor_plugins:playbook:pstack/skills/poteto-mode/playbooks/multi-phase-plan** `pstack/skills/poteto-mode/playbooks/multi-phase-plan.md` @ 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe
  - merged from: reference_harnesses/cursor_plugins/pstack/skills/poteto-mode/playbooks/multi-phase-plan.md
  - merged from: reference_harnesses/cursor_plugins/pstack/skills/poteto-mode/scripts/check-plan.mjs
  - modified: The skeleton is plan-format's plan with evidence boxes, one named execution scope and two appendices, written in planning's Skeleton branch; how a scope runs stays with execution.
  - modified: Exploring comes before prototypes, since which questions are open is what exploring finds; prototypes stay before the plan is written.
  - modified: A material question goes to the owner with options and a recommendation, and asking stops the plan only when every task waits on it; other tasks carry Blocked by.
  - modified: The lint is our own, on our form, and refuses what execution's extractor would cut from a task: any heading inside a task, duplicate sections and duplicate fields.
  - modified: prose-pass runs whole on the sections a person reads and leaves task fields as they are; the lint reruns after it.
  - dropped: The go gate and the audit tick. revisit_when: batch 4 brings wake, cr-r2pa.2.7.
  - dropped: Owner fan-out, lanes and swarm: one coordinator under execution. revisit_when: a real plan needs parallel owners and execution gains a way to run them.
  - dropped: The review gate: planning's critic for material risk and execution's review hold it. revisit_when: real sessions show plans reaching execution unreviewed.
  - dropped: PR mechanics and the merge rules. revisit_when: we adopt a PR flow with CI.
  - dropped: Upstream's lint rules on lanes, screenshots, long dashes, curly quotes and mid-sentence colons: dropped sections, or prose-pass's work. revisit_when: real plans show a fault one of them would have caught.
  - dropped: The map's authoring-for-agents binding: its core chooses a surface and checks activation, and neither fits a plan; task text is held by the skeleton's fixed fields, Elaborate's self-review and its critic for material risk. revisit_when: real sessions show task text that workers misread, cr-r2pa.2.12.
<!-- /registry:generated lineage -->

<!-- registry:generated history -->
- `2026-12-11` **update** (2026-12-11-adlc-placement:016): Placed as playbook-plan at engineering · Design · Decomposition; secondary Clarification, Specification (ADLC change 1): its outcome is approved, tracked plann…
- `2026-12-08` **update** (2026-12-08-playbook-metadata:013): Owner ruling 2026-12-08 (bead cr-r2pa.3.25): the playbook's metadata (trigger, traits, steps, with its comments) moved unchanged from the file's leading block …
- `2026-11-27` **update** (2026-11-27-prose-pass:013): Prose revision pass (bead cr-r2pa.3.4; owner ruling 2026-11-27 approving the ruling sheet as recommended). Wording, exits, conditions and routing lines revised…
- `2026-11-17` **update** (2026-11-17-settle-open-questions:002): Owner ruling of 2026-11-17 (conversation), bead cr-r2pa.4. Its step-3 call and invocation and the decisions-only route name settle-open-questions for discovery…
- `2026-11-11` **update** (2026-11-11-plan-playbook:007): Critic 48b F1 (P2 U1, bead cr-r2pa.2.24): when to-plan takes its no-document branch after step 5 wrote an approved spec in this run, step 9 still runs unslop o…
- `2026-11-11` **rename** (2026-11-11-plan-playbook:002): Owner ruling N4 of 2026-11-11 (scratchpad/mvp-stack/13/owner-rulings-2026-11-05.md:126), plan 45 U1 (scratchpad/mvp-stack/45/plan.md): the multi-phase-plan pla…
- `2026-11-11` **add** (2026-11-11-plan-playbook:001): Owner ruling N4 of 2026-11-11 (scratchpad/mvp-stack/13/owner-rulings-2026-11-05.md:126), plan 45 U1 (scratchpad/mvp-stack/45/plan.md): a plan playbook replaces…
- `2026-11-11` **update** (2026-11-11-tracker:016): Owner rulings M2 (2026-11-10), N2 and N3 (2026-11-11) (scratchpad/mvp-stack/13/owner-rulings-2026-11-05.md), plan 27 T1a. An approved multi-phase spec to split…
- `2026-11-11` **update** (2026-11-10-renames-splits:154): Owner rulings M1, M4 (2026-11-10) and N1, N2 (2026-11-11) (scratchpad/mvp-stack/13/owner-rulings-2026-11-05.md), plan 24 U8r. Names to-plan and to-roadmap; ste…
- `2026-11-10` **update** (2026-11-10-renames-splits:098): Owner ruling C of 2026-11-05 (scratchpad/mvp-stack/13/owner-rulings-2026-11-05.md), plan 14a U4. Prose sends an approved spec to split to to-tickets; steps dif…
- `2026-11-06` **update** (2026-11-06-renames:019): Owner ruling D of 2026-11-05 (scratchpad/mvp-stack/13/owner-rulings-2026-11-05.md), plan 14a U1. Prose names implement in place of execution; steps diff: no st…
- `2026-11-06` **update** (2026-11-06-renames:008): Owner ruling D of 2026-11-05 (scratchpad/mvp-stack/13/owner-rulings-2026-11-05.md), plan 14a U1. Calls re-pointed to the renamed skill; steps diff: calls multi…
- `2026-11-02` **update** (2026-11-02-pilot-2:017): Wording only, steps unchanged: steps 1 and 2 restated in our own words after the overlap check flagged two runs shared with the upstream playbook.
- `2026-11-02` **adopt-merged** (2026-11-02-pilot-2:013): Map 2.20 and report 4.3: our thin order around planning, the skeleton and lint living in planning's branch, so an ordinary plan never meets them.
- `2026-11-02` **add** (2026-11-02-pilot-2:012): New playbook, pilot 2. Steps: (1) own skip for a small change; (2) delegation when the router's rule sends the exploring to a subagent, in its explorer role; (…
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
