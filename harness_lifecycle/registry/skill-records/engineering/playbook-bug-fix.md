---
skill: playbook-bug-fix
domain: engineering
stage: Building
substage: Diagnosis
secondary: [Implementation]
family:
aliases: []
status: active
---
# playbook-bug-fix

a reported defect, failing check or flaky test to fix with proof.

**Boundary:** Confirms the cause of a reported defect, failing check or flaky test, then fixes it with proof; a slowness or resource cost against a target is perf-issue, and explaining a live process or a captured artifact with no fix wanted is runtime-forensics or trace-forensics.

<!-- registry:generated traits -->
- `confirmed-cause-gate`: Change production code only for a confirmed cause, and reject any change that merely hides the symptom.
- `unattended-not-started`: A stated unattended request does not start: say why, offer an attended run, and offer a route with a checkable condition, naming the gate that route lacks.
- `obvious-cause-skip`: Skip the diagnosis only when a deterministic failing command, run as reported, shows the failure and its output points at the cause, never for a flaky failure or a cause found by reading code or rerunning in a loop.
- `long-hunt-test`: Call a hunt long only when its next evidence cannot arrive within one foreground command; a stubborn hunt with something to run now keeps running.
- `bounded-background-wait`: Wait on a command in the background with a finite lifetime and its completion notice, or in the foreground; with neither available take the stopped-waiting exit.
- `existing-check-as-proof`: When the failing check that showed the bug already fails for the reported reason, use it as the regression check and show it passing after the fix.
- `report-missing-proof`: When no regression check is feasible for a confirmed cause, make the fix anyway and report that its proof is missing.
- `missing-seam-finding`: When no correct seam exists to lock down the bug, treat that architectural absence as itself the finding and flag it.
- `scoped-instance-fix`: Search for every instance of a confirmed fault, fix those inside the task's scope and report the rest.
- `implement-against-sketch`: Build against the sketch as the contract, surfacing any departure and revising the sketch first when the code must diverge.
- `rerun-original-repro`: Rerun the original scenario as reported and the touched checks, and report an inconclusive or unavailable rerun as such, never as a pass.
- `attempt-log`: Record each debugging attempt as hypothesis, change and result.
- `revert-ineffective-experiments`: Remove your own ineffective experimental edits, preserving all other work.
- `two-failure-stop`: After two failed fixes, stop and bring the attempt log to whoever started the task before trying another.
- `defense-in-depth-hardening`: When an invalid value crossed several layers, add a check at each layer the value passes through so the bug becomes structurally impossible, bypass-testing each layer and scoping the checks to the proven failure path.
- `closeout`: Before declaring done, remove temporary instrumentation and record the confirmed cause.
- `preserve-reproducers`: Keep useful reproducers and user artifacts when cleaning up after a fix.
- `always-on-signal`: After a fact took a deep investigation to find, propose the cheap always-on signal that would have shown it at first look.
- `post-fix-prevention`: After a defect's cause is confirmed, propose from the run's own cause and attempt log what would have stopped it (a type or check, a missing instruction, or a lesson), and apply only what the person approves.
<!-- /registry:generated traits -->

<!-- registry:generated lineage -->
- **cursor_plugins:skill:pstack/skills/principle-fix-root-causes#fix-every-instance** `pstack/skills/principle-fix-root-causes/SKILL.md` @ 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe
- **cursor_plugins:skill:pstack/skills/principle-fix-root-causes#always-on-signal** `pstack/skills/principle-fix-root-causes/SKILL.md` @ 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe
- **cursor_plugins:playbook:pstack/skills/poteto-mode/playbooks/bug-fix** `pstack/skills/poteto-mode/playbooks/bug-fix.md` @ 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe
  - merged from: reference_harnesses/cursor_plugins/pstack/skills/poteto-mode/playbooks/bug-fix.md
  - merged from: .claude/skills/systematic-debugging (its old fix half)
  - modified: Reproducing and diagnosing call systematic-debugging whole, now diagnosis-only (H9, B3).
  - modified: A fix waits on a confirmed cause, and removes a failed attempt's own changes.
  - modified: The rerun is of the original scenario as reported; an inconclusive rerun is not a pass.
  - modified: Delegation follows the local rule instead of being mandatory (report 4.3).
  - modified: Running the command replaces the control skills for our CLI and Python surfaces.
  - dropped: Design first through an architect skill (not in the pilot; batch 1's design-only sketch branch of codebase-design supplies it).
  - dropped: Committing the red test first, which needs commit authority (B8).
  - dropped: Mandatory delegation of the fix.
  - dropped: Opening a PR (batch 1's land skill supplies the closeout; the PR flow stays deferred).
  - dropped: Cursor /loop for a long hunt (batch 4's wake), and the per-role model line.
- **mattpocock_skills:skill:skills/engineering/diagnosing-bugs#regression-check** `skills/engineering/diagnosing-bugs/SKILL.md` @ 5beb35b040e3de97e54fa9e386d7e42d15c295c2
- **mattpocock_skills:skill:skills/engineering/diagnosing-bugs#closeout** `skills/engineering/diagnosing-bugs/SKILL.md` @ 5beb35b040e3de97e54fa9e386d7e42d15c295c2
- **mattpocock_skills:skill:skills/engineering/diagnosing-bugs#missing-seam-finding** `skills/engineering/diagnosing-bugs/SKILL.md` @ 5beb35b040e3de97e54fa9e386d7e42d15c295c2
- **cursor_plugins:playbook:pstack/skills/poteto-mode/playbooks/bug-fix** `pstack/skills/poteto-mode/playbooks/bug-fix.md` @ 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe
  - merged from: reference_harnesses/cursor_plugins/pstack/skills/poteto-mode/playbooks/bug-fix.md
  - merged from: .claude/skills/systematic-debugging (its old fix half)
  - modified: Reproducing and diagnosing call systematic-debugging whole, now diagnosis-only (H9, B3).
  - modified: A fix waits on a confirmed cause, and removes a failed attempt's own changes.
  - modified: The rerun is of the original scenario as reported; an inconclusive rerun is not a pass.
  - modified: Delegation follows the local rule instead of being mandatory (report 4.3).
  - modified: Running the command replaces the control skills for our CLI and Python surfaces.
  - modified: A hunt is long only by a shipped test, its next evidence unable to arrive within one foreground command; a stubborn hunt with something to run now keeps running.
  - dropped: Design first through an architect skill (not in the pilot; batch 1's design-only sketch branch of codebase-design supplies it).
  - dropped: Committing the red test first, which needs commit authority (B8).
  - dropped: Mandatory delegation of the fix.
  - dropped: Opening a PR (batch 1's land skill supplies the closeout; the PR flow stays deferred).
  - dropped: Cursor /loop for a long hunt: a bounded background command and its notice replace it, with no wake, departing from ruling 12's callers; the per-role model line.
- **mattpocock_skills:skill:skills/engineering/ask-matt#post-fix-retro** `skills/engineering/ask-matt/SKILL.md` @ 5beb35b040e3de97e54fa9e386d7e42d15c295c2
<!-- /registry:generated lineage -->

<!-- registry:generated history -->
- `2026-12-12` **update** (2026-12-12-pre-publish-overhaul:007): Bead cr-r2pa.2.16 (2026-12-12): delegate attendance classification and asking rules to mvp-mode's canonical Attended or away rule while retaining the stated-un…
- `2026-12-12` **update** (2026-12-12-review-gate-trivial-decouple:005): Owner ruling (cr-r2pa.3.37, 2026-12-12): align closeout diagnostic-removal exemption to the router mechanical-edit exemption. steps diff: calls bug-fix#7: skil…
- `2026-12-11` **update** (2026-12-11-adlc-placement:007): Placed as playbook-bug-fix at engineering · Building · Diagnosis; secondary Implementation (ADLC change 1): its distinctive output is a confirmed root cause wi…
- `2026-12-10` **update** (2026-12-10-review-gate-wiring-r5:002): cr-r2pa.3.38 round 5 (scratchpad/council/traits-evals/round2/recheck-sol-r4.md): the stopped-path pending-review condition on bug-fix#7 also names an approved …
- `2026-12-10` **update** (2026-12-10-review-gate-wiring-r4:001): cr-r2pa.3.38 round 4 (scratchpad/council/traits-evals/round2/recheck-sol-r3.md): closeout applies the router's review gate to the final retained change (delta …
- `2026-12-10` **update** (2026-12-10-review-gate-wiring-r3:002): cr-r2pa.3.38 round 3 (scratchpad/council/traits-evals/round2/recheck-sol-r2.md): the closeout fix-delta review runs only on a run still headed for Fixed with t…
- `2026-12-10` **update** (2026-12-10-review-gate-wiring-r2:003): cr-r2pa.3.38 recheck Unit 3 finding 3: a closeout change to the retained code (an approved prevention check or instruction, removed scaffolding) passes the rou…
- `2026-12-10` **update** (2026-12-10-review-gate-wiring:001): cr-r2pa.3.38: step 6 becomes Harden, then review: before the Fixed exit the retained fix, hardening included, passes the router's review gate; a confirmed find…
- `2026-12-08` **update** (2026-12-08-playbook-metadata:004): Owner ruling 2026-12-08 (bead cr-r2pa.3.25): the playbook's metadata (trigger, traits, steps, with its comments) moved unchanged from the file's leading block …
- `2026-11-27` **update** (2026-11-27-prose-pass:004): Prose revision pass (bead cr-r2pa.3.4; owner ruling 2026-11-27 approving the ruling sheet as recommended). Wording, exits, conditions and routing lines revised…
- `2026-11-20` **adopt** (2026-11-20-deferred-crosscutting-utilities:030): Completes the pending adopt of post-fix-retro recorded in this round: the playbook already lists post-fix-prevention (.claude/skills/mvp-mode/playbooks/bug-fix…
- `2026-11-20` **adopt** (2026-11-20-deferred-crosscutting-utilities:029) *(superseded)*: Owner ruling 2026-11-20 (conversation), deferred review, bead cr-r2pa.3.3. Adopted into the bug-fix playbook's closeout, step 7, as the narrower variant post-f…
- `2026-11-20` **update** (2026-11-20-deferred-crosscutting-utilities:002): Owner ruling 2026-11-20 (conversation), deferred review, bead cr-r2pa.3.3. steps diff: bug-fix#7 traits +post-fix-prevention; calls +skill:build-a-lever (when …
- `2026-11-14` **update** (2026-11-14-create-verification-skill:092): Bead cr-r2pa.2.28.1, plan 77 §4 (R8): step 4 gains one body line that reproduces and reruns through the project's verify skill for the reported surface when on…
- `2026-11-10` **update** (2026-11-10-renames-splits:121): Owner rulings C of 2026-11-05, I1 and I4 of 2026-11-06 and K of 2026-11-10 (scratchpad/mvp-stack/13/owner-rulings-2026-11-05.md), plan 14a U6. Calls re-pointed…
- `2026-11-06` **update** (2026-11-06-renames:002): Owner ruling D of 2026-11-05 (scratchpad/mvp-stack/13/owner-rulings-2026-11-05.md), plan 14a U1. Calls re-pointed to the renamed skill; steps diff: calls bug-f…
- `2026-11-04` **adopt-merged** (2026-11-04-batch-4:007): Owner rulings of 2026-11-04: the long hunt needs no wake, and wake has two callers.
- `2026-11-04` **update** (2026-11-04-batch-4:006): Owner ruling of 2026-11-04: a stated unattended request is Not started for now, since the two-failure stop counts failed fixes and not diagnosis. The playbook …
- `2026-11-01` **update** (2026-11-01-batch-1:291): steps diff: added bug-fix#8 (the Fixed exit, after bug-fix#7), calling land; bug-fix#2 gains a first call to explain-code when the failing subsystem is unfamil…
- `2026-11-01` **adopt** (2026-11-01-batch-1:289): Completes pending 2026-11-01-pocock-retarget:007: missing-seam-finding is written at .claude/skills/mvp-mode/playbooks/bug-fix.md:63-65, read against its defin…
- `2026-11-01` **update** (2026-11-01-batch-1:288) *(superseded)*: steps diff: added bug-fix#8 (the Fixed exit, after bug-fix#7), calling land; bug-fix#2 gains a first call to explain-code when the failing subsystem is unfamil…
- `2026-11-01` **adopt** (2026-11-01-pocock-retarget:007) *(superseded)*: Owner ruling 2026-11-01: it belongs on bug-fix#3's branch with no feasible regression check, which is the playbook's own action and calls no skill (B4).
- `2026-11-01` **adopt** (2026-11-01-pocock-retarget:005): Delivered: bug-fix#7 lists closeout and step 7 states it.
- `2026-11-01` **adopt** (2026-11-01-pocock-retarget:004) *(superseded)*: Owner ruling 2026-11-01: closeout moved to the bug-fix playbook, whose every exit runs it (B7); the skill keeps only caller-deferrable-cleanup.
- `2026-11-01` **adopt** (2026-11-01-pocock-retarget:003): Delivered: bug-fix#4 lists rerun-original-repro and step 4 states it.
- `2026-11-01` **adopt** (2026-11-01-pocock-retarget:002) *(superseded)*: Owner ruling 2026-11-01: the fix's proof moved to the bug-fix playbook. It holds the rerun itself; the check comes from its call at step 3 (T3, B3).
- `2026-11-01` **adopt-merged** (2026-11-01-pstack-playbooks:001) *(superseded)*: Map 2.4: piloted as our bug-fix playbook, which takes pstack's gate and order and calls our diagnosis skill whole. The pilot record holds what moved and its S8…
- `2026-11-01` **add** (2026-11-01-playbook-ledger:001) *(superseded)*: Baseline for the playbook ledger rule (README §4b), not a new playbook: bug-fix was created in round 2026-10-31-mvp-mode and changed at 2026-10-31-mvp-mode:010…
- `2026-11-01` **adopt** (2026-11-01-cursor_plugins-pstack-principles:222): Completes pending 2026-11-01-cursor_plugins-pstack-principles:047: the principles build (cr-r2pa.1.2) delivered always-on-signal in doc:.claude/skills/mvp-mode…
- `2026-11-01` **adopt** (2026-11-01-cursor_plugins-pstack-principles:221): Completes pending 2026-11-01-cursor_plugins-pstack-principles:045: the principles build (cr-r2pa.1.2) delivered scoped-instance-fix in doc:.claude/skills/mvp-m…
- `2026-11-01` **adopt-merged** (2026-11-01-cursor_plugins-pstack-principles:048): Checkpoint at 4dd1d05 for the owner's trait rulings: 6 adopt, 2 reject, 1 defer.
- `2026-11-01` **adopt** (2026-11-01-cursor_plugins-pstack-principles:047) *(superseded)*: Lands as a skill or playbook trait. The bug-fix closeout (step bug-fix#7) records cause and proof but not an observability follow-up. Upstream already asks to …
- `2026-11-01` **adopt** (2026-11-01-cursor_plugins-pstack-principles:045) *(superseded)*: Lands as a conflict (owner ruling), into `scoped-instance-fix`. Instances of the same fault elsewhere may lie outside the task. AGENTS.md needs authorization f…
<!-- /registry:generated history -->

<!-- registry:generated reviews -->
None yet.
<!-- /registry:generated reviews -->

<!-- registry:generated sources -->
- `always-on-signal`:
  - `cursor_plugins:skill:pstack/skills/principle-fix-root-causes#always-on-signal` (adopted at 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe)
- `closeout`:
  - `mattpocock_skills:skill:skills/engineering/diagnosing-bugs#closeout` (adopted at 5beb35b040e3de97e54fa9e386d7e42d15c295c2)
- `missing-seam-finding`:
  - `mattpocock_skills:skill:skills/engineering/diagnosing-bugs#missing-seam-finding` (adopted at 5beb35b040e3de97e54fa9e386d7e42d15c295c2)
- `post-fix-prevention`:
  - `mattpocock_skills:skill:skills/engineering/ask-matt#post-fix-retro` (adopted at 5beb35b040e3de97e54fa9e386d7e42d15c295c2)
- `rerun-original-repro`:
  - `mattpocock_skills:skill:skills/engineering/diagnosing-bugs#regression-check` (adopted at 5beb35b040e3de97e54fa9e386d7e42d15c295c2)
- `scoped-instance-fix`:
  - `cursor_plugins:skill:pstack/skills/principle-fix-root-causes#fix-every-instance` (adopted at 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe)
<!-- /registry:generated sources -->

<!-- registry:generated declined -->
No declined traits recorded.
<!-- /registry:generated declined -->
