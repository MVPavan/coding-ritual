---
skill: playbook-hillclimb
domain: engineering
stage: Building
substage: Implementation
secondary: [Testing]
family:
aliases: []
status: active
---
# playbook-hillclimb

sustained improvement of one measurable metric from one repeatable command against a stop predicate, attended, or unattended when the request says so (overnight, while away), with no settled plan to execute; one fix is perf-issue, a plan to run is implement, a variant judged on fresh sessions is eval, and a recurring, scheduled loop across sessions, one pull request per run, is control-loop.

**Boundary:** Keeps or reverts changes by one metric from one repeatable command until a stop predicate holds; a single slowness fix is perf-issue, a spec- or plan-driven build is feature or implement, and a recurring scheduled loop is the control-loop skill.

<!-- registry:generated traits -->
- `one-change-one-measurement`: Make one change, take one measurement, then keep or undo it, never stacking untested changes.
- `repro-before-climb`: Name the workload dimensions and pick a case that reproduces the complaint; when none does, repair the case in at most two tries and otherwise stop with what was tried.
- `stop-predicate-with-floor`: Fix a stop predicate pairing a target with a floor on attempts, in the user's numbers or agreed.
- `unattended-target-from-request`: An unattended climb takes its target from the request, none meaning not started, and a stated default floor, named in the reply.
- `run-limits-first`: Fix a deadline and an attempt limit before the first change when the request names a limit or is stated unattended, from its words or the stated defaults.
- `attempt-isolation-gate`: Before any baseline, name an artifact directory outside every worktree the climb removes, and run the whole climb in one detached worktree when a changed path holds someone else's edits or another writer may touch anywhere in the tree, its starting state replayed and verified.
- `climb-checkpoint`: Keep a recipe file in the artifact directory and merge each phase's required fields, the command in hand and any terminal stop into the card, so a process knowing only the card and run id can continue or close the climb.
- `worktree-environment-proof`: At setup establish the command's environment without the parent's source and prove the command responds to a small real change in the worktree, with the tree proved back; otherwise do not start.
- `bounded-background-wait`: Wait on a command in the background with a finite lifetime and its completion notice, or in the foreground; with neither available take the stopped-waiting exit.
- `sensitivity-proof-then-freeze`: Show that contrasting workloads separate as expected, vet the harness, then freeze it as one command that no longer changes.
- `gate-green-baseline`: Record the baseline and a green run of the regression gate before any change, stopping when the gate is red.
- `read-trail-first`: Read the trail before each attempt and retry nothing it already rejected.
- `row-then-checkpoint`: Finish keep or discard and prove the state first, then append the row, then write the checkpoint naming it; a row past the checkpoint is an incomplete attempt.
- `keep-or-undo-rule`: Keep a win past noise with the gate green or a demonstrated simplification that does not materially worsen the metric and holds correctness, logged as no speedup, and otherwise undo in full.
- `attempt-snapshot-undo`: Snapshot the tree around an attempt, stop on a patch naming a path not meant to change, and undo only by reversing that attempt's own patch, proving the result first and verifying it after, any refusal, failure or mismatch being a stop.
- `predicate-held-stop`: Never relax the predicate, never quit while a cheap untried hypothesis remains, and surface being stuck.
- `limit-bounded-hold`: Never relax the predicate; a limit stops new work even with an idea left, and the reply names that idea.
- `plateau-pivot`: On several rejects in a row, change category, combine near-misses and reread the source before concluding.
- `climb-closeout`: On every exit of a climb, bring an isolated climb back and remove its worktree or stop naming both, confirm the tree holds only kept attempts, name the kept patches and the harness, and run the trail's audit and review when one opened.
- `climb-closing-settle`: A closing return starts no attempt: a card with a stopped marker is touched no further, otherwise it reconciles the checkpoint with its row, undoes an incomplete attempt through the helper even past the deadline, undoes nothing while a command runs, and only then judges the checkpoint's tree and value.
- `unattended-climb-closeout`: On every exit of a stated unattended climb, write nothing to the main tree: keep the worktree, write the patch from the first tree to the checkpoint's tree, and name both.
<!-- /registry:generated traits -->

<!-- registry:generated lineage -->
- **cursor_plugins:playbook:pstack/skills/poteto-mode/playbooks/hillclimb** `pstack/skills/poteto-mode/playbooks/hillclimb.md` @ 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe
  - merged from: reference_harnesses/cursor_plugins/pstack/skills/poteto-mode/playbooks/hillclimb.md
  - modified: The loop commits nothing; one land at the end, after closeout, passing kept attempts in order, and attempts that overlap or depend on each other can collapse into one commit, as the reply says (MS6, owner ruling Q2).
  - modified: Undo is a reverse patch between tree snapshots through hillclimb/attempt.py, atomic and verified, with no history or index movement, so another writer's edits survive (MS6).
  - modified: A climb needing isolation runs in one detached worktree brought back at closeout (MS6).
  - modified: A demonstrated simplification may stay, logged as no speedup (critic F6); the columns are a caller's on decision-trail's fixed ones.
  - dropped: The unattended branch and its wake. revisit_when: batch 4, cr-r2pa.2.7.
  - dropped: Parallel attempts, one worktree per hypothesis: measurement stays serial, so fan-out saves only edit time and costs the undo recipe's risk (N10). revisit_when: editing time dominates a climb and measurement can stay serial.
  - dropped: One commit per accepted fix: land runs once at the end (MS6, owner ruling Q2). revisit_when: the owner rules per-attempt commits.
  - dropped: The per-role model line; delegation follows the local rule and roster.
  - dropped: The Opening a PR run; land stops at commits. revisit_when: we adopt a PR flow with CI.
- **cursor_plugins:playbook:pstack/skills/poteto-mode/playbooks/hillclimb** `pstack/skills/poteto-mode/playbooks/hillclimb.md` @ 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe
  - merged from: reference_harnesses/cursor_plugins/pstack/skills/poteto-mode/playbooks/hillclimb.md
  - modified: The loop commits nothing; one land at the end, after closeout, passing kept attempts in order, and attempts that overlap or depend on each other can collapse into one commit, as the reply says (MS6, owner ruling Q2).
  - modified: Undo is a reverse patch between tree snapshots through hillclimb/attempt.py, proved first and verified, not atomic, with no history or index movement, so another writer's edits survive (MS6).
  - modified: A climb needing isolation runs in one detached worktree brought back at closeout when attended; a stated unattended climb keeps its worktree and patch (MS6).
  - modified: A demonstrated simplification may stay, logged as no speedup (critic F6); the columns are a caller's on decision-trail's fixed ones.
  - modified: The card and closing timer come from wake, called whole (map 802's remedy for the borrow), never the Autonomous run playbook, and the stop rule stays Hillclimb's.
  - dropped: Parallel attempts, one worktree per hypothesis: measurement stays serial, so fan-out saves only edit time and costs the undo recipe's risk (N10). revisit_when: editing time dominates a climb and measurement can stay serial.
  - dropped: One commit per accepted fix: land runs once at the end (MS6, owner ruling Q2). revisit_when: the owner rules per-attempt commits.
  - dropped: The per-role model line; delegation follows the local rule and roster.
  - dropped: The Opening a PR run; land stops at commits. revisit_when: we adopt a PR flow with CI.
  - dropped: Delegated writers on the unattended path: T3 cannot bind the climb worktree. revisit_when: a supported binding.
<!-- /registry:generated lineage -->

<!-- registry:generated history -->
- `2026-12-12` **update** (2026-12-12-pre-publish-overhaul:009): Bead cr-r2pa.2.16 (2026-12-12): delegate attendance classification, unattended critical-question queuing and non-critical settling to mvp-mode's canonical Atte…
- `2026-12-11` **update** (2026-12-11-adlc-placement:011): Placed as playbook-hillclimb at engineering · Building · Implementation; secondary Testing (ADLC change 1): its outcome is code changes kept or reverted by one…
- `2026-12-10` **update** (2026-12-10-review-gate-wiring-r5:001): cr-r2pa.3.38 round 5 (scratchpad/council/traits-evals/round2/recheck-sol-r4.md): after a kept review repair passes its delta review, step 5's ordinary decision…
- `2026-12-10` **update** (2026-12-10-review-gate-wiring-r4:003): cr-r2pa.3.38 round 4 (scratchpad/council/traits-evals/round2/recheck-sol-r3.md): step 5 sends an attempt that repaired a review finding, kept or undone, back t…
- `2026-12-10` **update** (2026-12-10-review-gate-wiring-r3:004): cr-r2pa.3.38 round 3 (scratchpad/council/traits-evals/round2/recheck-sol-r2.md): a kept review repair gets a delta re-review; an undone repair leaves the findi…
- `2026-12-10` **update** (2026-12-10-review-gate-wiring-r2:005): cr-r2pa.3.38 recheck Unit 3 findings 4 and 5: attended, the gate runs first in closeout and closeout makes no edit; a repair goes back through the attempt path…
- `2026-12-10` **update** (2026-12-10-review-gate-wiring:003): cr-r2pa.3.38: step 7 runs the router's review gate on the retained diff before either Finished exit, attended or stated unattended (hillclimb/unattended.md Clo…
- `2026-12-10` **update** (2026-12-10-trait-policy-retire:002): cr-r2pa.3.33: hillclimb#4's delegation call names attended and stated-unattended attempts the router's delegation rule sends to the implementer, as step 4 and …
- `2026-12-10` **update** (2026-12-10-unhobbling-cleanup:004): cr-r2pa.3.34: hillclimb/unattended.md's isolation bullet defers to step 4 and the router's delegation rule instead of restating the non-trivial/no-implementer …
- `2026-12-09` **update** (2026-12-09-delegation-rule:004): Owner ruling 2026-12-09 (decision bead cr-r2pa.3.27, supersedes R15; council consolidation scratchpad/council/delegation-rule/consolidation.md), built under cr…
- `2026-12-08` **update** (2026-12-08-playbook-metadata:008): Owner ruling 2026-12-08 (bead cr-r2pa.3.25): the playbook's metadata (trigger, traits, steps, with its comments) moved unchanged from the file's leading block …
- `2026-11-27` **update** (2026-11-27-prose-pass:008): Prose revision pass (bead cr-r2pa.3.4; owner ruling 2026-11-27 approving the ruling sheet as recommended). Wording, exits, conditions and routing lines revised…
- `2026-11-10` **update** (2026-11-10-renames-splits:123): Owner rulings C of 2026-11-05, I1 and I4 of 2026-11-06 and K of 2026-11-10 (scratchpad/mvp-stack/13/owner-rulings-2026-11-05.md), plan 14a U6. Calls re-pointed…
- `2026-11-06` **update** (2026-11-06-renames:018): Owner ruling D of 2026-11-05 (scratchpad/mvp-stack/13/owner-rulings-2026-11-05.md), plan 14a U1. Prose names implement in place of execution; steps diff: no st…
- `2026-11-04` **adopt-merged** (2026-11-04-batch-4:005): Owner rulings of 2026-11-04: delivers the unattended branch batch 2 left out, and corrects two batch 2 lines (undo is not atomic; bringing back is attended onl…
- `2026-11-04` **update** (2026-11-04-batch-4:004): An unattended path, owner rulings of 2026-11-04. The trigger and hillclimb#8's condition change; attended-only-gate leaves and stated-unattended-gate joins. hi…
- `2026-11-02` **update** (2026-11-02-batch-2:174): Final critic last look N1 and N2. Any failure once the real apply has started now exits 1, so exit 2 keeps meaning nothing changed: a tracked file turned direc…
- `2026-11-02` **update** (2026-11-02-batch-2:173): Final critic delta D1 and D2. A snapshot now requires end of stream and a zero exit after the last expected record, so a filter adding bytes to the last file r…
- `2026-11-02` **update** (2026-11-02-batch-2:172): Corrects 2026-11-02-batch-2:170, whose second helper citation, attempt.py:106-11, is a slip: the patch refusal is lines 105-112. That event also omits one beha…
- `2026-11-02` **update** (2026-11-02-batch-2:170): Final critic F1, F2 and F3. Isolation now holds when anyone may write anywhere in the tree, since a snapshot covers all of it; step 4 lists the patch's paths a…
- `2026-11-02` **adopt-merged** (2026-11-02-batch-2:164) *(superseded)*: Map 2.6, plan 5.3 and owner rulings Q2 and Q3 of 2026-11-02: our metric loop, general over one measurable outcome (N4), around performance-optimization and dec…
- `2026-11-02` **add** (2026-11-02-batch-2:163): New playbook, plan 5.3, MS6, MS7. Steps: (1) explain-code, a reproducing case, the predicate, performance-optimization open through step 5; (2) isolation, a fr…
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
