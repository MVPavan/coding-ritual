---
skill: playbook-investigation
domain: engineering
stage: Design
substage: Grounding
secondary: [Architecture]
family:
aliases: []
status: active
---
# playbook-investigation

a question about how anything in this project works (code, documents, decisions, configuration, tracker records), why it is the way it is, what was decided about it, or which design to pick once its scope and criteria are settled, answered from its source and history; a single lookup needs no playbook and why something is slow with no fix asked is `performance-optimization` (Skills by situation, below); a choice whose scope or criteria are still open is settle-open-questions; not a failure, a measurement or a captured artifact.

**Boundary:** Runs a question about this project (how it works, why it is so, what was decided, which design fits) to a cited, saved answer, calling how and why for each part; a single answer is the how or why skill, a failure's cause is bug-fix, and slowness with no fix asked is performance-optimization.

<!-- registry:generated traits -->
- `read-only-answer-gate`: End a question about the code at its answer, changing nothing but an explicitly requested reply artifact and naming any wanted change as the next request.
- `read-only-closeout`: On every exit of a read-only run, confirm against the starting state, by a checksum for a path already dirty, that nothing changed but an explicitly requested reply artifact, and name the scratch files kept.
<!-- /registry:generated traits -->

<!-- registry:generated lineage -->
- **cursor_plugins:playbook:pstack/skills/poteto-mode/playbooks/investigation** `pstack/skills/poteto-mode/playbooks/investigation.md` @ 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe
  - merged from: reference_harnesses/cursor_plugins/pstack/skills/poteto-mode/playbooks/investigation.md
  - modified: The how and why skills are one skill, explain-code, called whole, its history and decision branches taking those cases.
  - modified: An explicit gate: the run ends at the answer, and the one file it may write is a saved copy of the reply on request.
  - modified: A closeout on every exit, confirming from git status that this run changed no tracked file, and a reply for each exit.
  - modified: A change wanted goes back through the router as the next request.
  - dropped: The throughput checkpoint line, which says nothing for a read-only run.
<!-- /registry:generated lineage -->

<!-- registry:generated history -->
- `2026-12-11` **update** (2026-12-11-adlc-placement:013): Placed as playbook-investigation at engineering · Design · Grounding; secondary Architecture (ADLC change 1): its outcome is a cited answer from this project's…
- `2026-12-08` **update** (2026-12-08-playbook-metadata:010): Owner ruling 2026-12-08 (bead cr-r2pa.3.25): the playbook's metadata (trigger, traits, steps, with its comments) moved unchanged from the file's leading block …
- `2026-11-27` **update** (2026-11-27-prose-pass:010): Prose revision pass (bead cr-r2pa.3.4; owner ruling 2026-11-27 approving the ruling sheet as recommended). Wording, exits, conditions and routing lines revised…
- `2026-11-10` **update** (2026-11-10-renames-splits:132): Coordinator fix for critic-21b F1 (scratchpad/mvp-stack/critic-21b.md): a question about what was decided in this project has a present route (why) while recal…
- `2026-11-10` **update** (2026-11-10-renames-splits:126): Owner rulings C of 2026-11-05, I1 and I4 of 2026-11-06 and K of 2026-11-10 (scratchpad/mvp-stack/13/owner-rulings-2026-11-05.md), plan 14a U6. Calls re-pointed…
- `2026-11-06` **update** (2026-11-06-renames:007): Owner ruling D of 2026-11-05 (scratchpad/mvp-stack/13/owner-rulings-2026-11-05.md), plan 14a U1. Calls re-pointed to the renamed skill; steps diff: calls inves…
- `2026-11-01` **adopt-merged** (2026-11-01-batch-1:282): Map 2.1, plan 5.1 and owner rulings 4 and 6: our read-only order of explain-code and prose-pass, live now that both exist.
- `2026-11-01` **add** (2026-11-01-batch-1:281): New playbook, plan 5.1. Steps: (1) explain-code, whose branches take motivation and choice questions; (2) prose-pass when an answer was drafted; (3) closeout o…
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
