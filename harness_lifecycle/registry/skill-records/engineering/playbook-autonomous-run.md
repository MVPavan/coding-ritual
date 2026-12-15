---
skill: playbook-autonomous-run
domain: engineering
stage: X
substage: Coordination
secondary: [Continuity]
family:
aliases: []
status: active
---
# playbook-autonomous-run

a request to keep working by yourself until a stated, checkable condition holds ("keep going until no call site uses the old API"); one metric from one command is hillclimb, a failing check or reported defect is bug-fix, a plan or roadmap to run is implement, settled beads handed over to build unattended to pull requests are autopilot-full, a recurring, scheduled loop across sessions is control-loop, and "stop for today" is pause-safely.

**Boundary:** Drives one stated, checkable condition by repeated attempts within a run; settled beads built unattended to pull requests are autopilot-full, one metric from one command is hillclimb, and a recurring scheduled loop across sessions is the control-loop skill.

<!-- registry:generated traits -->
- `human-reads-before-merge`: Have a person read each change an automated run produced before it merges.
- `exit-predicate-first`: State the exit condition as a command and the result it must give before the first change; with none, ask when attended and do not start when stated unattended.
- `run-limits-first`: Fix a deadline and an attempt limit before the first change when the request names a limit or is stated unattended, from its words or the stated defaults.
- `question-task-trigger`: Answer, for each automated task, what starts it.
- `question-task-effects`: Answer, for each automated task, what it does and which services it reads and writes.
- `question-task-successor`: Answer, for each automated task, what it starts next.
- `question-human-reentry`: Answer, for each automated task, where a person comes back in.
- `question-duplicate-runs`: Answer, for each automated task, what keeps two of its runs from doing one piece of work.
- `design-done-all-answered`: Count a design unfinished until every task and ticket source answers every question.
- `question-source-dedupe`: Answer, for each ticket source, what keeps it from filing one problem as two tickets.
- `unattended-isolation`: A stated unattended run works in one detached worktree with an artifact directory outside it, local commands and no delegated writer, and writes nothing to the main tree.
- `worktree-environment-proof`: At setup establish the command's environment without the parent's source and prove the command responds to a small real change in the worktree, with the tree proved back; otherwise do not start.
- `read-trail-first`: Read the trail before each attempt and retry nothing it already rejected.
- `unexplained-change-stop`: Store branch, HEAD and a tree id taken with a temporary index in each row, and stop touching nothing when the state before an iteration differs from the last row.
- `bounded-background-wait`: Wait on a command in the background with a finite lifetime and its completion notice, or in the foreground; with neither available take the stopped-waiting exit.
- `smallest-evidenced-change`: Each iteration makes the smallest change the evidence justifies and checks the predicate on it.
- `deterministic-gates-every-run`: Make every automated run pass the project's deterministic gates, such as types, lint and tests, before its result moves on.
- `revert-ineffective-experiments`: Remove your own ineffective experimental edits, preserving all other work.
- `row-then-checkpoint`: Finish keep or discard and prove the state first, then append the row, then write the checkpoint naming it; a row past the checkpoint is an incomplete attempt.
- `discovery-scope-split`: Fix a discovery only when the predicate cannot be met without it or the request names it; record the rest as a linked bead or in the reply, unfixed, granting no standing scope.
- `limit-bounded-hold`: Never relax the predicate; a limit stops new work even with an idea left, and the reply names that idea.
- `category-pivot`: A plateau is not a stop: change category and reread the source; a dead end is three iterations with no movement after that, and no further approach statable in one sentence.
- `autonomous-closing-settle`: A closing return reconciles the checkpoint with its row, names a half iteration and any running command, leaves them out of the result, and takes the result from the checkpoint.
- `autonomous-closeout`: On every exit close the card and timer, write the patch from the base tree to the checkpoint's tree and keep the folder when stated unattended, run the trail's audit and review, and name what changed, what was discarded, each deferred discovery and what still runs.
- `cold-automated-review-run`: Have a separate run read the diff without the author's context, against the codebase's standards and the originating ticket.
<!-- /registry:generated traits -->

<!-- registry:generated lineage -->
- **cursor_plugins:playbook:pstack/skills/poteto-mode/playbooks/autonomous-run** `pstack/skills/poteto-mode/playbooks/autonomous-run.md` @ 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe
  - merged from: reference_harnesses/cursor_plugins/pstack/skills/poteto-mode/playbooks/autonomous-run.md
  - modified: Mid-run discoveries follow the scope rule (map 7.1, item 1): in scope only when the predicate cannot be met without the fix or the request names it; the rest go to a linked bead or the reply, unfixed.
  - modified: land runs once, at the end, on an attended Met only.
  - modified: A fixed stop order: predicate met, a limit, a dead end. A limit stops new work even with an idea left, and a dead end has a stated test.
  - modified: A stated unattended run is isolated in its own worktree, with no delegated writer, and leaves a patch and the folder aside; a discarded candidate is saved as a patch on every path.
  - dropped: Cursor's /loop: a tool name in a playbook, against ruling 12's point that playbooks name the outcome. revisit_when: never for the name; wake's vendor files hold the tools.
  - dropped: The watcher subagent: a bounded background command and its completion notice replace it, and no way to wait gives Stopped, waiting. revisit_when: real sessions show notices do not arrive.
  - dropped: The heartbeat and its use as a fallback: one closing timer replaces it; a lost notice waits for the deadline, and no timer means no reply is promised. revisit_when: a real night shows runs stopping early.
  - dropped: AskQuestion: not a tool every runtime has, and nobody answers an unattended run; an open question goes to the trail and the reply.
  - dropped: Per-iteration commits: the loop commits nothing, so a discard stays simple and land keeps its authority gate.
  - dropped: Out-of-band pull requests: publishing needs authority, and out-of-scope discoveries stay unfixed.
  - dropped: 'Do not park for the human': a step needing authority the request did not give is not taken.
- **mattpocock_skills:skill:skills/in-progress/software-factory#deterministic-gates-every-run** `skills/in-progress/software-factory/SKILL.md` @ 4ae2317ddb22b046e26455e4f9c9b3aaaf62212d
- **mattpocock_skills:skill:skills/in-progress/software-factory#cold-automated-review-run** `skills/in-progress/software-factory/SKILL.md` @ 4ae2317ddb22b046e26455e4f9c9b3aaaf62212d
- **mattpocock_skills:skill:skills/in-progress/software-factory#human-reads-before-merge** `skills/in-progress/software-factory/SKILL.md` @ 4ae2317ddb22b046e26455e4f9c9b3aaaf62212d
- **mattpocock_skills:skill:skills/in-progress/software-factory#question-task-trigger** `skills/in-progress/software-factory/SKILL.md` @ 4ae2317ddb22b046e26455e4f9c9b3aaaf62212d
- **mattpocock_skills:skill:skills/in-progress/software-factory#question-task-effects** `skills/in-progress/software-factory/SKILL.md` @ 4ae2317ddb22b046e26455e4f9c9b3aaaf62212d
- **mattpocock_skills:skill:skills/in-progress/software-factory#question-task-successor** `skills/in-progress/software-factory/SKILL.md` @ 4ae2317ddb22b046e26455e4f9c9b3aaaf62212d
- **mattpocock_skills:skill:skills/in-progress/software-factory#question-human-reentry** `skills/in-progress/software-factory/SKILL.md` @ 4ae2317ddb22b046e26455e4f9c9b3aaaf62212d
- **mattpocock_skills:skill:skills/in-progress/software-factory#question-duplicate-runs** `skills/in-progress/software-factory/SKILL.md` @ 4ae2317ddb22b046e26455e4f9c9b3aaaf62212d
- **mattpocock_skills:skill:skills/in-progress/software-factory#question-source-dedupe** `skills/in-progress/software-factory/SKILL.md` @ 4ae2317ddb22b046e26455e4f9c9b3aaaf62212d
- **mattpocock_skills:skill:skills/in-progress/software-factory#design-done-all-answered** `skills/in-progress/software-factory/SKILL.md` @ 4ae2317ddb22b046e26455e4f9c9b3aaaf62212d
<!-- /registry:generated lineage -->

<!-- registry:generated history -->
- `2026-12-12` **update** (2026-12-12-pre-publish-overhaul:006): Bead cr-r2pa.2.16 (2026-12-12): delegate attendance classification, unattended critical-question queuing and non-critical settling to mvp-mode's canonical Atte…
- `2026-12-11` **update** (2026-12-11-adlc-placement:004): Placed as playbook-autonomous-run at engineering · X · Coordination; secondary Continuity (ADLC change 1): its outcome is a run driven by repeated attempts to …
- `2026-12-10` **update** (2026-12-10-review-rule-r6:001): Round 6 (cr-r2pa.3.30): as round 5 (a review gate that cannot close takes precedence over every other stop reason and the reply carries the exit it replaced), …
- `2026-12-10` **update** (2026-12-10-review-rule-r5:002) *(superseded)*: Round 5 (cr-r2pa.3.30): a review gate that cannot close takes precedence over every other stop reason (limit, dead end, Met); the exit table puts that row firs…
- `2026-12-10` **update** (2026-12-10-review-rule-r4:003): Round 4 (cr-r2pa.3.30): a review gate that cannot close makes the exit Stopped, verification incomplete, never Met, whatever the predicate gave; the exit table…
- `2026-12-10` **update** (2026-12-10-review-rule-r3:006): Round 3 (cr-r2pa.3.30): step 6 applies the router's review gate per retained unit; the closeout cold read counts for a unit only when it meets the gate's per-u…
- `2026-12-10` **update** (2026-12-10-review-rule-r2:005): Round 2 (cr-r2pa.3.30): retained non-trivial work gets the router's review before it is called finished; the closeout critic's cold read counts when it covers …
- `2026-12-08` **update** (2026-12-08-playbook-metadata:001): Owner ruling 2026-12-08 (bead cr-r2pa.3.25): the playbook's metadata (trigger, traits, steps, with its comments) moved unchanged from the file's leading block …
- `2026-11-27` **update** (2026-11-27-prose-pass:001): Prose revision pass (bead cr-r2pa.3.4; owner ruling 2026-11-27 approving the ruling sheet as recommended). Wording, exits, conditions and routing lines revised…
- `2026-11-12` **adopt** (2026-11-12-pocock-4ae2317-delivery:011): Completes pending 2026-11-09-pocock-4ae2317:034: design-done-all-answered is written at .claude/skills/mvp-mode/playbooks/autonomous-run.md:61, .claude/skills/…
- `2026-11-12` **adopt** (2026-11-12-pocock-4ae2317-delivery:010): Completes pending 2026-11-09-pocock-4ae2317:033: question-source-dedupe is written at .claude/skills/mvp-mode/playbooks/autonomous-run.md:62-63, .claude/skills…
- `2026-11-12` **adopt** (2026-11-12-pocock-4ae2317-delivery:009): Completes pending 2026-11-09-pocock-4ae2317:032: question-duplicate-runs is written at .claude/skills/mvp-mode/playbooks/autonomous-run.md:58-60, .claude/skill…
- `2026-11-12` **adopt** (2026-11-12-pocock-4ae2317-delivery:008): Completes pending 2026-11-09-pocock-4ae2317:031: question-human-reentry is written at .claude/skills/mvp-mode/playbooks/autonomous-run.md:56-57, .claude/skills…
- `2026-11-12` **adopt** (2026-11-12-pocock-4ae2317-delivery:007): Completes pending 2026-11-09-pocock-4ae2317:030: question-task-successor is written at .claude/skills/mvp-mode/playbooks/autonomous-run.md:55, .claude/skills/m…
- `2026-11-12` **adopt** (2026-11-12-pocock-4ae2317-delivery:006): Completes pending 2026-11-09-pocock-4ae2317:029: question-task-effects is written at .claude/skills/mvp-mode/playbooks/autonomous-run.md:53-54, .claude/skills/…
- `2026-11-12` **adopt** (2026-11-12-pocock-4ae2317-delivery:005): Completes pending 2026-11-09-pocock-4ae2317:028: question-task-trigger is written at .claude/skills/mvp-mode/playbooks/autonomous-run.md:51-52, .claude/skills/…
- `2026-11-12` **adopt** (2026-11-12-pocock-4ae2317-delivery:004): Completes pending 2026-11-09-pocock-4ae2317:020: human-reads-before-merge is written at .claude/skills/mvp-mode/playbooks/autonomous-run.md:38-40, .claude/skil…
- `2026-11-12` **adopt** (2026-11-12-pocock-4ae2317-delivery:003): Completes pending 2026-11-09-pocock-4ae2317:019: cold-automated-review-run is written at .claude/skills/mvp-mode/playbooks/autonomous-run.md:125-126, .claude/s…
- `2026-11-12` **adopt** (2026-11-12-pocock-4ae2317-delivery:002): Completes pending 2026-11-09-pocock-4ae2317:018: deterministic-gates-every-run is written at .claude/skills/mvp-mode/playbooks/autonomous-run.md:88-91, .claude…
- `2026-11-12` **update** (2026-11-12-pocock-4ae2317-delivery:001): Bead cr-r2pa.2.19, plan 53 (scratchpad/mvp-stack/53/plan.md): delivers ten pending adopts of round 2026-11-09-pocock-4ae2317 in their ruled words. steps diff: …
- `2026-11-11` **update** (2026-11-11-implement-playbook:005): Owner ruling N4 of 2026-11-11 (scratchpad/mvp-stack/13/owner-rulings-2026-11-05.md:126), plan 40 U2 (scratchpad/mvp-stack/40/plan.md): the routing note names a…
- `2026-11-09` **adopt-merged** (2026-11-09-pocock-4ae2317:100): Checkpoint at 4ae2317 for the owner's trait rulings: 11 adopt, 88 defer.
- `2026-11-09` **adopt** (2026-11-09-pocock-4ae2317:034) *(superseded)*: Owner ruling 2026-11-09: Prevents: A run started with one of its own answers missing, found out only when it matters. Lands in .claude/skills/mvp-mode/playbook…
- `2026-11-09` **adopt** (2026-11-09-pocock-4ae2317:033) *(superseded)*: Owner ruling 2026-11-09: Prevents: A repeated discovery filed as a second bead beside an open one. Lands in .claude/skills/mvp-mode/playbooks/autonomous-run.md…
- `2026-11-09` **adopt** (2026-11-09-pocock-4ae2317:032) *(superseded)*: Owner ruling 2026-11-09: Prevents: Two runs, or a run and another writer, changing the same work at once. Lands in .claude/skills/mvp-mode/playbooks/autonomous…
- `2026-11-09` **adopt** (2026-11-09-pocock-4ae2317:031) *(superseded)*: Owner ruling 2026-11-09: Prevents: A run that stops where no person will look, so its result waits unseen. Lands in .claude/skills/mvp-mode/playbooks/autonomou…
- `2026-11-09` **adopt** (2026-11-09-pocock-4ae2317:030) *(superseded)*: Owner ruling 2026-11-09: Prevents: An exit that hands work on to something nobody planned for. Lands in .claude/skills/mvp-mode/playbooks/autonomous-run.md, au…
- `2026-11-09` **adopt** (2026-11-09-pocock-4ae2317:029) *(superseded)*: Owner ruling 2026-11-09: Prevents: A run that writes somewhere nobody expected, such as the tracker or a file outside its folder. Lands in .claude/skills/mvp-m…
- `2026-11-09` **adopt** (2026-11-09-pocock-4ae2317:028) *(superseded)*: Owner ruling 2026-11-09: Prevents: A run whose start and restart nobody stated, so a stray notice or timer resumes it unnoticed. Lands in .claude/skills/mvp-mo…
- `2026-11-09` **adopt** (2026-11-09-pocock-4ae2317:020) *(superseded)*: Owner ruling 2026-11-09: Prevents: Automated work merging with nobody having read it. Lands in .claude/skills/mvp-mode/playbooks/autonomous-run.md, autonomous-…
- `2026-11-09` **adopt** (2026-11-09-pocock-4ae2317:019) *(superseded)*: Owner ruling 2026-11-09: Prevents: A run's diff reaching the person checked only against its own predicate and trail, never against the project's standards. La…
- `2026-11-09` **adopt** (2026-11-09-pocock-4ae2317:018) *(superseded)*: Owner ruling 2026-11-09: Prevents: An iteration kept because it met the predicate while it broke the project's own checks. Lands in .claude/skills/mvp-mode/pla…
- `2026-11-06` **update** (2026-11-06-renames:016): Owner ruling D of 2026-11-05 (scratchpad/mvp-stack/13/owner-rulings-2026-11-05.md), plan 14a U1. Prose names implement in place of execution; steps diff: no st…
- `2026-11-04` **adopt-merged** (2026-11-04-batch-4:003): Map 2.16 and the owner rulings of 2026-11-04: the exit-predicate loop, a playbook by a named exception to the composite test, delivering the map's adaptation.
- `2026-11-04` **add** (2026-11-04-batch-4:002): New playbook, owner rulings of 2026-11-04. Steps: (1) the exit predicate and limits; (2) an artifact directory outside the tree on every path, the isolation an…
<!-- /registry:generated history -->

<!-- registry:generated reviews -->
- [2026-11-06-upstream-mattpocock_skills-4ae2317.md](../../reviews/2026-11-06-upstream-mattpocock_skills-4ae2317.md)
<!-- /registry:generated reviews -->

<!-- registry:generated sources -->
- `cold-automated-review-run`:
  - `mattpocock_skills:skill:skills/in-progress/software-factory#cold-automated-review-run` (adopted at 4ae2317ddb22b046e26455e4f9c9b3aaaf62212d)
- `design-done-all-answered`:
  - `mattpocock_skills:skill:skills/in-progress/software-factory#design-done-all-answered` (adopted at 4ae2317ddb22b046e26455e4f9c9b3aaaf62212d)
- `deterministic-gates-every-run`:
  - `mattpocock_skills:skill:skills/in-progress/software-factory#deterministic-gates-every-run` (adopted at 4ae2317ddb22b046e26455e4f9c9b3aaaf62212d)
- `human-reads-before-merge`:
  - `mattpocock_skills:skill:skills/in-progress/software-factory#human-reads-before-merge` (adopted at 4ae2317ddb22b046e26455e4f9c9b3aaaf62212d)
- `question-duplicate-runs`:
  - `mattpocock_skills:skill:skills/in-progress/software-factory#question-duplicate-runs` (adopted at 4ae2317ddb22b046e26455e4f9c9b3aaaf62212d)
- `question-human-reentry`:
  - `mattpocock_skills:skill:skills/in-progress/software-factory#question-human-reentry` (adopted at 4ae2317ddb22b046e26455e4f9c9b3aaaf62212d)
- `question-source-dedupe`:
  - `mattpocock_skills:skill:skills/in-progress/software-factory#question-source-dedupe` (adopted at 4ae2317ddb22b046e26455e4f9c9b3aaaf62212d)
- `question-task-effects`:
  - `mattpocock_skills:skill:skills/in-progress/software-factory#question-task-effects` (adopted at 4ae2317ddb22b046e26455e4f9c9b3aaaf62212d)
- `question-task-successor`:
  - `mattpocock_skills:skill:skills/in-progress/software-factory#question-task-successor` (adopted at 4ae2317ddb22b046e26455e4f9c9b3aaaf62212d)
- `question-task-trigger`:
  - `mattpocock_skills:skill:skills/in-progress/software-factory#question-task-trigger` (adopted at 4ae2317ddb22b046e26455e4f9c9b3aaaf62212d)
<!-- /registry:generated sources -->

<!-- registry:generated declined -->
No declined traits recorded.
<!-- /registry:generated declined -->
