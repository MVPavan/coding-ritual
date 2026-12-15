---
skill: playbook-perf-issue
domain: engineering
stage: Building
substage: Diagnosis
secondary: [Implementation]
family:
aliases: []
status: active
---
# playbook-perf-issue

a measured or reported slowness or resource cost to fix once against a target, with no settled plan; a failure or a regression whose cause is unknown is bug-fix, and repeated climbing of one metric is hillclimb.

**Boundary:** Fixes a measured or reported slowness or resource cost once against a target; a failure or a regression of unknown cause is bug-fix, a live process to explain is runtime-forensics, and repeated climbing of one metric is hillclimb.

<!-- registry:generated traits -->
- `measurement-tied-fix-gate`: Tie every fix to a measurement, with the lead owning the number whoever writes the code.
- `implement-against-sketch`: Build against the sketch as the contract, surfacing any departure and revising the sketch first when the code must diverge.
- `paired-artifact-diff`: Keep the baseline's and the candidate's artifacts from the matching surface and diff them, treating a comparison on another surface or an inconclusive one as no pass.
- `build-closeout`: On every exit of a build, remove temporary scaffolding, name what is unfinished in the tree and list the open decisions.
- `measurement-in-commit-body`: Hand the measured number to the commit step for its body.
<!-- /registry:generated traits -->

<!-- registry:generated lineage -->
- **cursor_plugins:playbook:pstack/skills/poteto-mode/playbooks/perf-issue** `pstack/skills/poteto-mode/playbooks/perf-issue.md` @ 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe
  - merged from: reference_harnesses/cursor_plugins/pstack/skills/poteto-mode/playbooks/perf-issue.md
  - modified: The cost order and its stop rule live in performance-optimization's step 4, in our words, so Perf issue and Hillclimb share one source and neither overrides it (MS2).
  - modified: The whole call spans steps 1 to 4, read from the call's `when` (MS5); vetting runs through the skill's branch.
  - modified: A delegate receives one brief per factor, and the lead keeps the baseline and comparison.
  - modified: A comparison on another surface, or an unavailable or inconclusive one, goes through closeout with no finished claim and no land; a closeout on every exit and land after it, finished only (ruling 2).
  - dropped: The per-role model line; delegation follows the local rule and roster.
  - dropped: The drive-surface control skills; our surface is running the command.
  - dropped: The Opening a PR run; land carries the number in a commit body. revisit_when: we adopt a PR flow with CI.
<!-- /registry:generated lineage -->

<!-- registry:generated history -->
- `2026-12-11` **update** (2026-12-11-adlc-placement:015): Placed as playbook-perf-issue at engineering · Building · Diagnosis; secondary Implementation (ADLC change 1): its distinctive output is a measured cause of sl…
- `2026-12-10` **update** (2026-12-10-review-rule-r3:004): Round 3 (cr-r2pa.3.30): step 4 calls the router's review gate on the retained change; a confirmed finding gets a scoped repair of the retained change, correctn…
- `2026-12-10` **update** (2026-12-10-review-rule-r2:003): Round 2 (cr-r2pa.3.30): the router's review runs on the retained diff after comparison, not on each candidate; an unrunnable required review goes to closeout a…
- `2026-12-10` **update** (2026-12-10-review-rule:003): Review trigger unified (bead cr-r2pa.3.30): the router's one fresh cross-family review covers every non-trivial unit, delegated or not, and trivial work gets n…
- `2026-12-08` **update** (2026-12-08-playbook-metadata:012): Owner ruling 2026-12-08 (bead cr-r2pa.3.25): the playbook's metadata (trigger, traits, steps, with its comments) moved unchanged from the file's leading block …
- `2026-11-27` **update** (2026-11-27-prose-pass:012): Prose revision pass (bead cr-r2pa.3.4; owner ruling 2026-11-27 approving the ruling sheet as recommended). Wording, exits, conditions and routing lines revised…
- `2026-11-10` **update** (2026-11-10-renames-splits:124): Owner rulings C of 2026-11-05, I1 and I4 of 2026-11-06 and K of 2026-11-10 (scratchpad/mvp-stack/13/owner-rulings-2026-11-05.md), plan 14a U6. Calls re-pointed…
- `2026-11-02` **adopt-merged** (2026-11-02-batch-2:160): Map 2.5, plan 5.1, MS2 and MS5: our thin order around performance-optimization, with the cost order and stop rule in the skill's core.
- `2026-11-02` **add** (2026-11-02-batch-2:159): New playbook, plan 5.1. Steps: (1) performance-optimization, one whole call open through step 4; (2) explain-code when the located cost's code is unfamiliar; (…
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
