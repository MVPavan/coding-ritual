---
skill: playbook-autopilot-full
domain: engineering
stage: X
substage: Coordination
secondary: [Implementation, Integration]
family:
aliases: []
status: active
---
# playbook-autopilot-full

a set of settled beads (a feature, several, or an epic's features) handed over to build unattended, each on its own branch through one review to a merge-ready pull request, never merging; settled work built while the person is present is implement, merging or landing pull requests is shipping, driving one checkable condition by repeated attempts is autonomous-run, and a recurring, scheduled loop that drives one measured property through one pull request per run is control-loop.

**Boundary:** Builds a handed-over set of settled beads unattended, each on its own branch through one review to a merge-ready pull request, never merging; driving one checkable condition is autonomous-run, settled work built while the person is present is implement, and merging is shipping.

<!-- registry:generated traits -->
- `autopilot-delivery-grant`: Read the owner's go on named settled beads as authority, per feature that goes ahead, to branch off trunk, commit and push normally on that branch, open its pull request, write that pull request's body, comments and thread replies and post its verdict without asking, and as authority for nothing else.
- `gate-loosening-held`: Hold for the owner any change that loosens a gate, such as a skipped or soft-failed test, a raised budget, an allowlist entry, or a check removed or weakened in the gate's own configuration.
- `never-force-push`: Make no force-push in an unattended run, its own branches included: bring trunk in by merging it into the branch, rebase only before the branch's first push, and hold any rewrite of pushed history for the owner.
- `callee-bound-to-grant`: When a run calls another unit whose own grant reaches further (creating or mirroring issues, rerunning workflows, closing beads after a merge), run that unit bound to the run's grant and send every write beyond it to the owner as a held write.
- `settled-bead-intake`: Take into an unattended run only beads with acceptance and no open material question, labelling each other bead for the owner with its question and skipping it, and treating a request to state the plan as no go.
- `blocked-bead-waits`: In an unattended run, list every handed-over bead before filtering, leave unstarted each one a still-open bead blocks (one in the same run included), rechecking the whole rule on current edges and close reasons just before it starts, hold for the owner one whose code blocker (a feature, task or bug) closed without a merged pull request while a closed decision or closed human bead frees it, build the rest, and report each waiting or held bead with its blocker and that blocker's pull request, if any.
- `owner-sets-concurrency`: Propose running independent work in parallel or one at a time with evidence of independence (no blocking edge, no overlapping expected files), let the owner's go set the concurrency with one at a time as the default, and when the owner lowers it mid-run let running work finish its current task first.
- `active-run-marker`: Mark an unattended run active at intake by exclusively creating a marker file holding the run's id in the repository's common git directory, refusing to start while one exists, so a guard in every worktree can tell a run is on, and at exit remove it only while it still holds that run's id.
- `fresh-trunk-branch-per-feature`: Give each feature its own branch made from freshly fetched trunk in a worktree of its own, never stacked on another feature's branch, leaving the main checkout untouched.
- `push-after-each-task`: Push a feature's branch soon after it starts and after each finished task, leaving a resume line with the branch, the last pushed SHA and the next task on its bead, so a lost session loses at most one task.
- `task-loop`: Claim the exact task, implement in dependency order within owned paths, run applicable checks, and close with evidence and material limitations.
- `unit-bead-execution`: Run a bead that has children by draining them first, one ready direct child at a time, claiming the parent only for its aggregate verification and close, and run a phase stage with unit beads outside the contractor only after its trace permits it, handing off committed clean work before the next contractor stage.
- `confirmed-cause-fix`: Fix a failure only for a cause its diagnosis confirmed.
- `regression-proof-and-rerun`: Prove a fix with a regression check when one is feasible, then rerun the original failing scenario.
- `attempt-log`: Record each debugging attempt as hypothesis, change and result.
- `two-failure-stop`: After two failed fixes, stop and bring the attempt log to whoever started the task before trying another.
- `finding-adjudication`: Verify each incoming review finding against requirements, code and primary evidence before acting, and give each a visible disposition: fix a confirmed in-scope defect, answer an incorrect one with a retained ruling, record an out-of-scope follow-up.
- `no-reused-implementer`: Give each ticket, and the closing round of review fixes, a newly started implementer rather than one that already finished other work.
- `run-owned-review-loop`: Build each bead with implement's Task loop run as the delivery run's own step rather than the implement playbook called whole, leaving out implement's per-unit review loop because the feature's one review and the re-checks of later heads replace it, unless the bead itself requires another review.
- `commit-time-checks`: Run formatting of staged files, then the type check, then the tests in a pre-commit hook.
- `cheap-checks-first`: Order commit-time checks with cheap staged-only work first and whole-project checks after.
- `committed-tree-check`: Run commit-time checks only when the working tree holds what the commit will hold as far as the checks read it, refusing when a staged path has unstaged changes or, with a whole-project check due, when any unstaged or untracked change exists.
- `unscripted-checks-noted`: Before each commit, do the checks the project's gate file names as not scriptable, from its verification guide, and note each result on the bead.
- `gate-file-first`: Stop at a project's first commit when it has no commit-gate file, draft one from its verification guide with every scriptable check as a command, and resume only on the owner's approval.
- `scrap-on-repeated-friction`: Discard a sketch when implementation repeatedly shows a pattern that it is wrong, such as recurring workarounds, special-case branches, type escape hatches or repeated deviations, and not on isolated problems.
- `code-ready-trunk-merge`: Merge freshly fetched trunk into a finished feature's branch before its pull request and review, committing the merge through the commit checks and pushing it normally, so the checks and the review run on the base it lands on.
- `checks-on-integrated-tree`: Run the project's checks on the exact tree about to be integrated, and offer or make no integration until they pass, showing the failures when they do not.
- `push-and-open-pr`: Finish a branch by pushing it with upstream tracking and opening a pull request against its base with the forge's tooling, reporting the pull request's address.
- `review-once-per-feature`: Give each feature one full independent review at its code-ready head and a verdict for every later head's tree: one re-check for a trunk merge, a conflict fix or a minor fix, a re-check confirming only that the diff touches prose for a wording-only change, and a full review again only for new behaviour or a large new diff.
- `independent-user-run-verdict`: Before a pull request lands, have a verifier that did not write it run the change as a user would against its base and return PASS, PASS+NOTES or FAIL bound to the tree and head SHA it ran on, counting green checks or an approving bot review as no verdict.
- `verdict-on-pr-and-bead`: Post each verifier verdict, from a file, both as a comment on the pull request and as a comment on its bead.
- `verdict-reuse-on-tree`: Reuse an earlier verdict only when its record names the tree it ran on and the independent reviewer, and that tree equals the current head's tree, and otherwise verify again.
- `shown-problem-blocks`: Block a change only for a problem shown by a failing run at its head or a document line it made wrong, or a base problem it copies or newly reaches, and file every other finding as a follow-up.
- `held-write-stop`: When a piece of work's next write is one the owner holds, stop that piece at it, keep its branch and state, and list the write for the owner while other work goes on.
- `foreign-push-stop`: Before each push compare the remote branch tip with the SHA this run last pushed, and stop that branch's work and report it when the branch holds a push this run did not make.
- `rejected-push-investigation`: When a push is rejected, find out why before anything else, and force-push only when the person explicitly asks for it.
- `owner-stop-zero-writes`: On the owner's stop, finish no step and start none, make no further write to a branch, the forge or the tracker, pass the same order to every worker, and report where each piece of work stands.
- `keep-worktree-until-landed`: Keep a branch's worktree while its pull request is open, because review fixes are made there, and remove it only once the work has landed.
- `autopilot-closeout`: On every exit of an unattended delivery run, release the claims it took, leave a resume line on each unfinished bead, and release the run marker last when this run took it; after the owner's stop, only release the marker.
<!-- /registry:generated traits -->

<!-- registry:generated lineage -->
- **cursor_plugins:skill:pstack/skills/architect#scrap-on-repeated-friction** `pstack/skills/architect/SKILL.md` @ 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe
- **mattpocock_skills:skill:skills/misc/setup-pre-commit#commit-time-checks** `skills/misc/setup-pre-commit/SKILL.md` @ 4ae2317ddb22b046e26455e4f9c9b3aaaf62212d
- **mattpocock_skills:skill:skills/misc/setup-pre-commit#cheap-checks-first** `skills/misc/setup-pre-commit/SKILL.md` @ 4ae2317ddb22b046e26455e4f9c9b3aaaf62212d
- **superpowers:skill:skills/finishing-a-development-branch#checks-on-integrated-tree** `skills/finishing-a-development-branch/SKILL.md` @ 44c9b2d6e889982ac18c27d05a19fefe335194e1
- **superpowers:skill:skills/finishing-a-development-branch#push-and-open-pr** `skills/finishing-a-development-branch/SKILL.md` @ 44c9b2d6e889982ac18c27d05a19fefe335194e1
- **superpowers:skill:skills/finishing-a-development-branch#keep-worktree-until-landed** `skills/finishing-a-development-branch/SKILL.md` @ 44c9b2d6e889982ac18c27d05a19fefe335194e1
- **superpowers:skill:skills/finishing-a-development-branch#rejected-push-investigation** `skills/finishing-a-development-branch/SKILL.md` @ 44c9b2d6e889982ac18c27d05a19fefe335194e1
- **cursor_plugins:playbook:pstack/skills/poteto-mode/playbooks/autopilot-full** `pstack/skills/poteto-mode/playbooks/autopilot-full.md` @ 2776ddd2355d6d6c8747d3964600f28daf62f049
  - merged from: reference_harnesses/cursor_plugins/pstack/skills/poteto-mode/playbooks/autopilot-full.md
  - modified: Rides on Beads and the implement playbook: intake takes only settled beads, an open question is labelled human and skipped, and each bead is built with implement's Task loop run as this playbook's own step, without implement's per-unit review, with delegation choosing workers; the feature's one review replaces the per-unit review.
  - modified: Concurrency is the owner's per-run choice (answer 1): intake states independence with evidence and proposes; the owner's go sets it, one at a time by default, lowered mid-run after the current task; parallel features each get a worktree off fresh trunk and a worker, shared state per principle-separate-before-serializing-shared-state.
  - modified: A commit gate at every commit point (answer 2): a script beside the playbook runs the project's gate file as the commit holds it, staged checks then project checks, cheapest first, refusing a tree or gate file that differs from the commit; manual checks from the verification guide, noted on the bead.
  - modified: A branch guard hook during a run only (answer 3), switched on by a marker in the common git dir that the run creates exclusively and releases only while it holds the run's id.
  - modified: One review per feature at its code-ready head on its pull request (cr-0qcj), from another model family through delegation, recorded as Shipping records a verdict so Shipping can reuse it; every later head's tree gets a verdict sized by the change as upstream, a wording-only change a re-check confirming prose only, and merge-ready needs a usable verdict for the current tree.
  - modified: Owner holds: AGENTS.md's standing-grant list, plus merging, closing an epic, history rewrites, forge writes outside the grant and gate loosening; no force-push at all, trunk brought in by a merge; pr and babysit run bound to the grant (no issue created or mirrored, no workflow rerun, no closeout write); a foreign or rejected push stops that feature.
  - modified: A friction pattern stops the feature for the owner (scrap-on-repeated-friction); finishing pushes and opens the pull request, cleanup after a merge through worktree-cleanup, discards held (answer 4).
  - dropped: Cloud-agent owners, one per pull request: delegation picks workers. revisit_when: never for the vendor.
  - dropped: The owner merges and the merge-time rebase rules (step 5): merging is held for the owner and Shipping owns the trunk check and the merge. revisit_when: the owner grants merging.
  - dropped: The root countersigns gate loosening (step 6): there is no root above the owner; loosening is held for the owner.
  - dropped: The hourly loop audit of stuck agents and the catch-up skill: delegates run in the foreground and are judged by their commits; the reply contract replaces the catch-up. revisit_when: background delegates enter our toolchain.
  - dropped: Origin forge, Graphite, the slop and comment passes and the control skills: gh only, unslop for prose, the project's own way of running the change.
  - dropped: The decision trail in the root's store: the bead's resume line and notes carry the trail.
- **cursor_plugins:playbook:pstack/skills/poteto-mode/playbooks/autopilot-stack** `pstack/skills/poteto-mode/playbooks/autopilot-stack.md` @ 2776ddd2355d6d6c8747d3964600f28daf62f049
  - merged from: reference_harnesses/cursor_plugins/pstack/skills/poteto-mode/playbooks/autopilot-stack.md
  - modified: Stop at verified, never merge (override 1): already Autopilot-full's own rule; each feature ends at a merge-ready pull request and merging is held for the owner, done by Shipping on the owner's word (P:2, P:57-58, P:71-77, P:210-214). Nothing added for it.
  - modified: The reply lists each pull request with its verdict instead of what merged: already Autopilot-full's reply (P:246-248).
  - modified: A dependent feature waits instead of stacking: intake lists every handed-over bead first; one blocked by a still-open bead, one of the same run included, is not started and the run builds the rest; it starts in a later run from a trunk that holds its blocker. A code blocker (a feature, task or bug) closed without a merged pull request in its close reason (wontfix, a duplicate, by hand) holds the dependent for the owner with the human label and a comment; a closed decision or closed human bead frees it, as Beads intends. Judged per bead by two checks, bd ready --limit 0 listing it (inherited blocks included) and bd show on it and its ancestors finding the blocking edges, each closed code blocker then read by its own id (bd show <id> --json, its close_reason), and the whole rule rerun just before each feature's branch, worker and claim; a feature's own child tasks keep step 3's order (P:90-120).
  - modified: Every exit's reply lists each bead not started at steps 1-2 and why, one requirement above the exit variants: its blocker and that blocker's pull request if any, or else the actual reason (no acceptance, an open question, claimed by another actor, deferred); Partly finished once a feature started, Not started when none did, and when nothing can start at intake the run replies before taking its marker (P:241-260, P:90-117).
  - modified: Each feature's pull request targets trunk: opened with --base <trunk>, its base read back before any verdict, a different base stopping the feature (P:188-195); stacking's other base is never set.
  - dropped: Stacking (override 2): a dependent pull request based on its parent's branch, rebased onto it, restacked when the parent gets a new head, with a verdict kept across a restack by patch-id. Beads blocking edges hold the dependent until its blocker closes; a blocker delivered by pull request closes only after that merge, and a closed decision or closed human bead frees its dependent without one, so stacking would add parent merges, a re-check after each and retargeting only to start earlier, and a run never force-pushes (P:78-80), which rules out rebasing a pushed child. Owner answer 2026-11-24. revisit_when: the owner wants dependent features built before their blockers merge.
  - dropped: A separate playbook and a stacks reference: the router has a called playbook run whole, so an override playbook cannot reshape Autopilot-full's steps; the one rule lives in Autopilot-full.
  - dropped: Naming the playbook in every loop tick's prompt: a run here is one session following one playbook, with no timed ticks.
<!-- /registry:generated lineage -->

<!-- registry:generated history -->
- `2026-12-12` **update** (2026-12-12-review-gate-trivial-decouple:008): Owner ruling (cr-r2pa.3.37, 2026-12-12): clarify that step 7 feature review stands in for both step-3 task-bead commits and verified step-6 integration-repair …
- `2026-12-11` **update** (2026-12-11-adlc-placement:005): Placed as playbook-autopilot-full at engineering · X · Coordination; secondary Implementation, Integration (ADLC change 1): its outcome is many beads carried u…
- `2026-12-10` **update** (2026-12-10-review-rule-r4:004): Round 4 (cr-r2pa.3.30), owner ruling: step 3 points to the router's review gate and its named exception (step 7's feature review stands in for the task beads' …
- `2026-12-09` **update** (2026-12-09-delegation-rule:005): Owner ruling 2026-12-09 (decision bead cr-r2pa.3.27, supersedes R15; council consolidation scratchpad/council/delegation-rule/consolidation.md), built under cr…
- `2026-12-08` **update** (2026-12-08-playbook-metadata:002): Owner ruling 2026-12-08 (bead cr-r2pa.3.25): the playbook's metadata (trigger, traits, steps, with its comments) moved unchanged from the file's leading block …
- `2026-11-27` **update** (2026-11-27-prose-pass:002): Prose revision pass (bead cr-r2pa.3.4; owner ruling 2026-11-27 approving the ruling sheet as recommended). Wording, exits, conditions and routing lines revised…
- `2026-11-25` **update** (2026-11-25-repo-routes:002): Bead cr-e0a, unit U8: references to workshop-only overlay files under .repo-context/ are marked (if present) so the playbook reads correctly in a repository wi…
- `2026-11-24` **adopt-merged** (2026-11-24-autopilot-stack:002): Map 2.19 (remedy: a branch of Autopilot-full, not a playbook that overrides it) and the owner answer of 2026-11-24 on the adaptation proposal (option 1b, no st…
- `2026-11-24` **update** (2026-11-24-autopilot-stack:001): Owner answer 2026-11-24 on the Autopilot-stack proposal (option 1b, no stacking), with the coordinator's rulings on two critic rounds. steps diff: autopilot-fu…
- `2026-11-23` **adopt-merged** (2026-11-23-autopilot-full:026): Map 2.18 and the owner rulings of 2026-11-20 (ride on Beads and the implement playbook; grant: commit, push a working branch and open a pull request without as…
- `2026-11-23` **adopt-merged** (2026-11-23-autopilot-full:024): Checkpoint at 44c9b2d after this round's trait rulings (14 traits: 7 adopt, 7 reject), owner rulings 2026-11-22 (rejections re-review, bead cr-r2pa.3.3: Autopi…
- `2026-11-23` **adopt** (2026-11-23-autopilot-full:013): Delivered by cr-p3em.4: a rejected push stops the feature, and the run finds out why (the remote moved, a hook or a rule refused) and reports it, never forcing…
- `2026-11-23` **adopt** (2026-11-23-autopilot-full:012): Delivered by cr-p3em.4: the closeout keeps each feature's worktree and branch while its pull request is open, because review fixes land there, and after a merg…
- `2026-11-23` **adopt** (2026-11-23-autopilot-full:011): Delivered by cr-p3em.4: the branch's first push sets upstream tracking (git push -u origin <branch>, .claude/skills/mvp-mode/playbooks/autopilot-full.md:104-11…
- `2026-11-23` **adopt** (2026-11-23-autopilot-full:010): Delivered by cr-p3em.4: trunk is merged into a feature's branch, the staged merge is gated (never refused as empty), its manual checks done before the commit, …
- `2026-11-23` **adopt** (2026-11-23-autopilot-full:009) *(superseded)*: Owner rulings 2026-11-22 (rejections re-review, bead cr-r2pa.3.3) and 2026-11-23 (answer 4): adopted into the Autopilot-full playbook, which owns finishing a b…
- `2026-11-23` **adopt** (2026-11-23-autopilot-full:008) *(superseded)*: Owner rulings 2026-11-22 (rejections re-review, bead cr-r2pa.3.3) and 2026-11-23 (answer 4): adopted into the Autopilot-full playbook, which owns finishing a b…
- `2026-11-23` **adopt** (2026-11-23-autopilot-full:007) *(superseded)*: Owner rulings 2026-11-22 (rejections re-review, bead cr-r2pa.3.3) and 2026-11-23 (answer 4): adopted into the Autopilot-full playbook, which owns finishing a b…
- `2026-11-23` **adopt** (2026-11-23-autopilot-full:006) *(superseded)*: Owner rulings 2026-11-22 (rejections re-review, bead cr-r2pa.3.3) and 2026-11-23 (answer 4): adopted into the Autopilot-full playbook, which owns finishing a b…
- `2026-11-23` **adopt** (2026-11-23-autopilot-full:005): Delivered by cr-p3em.4: the commit gate runs the staged-file checks first, then the whole-project checks, each list in the gate file's order, cheapest first, a…
- `2026-11-23` **adopt** (2026-11-23-autopilot-full:004): Delivered by cr-p3em.4 (owner rulings 2026-11-22 and 2026-11-23, answer 2: hybrid gate, script first): every commit a run makes, a worker's included, at every …
- `2026-11-23` **adopt** (2026-11-23-autopilot-full:003): Delivered by cr-p3em.4 (owner ruling 2026-11-22, rejections re-review, bead cr-r2pa.3.3): a pattern that shows a feature's sketch is wrong (the same workaround…
- `2026-11-23` **add** (2026-11-23-autopilot-full:001): New playbook, owner rulings of 2026-11-20 (2026-11-20-deferred-playbooks:005) and 2026-11-23 (answers on the adaptation proposal), decision cr-0qcj, and the co…
- `2026-11-22` **adopt-merged** (2026-11-22-rejects-review:061): Checkpoint at 4ae2317 for the effective trait rulings after the 2026-11-22 rejections re-review: 2 adopt, 8 reject (pending adopts count as adopt, README §5b);…
- `2026-11-22` **adopt** (2026-11-22-rejects-review:036) *(superseded)*: Owner ruling 2026-11-22 (conversation), rejections re-review, bead cr-r2pa.3.3. Adopted, pending cr-p3em.4: with commit-time-checks, into the same playbook: th…
- `2026-11-22` **adopt** (2026-11-22-rejects-review:035) *(superseded)*: Owner ruling 2026-11-22 (conversation), rejections re-review, bead cr-r2pa.3.3. Adopted, pending cr-p3em.4: into the Autopilot-full playbook that bead builds (…
- `2026-11-22` **adopt** (2026-11-22-rejects-review:034) *(superseded)*: Owner ruling 2026-11-22 (conversation), rejections re-review, bead cr-r2pa.3.3. Adopted, pending cr-p3em.4: into the Autopilot-full playbook that bead builds (…
<!-- /registry:generated history -->

<!-- registry:generated reviews -->
None yet.
<!-- /registry:generated reviews -->

<!-- registry:generated sources -->
- `cheap-checks-first`:
  - `mattpocock_skills:skill:skills/misc/setup-pre-commit#cheap-checks-first` (adopted at 4ae2317ddb22b046e26455e4f9c9b3aaaf62212d)
- `checks-on-integrated-tree`:
  - `superpowers:skill:skills/finishing-a-development-branch#checks-on-integrated-tree` (adopted at 44c9b2d6e889982ac18c27d05a19fefe335194e1)
- `commit-time-checks`:
  - `mattpocock_skills:skill:skills/misc/setup-pre-commit#commit-time-checks` (adopted at 4ae2317ddb22b046e26455e4f9c9b3aaaf62212d)
- `keep-worktree-until-landed`:
  - `superpowers:skill:skills/finishing-a-development-branch#keep-worktree-until-landed` (adopted at 44c9b2d6e889982ac18c27d05a19fefe335194e1)
- `push-and-open-pr`:
  - `superpowers:skill:skills/finishing-a-development-branch#push-and-open-pr` (adopted at 44c9b2d6e889982ac18c27d05a19fefe335194e1)
- `rejected-push-investigation`:
  - `superpowers:skill:skills/finishing-a-development-branch#rejected-push-investigation` (adopted at 44c9b2d6e889982ac18c27d05a19fefe335194e1)
- `scrap-on-repeated-friction`:
  - `cursor_plugins:skill:pstack/skills/architect#scrap-on-repeated-friction` (adopted at 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe)
<!-- /registry:generated sources -->

<!-- registry:generated declined -->
No declined traits recorded.
<!-- /registry:generated declined -->
