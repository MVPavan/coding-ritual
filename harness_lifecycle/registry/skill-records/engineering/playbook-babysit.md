---
skill: playbook-babysit
domain: engineering
stage: Delivery
substage: Integration
secondary: []
family:
aliases: []
status: active
---
# playbook-babysit

open pull requests (one or a stack) to watch until merge-ready, their review threads to answer, or a check on whether they are green ("babysit this", "get it green"); it never merges: a request to merge, land or ship them is shipping.

**Boundary:** Gets open pull requests merge-ready (watches checks, answers review threads, reports green) and never merges; merging, landing or shipping them is shipping.

<!-- registry:generated traits -->
- `declared-watch-mode`: Declare one watch mode before the first read of a pull request (drive to merge-ready, background without pushing, threads-only, or a one-pass check, which small or documentation-only pull requests get), defaulting to drive.
- `merge-frontier-only`: Work only the lowest unmerged pull request of a stack, reading and batching upstack threads but never fixing upstack at the cost of restarting the frontier's checks.
- `stack-topology-frozen`: While watching pull requests, never retarget a base, rebase or force-push, and report a conflict, a stale base or a fix whose owner merged, with the branch that needs it.
- `babysit-push-reply-grant`: In a watch that drives to merge-ready or answers threads, push fix commits to the pull request's own branch and reply on its review threads without asking each time, and nothing more.
- `babysit-never-merges`: Treat a watch as granting no merge, queued or automatic, and send a request to merge to the landing playbook as the next step.
- `full-pr-url`: Give each pull request link as its full web address in the forge's public form.
- `stack-wide-claim`: Lock a watched stack with one claim on the bead the stack implements, found the same way from any entry pull request, stopping a run that would change anything when it finds no bead or another actor holds the claim, and releasing only a claim this run took.
- `positive-readiness-predicate`: Call a pull request ready only when it reads open and not a draft, approved or needing no review, with required checks passing, a clean merge state and every review thread resolved across all pages, counting unknown or unavailable data as not ready.
- `conflicts-threads-ci-order`: Work a pull request's blockers as conflicts, then review threads, then checks, batching every known fix into one push.
- `conflicted-frontier-stop`: Stop work on a conflicted frontier pull request after naming the branch to rebase and the sweep of trunk for new callers that the rebase must include.
- `owning-pr-red-first-fix`: Fix a confirmed review finding with a failing check first, in the lowest pull request whose code it concerns, never at the tip, and report one whose owning pull request has merged.
- `high-impact-finding-escalation`: Send a review finding that plausibly touches security, authentication, billing, data or migrations, or that stays materially ambiguous, to the owner instead of dismissing it.
- `ci-classified-before-rerun`: Classify a failing check before any rerun: flake or infrastructure earns one fresh run, an identical second failure is read in its logs, a failure outside the diff is checked as a stale base, and only a failure in the diff's own code gets a fix.
- `full-workflow-rerun-grant`: Allow one fresh full run of a failing workflow per failure classified as flake or infrastructure, never a single-job retry, and only in a watch that may change the forge.
- `edit-pass-before-posting`: Pass text an agent posts for people to read, such as review replies and pull-request comments, through an edit for machine-written patterns after it is drafted and before it is posted.
- `reply-from-file`: Write every published reply or comment body to a file and publish it from that file, never interpolating its text into a command.
- `thread-replies-confirmed`: Reply on each review thread through the forge's thread-reply endpoint, then read the threads back and record which received replies and which still await resolution.
- `bounded-background-wait`: Wait on a command in the background with a finite lifetime and its completion notice, or in the foreground; with neither available take the stopped-waiting exit.
- `event-wait-with-fresh-read`: Wait on running checks with the forge's checks watch and on any other forge event with a fixed-interval bounded wait, reading the forge afresh on every notice or timeout before acting.
- `babysit-closeout`: On every exit of a pull-request watch, release the claim unless the watch continues, and sweep the run's thread decisions once, proposing any recurring dismissal pattern as a lesson.
<!-- /registry:generated traits -->

<!-- registry:generated lineage -->
- **cursor_plugins:playbook:pstack/skills/poteto-mode/playbooks/babysit** `pstack/skills/poteto-mode/playbooks/babysit.md` @ 2776ddd2355d6d6c8747d3964600f28daf62f049
  - merged from: reference_harnesses/cursor_plugins/pstack/skills/poteto-mode/playbooks/babysit.md
  - modified: gh is the only forge; readiness is read from gh pr view (state, mergeable, mergeStateStatus, reviewDecision, baseRefName) and gh pr checks, with no watcher script.
  - modified: Waiting is a bounded background gh pr checks --watch with the platform's notice; wake only for a deadline the request names.
  - modified: One babysitter per stack is the bead's claim.
  - modified: Review comments go through review in feedback mode; real findings are fixed red-first through tdd; replies are written to a file and published from it.
  - modified: Owner grant (answer 1): in drive and threads-only, push fix commits to the pull request's own branch and reply on its threads without asking each time; never merge, rebase or force-push.
  - modified: A recurring dismissal pattern is proposed as a lesson where AGENTS.md sends lessons, in place of a shared bot rubric.
  - dropped: The Origin forge and Graphite: gh only. revisit_when: a project uses another forge.
  - dropped: The watch-pr script, its verdict names (READY, WAITING, ADVANCE, COMPLETE) and the frozen queued-stack list: the forge's own state replaces them. revisit_when: a project needs merge-queue watching.
  - dropped: The loop command: a bounded background wait replaces it (ruling 12).
  - dropped: The sanctioned follow-up pull request when a fix's owner has merged: opening one is outside the owner's grant, so it is reported. revisit_when: the owner widens the grant.
  - dropped: Bot pass counts and leaning toward dismissal from the third pass: bot-specific. revisit_when: a review bot runs on our pull requests.
  - dropped: Autopilot owners rebasing their own branch: the Autopilot playbooks are not built yet. revisit_when: they are built.
- **cursor_plugins:skill:pstack/skills/poteto-mode#draft-without-machine-patterns** `pstack/skills/poteto-mode/SKILL.md` @ 2776ddd2355d6d6c8747d3964600f28daf62f049
- **cursor_plugins:skill:pstack/skills/poteto-mode#full-pr-url** `pstack/skills/poteto-mode/SKILL.md` @ 2776ddd2355d6d6c8747d3964600f28daf62f049
- **cursor_plugins:skill:pstack/automations/benny/skills/reproduce-and-fix-issues#full-pr-url** `pstack/automations/benny/skills/reproduce-and-fix-issues/SKILL.md` @ 2776ddd2355d6d6c8747d3964600f28daf62f049
<!-- /registry:generated lineage -->

<!-- registry:generated history -->
- `2026-12-12` **update** (2026-12-12-review-gate-trivial-decouple:004): Owner ruling (cr-r2pa.3.37, 2026-12-12): align CI-fix gating in drive with the router review gate (closed or exempt) and make explicit the router review-pendin…
- `2026-12-11` **update** (2026-12-11-adlc-placement:006): Placed as playbook-babysit at engineering · Delivery · Integration (ADLC change 1): its outcome is open PRs made merge-ready (checks green, threads answered), …
- `2026-12-10` **update** (2026-12-10-review-gate-wiring-r2:007): cr-r2pa.3.38 recheck Unit 3 finding 7: babysit#6's land call adds the closed review gate for a non-trivial CI fix in drive; the thread-fix path is unchanged. M…
- `2026-12-10` **update** (2026-12-10-review-gate-babysit:001): cr-r2pa.3.38: in drive, a verified non-trivial CI fix passes the router's review gate before land and push (thread fixes answer the pull request's own reviewer…
- `2026-12-08` **update** (2026-12-08-playbook-metadata:003): Owner ruling 2026-12-08 (bead cr-r2pa.3.25): the playbook's metadata (trigger, traits, steps, with its comments) moved unchanged from the file's leading block …
- `2026-11-27` **update** (2026-11-27-prose-pass:003): Prose revision pass (bead cr-r2pa.3.4; owner ruling 2026-11-27 approving the ruling sheet as recommended). Wording, exits, conditions and routing lines revised…
- `2026-11-23` **adopt** (2026-11-23-adoptions-batch-1:014): Owner ruling 2026-11-22 (conversation), rejections re-review, bead cr-r2pa.3.3; delivered by cr-r2pa.3.10. The same trait and delivery as poteto-mode's full-pr…
- `2026-11-23` **adopt** (2026-11-23-adoptions-batch-1:013): Owner ruling 2026-11-22 (conversation), rejections re-review, bead cr-r2pa.3.3; delivered by cr-r2pa.3.10. Babysit names each pull request by its full web addr…
- `2026-11-23` **adopt** (2026-11-23-adoptions-batch-1:012): Owner ruling 2026-11-22 (conversation), rejections re-review, bead cr-r2pa.3.3; delivered by cr-r2pa.3.10. A modified adoption into edit-pass-before-posting: B…
- `2026-11-23` **update** (2026-11-23-adoptions-batch-1:007): Delivers cr-r2pa.3.10 and Babysit's share of cr-r2pa.3.6 (owner ruling 2026-11-22, rejections re-review, bead cr-r2pa.3.3). steps diff: playbook traits +full-p…
- `2026-11-22` **adopt** (2026-11-22-rejects-review:012) *(superseded)*: Owner ruling 2026-11-22 (conversation), rejections re-review, bead cr-r2pa.3.3. Adopted, pending cr-r2pa.3.10: the same trait as poteto-mode's full-pr-url, wit…
- `2026-11-22` **adopt** (2026-11-22-rejects-review:004) *(superseded)*: Owner ruling 2026-11-22 (conversation), rejections re-review, bead cr-r2pa.3.3. Adopted, pending cr-r2pa.3.10: with draft-without-machine-patterns, a pull-requ…
- `2026-11-22` **adopt** (2026-11-22-rejects-review:003) *(superseded)*: Owner ruling 2026-11-22 (conversation), rejections re-review, bead cr-r2pa.3.3. Adopted, pending cr-r2pa.3.10: a modified adoption into edit-pass-before-postin…
- `2026-11-21` **update** (2026-11-21-mirror-skill-guidance:016): Mirror stage M3.2, corrects :012. steps diff unchanged from :012 (babysit#8 calls skill:tracker in drive after a merge read back). Text: the drive grant now na…
- `2026-11-21` **update** (2026-11-21-mirror-skill-guidance:012) *(superseded)*: Mirror stage M3.2, corrects :009. steps diff: babysit#8 gains a call to skill:tracker when, in drive, the run read a pull request back as merged; the close-out…
- `2026-11-21` **update** (2026-11-21-mirror-skill-guidance:009) *(superseded)*: Mirror stage M3.2, corrects :006. steps diff: babysit#8 gains a call to skill:tracker when, in drive, the run read a pull request back as merged; the close-out…
- `2026-11-21` **update** (2026-11-21-mirror-skill-guidance:006) *(superseded)*: Mirror stage M3.2, corrects :004. steps diff: babysit#8 gains a call to skill:tracker when, in drive, the run read a pull request back as merged; the close-out…
- `2026-11-21` **update** (2026-11-21-mirror-skill-guidance:004) *(superseded)*: Mirror stage M3.2. steps diff: babysit#8 gains a call to skill:tracker when, outside check mode, the run read a pull request back as merged; the close-out clos…
- `2026-11-20` **update** (2026-11-20-delivery-playbooks-r4:002): Critic-107 round 3, coordinator-triaged: one stated-limit sentence in babysit#2, run one babysitter or shipper per stack; the claim guards the common case. Ste…
- `2026-11-20` **update** (2026-11-20-delivery-playbooks-r3:002): Critic-107 round 2 fixes (M2, M3, M5, M6). babysit#1: one wake attempt is one push wave or one wait cycle, limit 20 unless the request sets one, and every wait…
- `2026-11-20` **update** (2026-11-20-delivery-playbooks-r2:002): Critic-107 fixes (M1-M6, minor). A new babysit#1 opens wake before any work when a deadline applies, open through closeout. babysit#2's lock becomes stack-wide…
- `2026-11-20` **adopt-merged** (2026-11-20-delivery-playbooks:004): Map 2.14 and the owner ruling of 2026-11-20: watch our own pull requests to merge-ready with failure classification before any retry; the owner's answer 1 gran…
- `2026-11-20` **add** (2026-11-20-delivery-playbooks:003): New playbook, owner ruling of 2026-11-20. Steps: (1) the bead's claim as the single-watcher lock; (2) the forge's merge state and the order conflicts, threads,…
<!-- /registry:generated history -->

<!-- registry:generated reviews -->
None yet.
<!-- /registry:generated reviews -->

<!-- registry:generated sources -->
- `edit-pass-before-posting`:
  - `cursor_plugins:skill:pstack/skills/poteto-mode#draft-without-machine-patterns` (adopted at 2776ddd2355d6d6c8747d3964600f28daf62f049)
- `full-pr-url`:
  - `cursor_plugins:skill:pstack/automations/benny/skills/reproduce-and-fix-issues#full-pr-url` (adopted at 2776ddd2355d6d6c8747d3964600f28daf62f049)
  - `cursor_plugins:skill:pstack/skills/poteto-mode#full-pr-url` (adopted at 2776ddd2355d6d6c8747d3964600f28daf62f049)
<!-- /registry:generated sources -->

<!-- registry:generated declined -->
No declined traits recorded.
<!-- /registry:generated declined -->
