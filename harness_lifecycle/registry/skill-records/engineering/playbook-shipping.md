---
skill: playbook-shipping
domain: engineering
stage: Delivery
substage: Integration
secondary: [Closure]
family:
aliases: []
status: active
---
# playbook-shipping

open pull requests (one or a stack) to merge, land or ship, each verified by a reviewer that did not write it; getting them merge-ready is babysit, and committing working-tree changes is `land`.

**Boundary:** Merges, lands or ships open pull requests, each verified by a reviewer that did not write it; getting them merge-ready is babysit, and committing working-tree changes is the land skill.

<!-- registry:generated traits -->
- `shipping-merge-grant`: Read a request to ship or land as authority to merge the verified run and, for a stack, to retarget the next pull request to trunk and force-push with lease on its own branch once its parent lands, and nothing else.
- `contiguous-verified-run`: Land only the unbroken run of verified pull requests from the bottom of a stack, stopping at the first without a covering verdict and going past it only through new verdicts.
- `hands-off-while-landing`: While a verified run lands, change no branch or base beyond the landing's own moves, and find out why a merge stalls before changing anything.
- `full-pr-url`: Give each pull request link as its full web address in the forge's public form.
- `stack-wide-claim`: Lock a watched stack with one claim on the bead the stack implements, found the same way from any entry pull request, stopping a run that would change anything when it finds no bead or another actor holds the claim, and releasing only a claim this run took.
- `stack-snapshot-before-writes`: Before any landing write, record the stack from the bottom up with each pull request's head SHA, base ref and old parent tip, and merge only an open pull request whose base is trunk.
- `verdict-reuse-on-tree`: Reuse an earlier verdict only when its record names the tree it ran on and the independent reviewer, and that tree equals the current head's tree, and otherwise verify again.
- `owner-accepted-named-risk`: Let a failing verdict be overridden only by the owner's own acceptance of each finding it rests on, recorded beside the verdict and naming those findings, never by an agent on the owner's behalf.
- `independent-user-run-verdict`: Before a pull request lands, have a verifier that did not write it run the change as a user would against its base and return PASS, PASS+NOTES or FAIL bound to the tree and head SHA it ran on, counting green checks or an approving bot review as no verdict.
- `edit-pass-before-posting`: Pass text an agent posts for people to read, such as review replies and pull-request comments, through an edit for machine-written patterns after it is drafted and before it is posted.
- `verdict-on-pr-and-bead`: Post each verifier verdict, from a file, both as a comment on the pull request and as a comment on its bead.
- `verdict-receipts-before-merge`: Before merging a pull request, confirm that its verdict's keyed post exists both on the pull request and on its bead, whether the verdict is fresh or reused, posting a missing one from the record or stopping.
- `rollback-plan-before-risky-merge`: Before merging a change judged hard to reverse, require a rollback plan naming what would trigger it and the exact steps.
- `trunk-ancestor-before-merge`: Immediately before merging, fetch trunk and stop when its tip is not an ancestor of the verified head, which then needs updating and a fresh verdict.
- `direct-merge-mutation-at-verified-head`: Merge only through a direct merge call pinned to the verified head SHA that merges at once or fails, never queuing or arming auto-merge, and stop when the forge requires a merge queue.
- `bottom-up-merge-read-back`: Merge a stack's lowest unmerged pull request one at a time and read each back as merged with trunk as its base, counting a queued merge or a requested auto-merge as no merge.
- `pinned-lease-child-move`: After a parent lands, move only the child's own commits onto trunk from the recorded old parent tip, push with a lease pinned to the observed old head SHA, verify the head and base afterwards, and stop with the observed state on any failed or mismatched write.
- `bounded-background-wait`: Wait on a command in the background with a finite lifetime and its completion notice, or in the foreground; with neither available take the stopped-waiting exit.
- `event-wait-with-fresh-read`: Wait on running checks with the forge's checks watch and on any other forge event with a fixed-interval bounded wait, reading the forge afresh on every notice or timeout before acting.
- `merge-evidence-bead-close`: After reading a merge back, close the pull request's bead with that evidence when its acceptance holds, and otherwise comment the evidence and leave it open.
<!-- /registry:generated traits -->

<!-- registry:generated lineage -->
- **cursor_plugins:playbook:pstack/skills/poteto-mode/playbooks/shipping** `pstack/skills/poteto-mode/playbooks/shipping.md` @ 2776ddd2355d6d6c8747d3964600f28daf62f049
  - merged from: reference_harnesses/cursor_plugins/pstack/skills/poteto-mode/playbooks/shipping.md
  - modified: The verifier is a delegation reviewer from another model family, running the change the way the project runs it, in place of vendor cloud agents and control skills.
  - modified: Owner grant (answer 2): a request to ship or land authorizes merging the verified run and, for a stack, retargeting the next pull request to trunk and a push with --force-with-lease on its own branch when its parent lands; nothing else.
  - modified: Owner answer 3: each verdict (PASS, PASS+NOTES or FAIL, with head SHA and patch-id) is posted from a file as a comment on the pull request and on its bead.
  - modified: A patch-id match keeps a verdict; any difference needs a fresh verdict.
  - modified: Added: after a merge is read back, the bead is closed with that evidence when its acceptance holds, or commented and left open.
  - modified: gh only; the merge method is the repository's own.
  - dropped: The Origin forge and Graphite: gh only. revisit_when: a project uses another forge.
  - dropped: The noise analysis that keeps a lane's result when patches differ only in tests, docs or lint: any difference re-verifies. revisit_when: re-verification cost blocks landings.
  - dropped: Moving an independent verified pull request onto trunk to land alone: that retarget is outside the owner's grant. revisit_when: the owner widens the grant.
  - dropped: The queued watcher script and the loop command: a bounded background gh pr checks --watch replaces them (ruling 12).
- **agent-skills:command:commands/ship** `.claude/commands/ship.md` @ aeac41d4d005999432bb7312f7ff06383a91d59d
  - merged from: reference_harnesses/agent-skills/.claude/commands/ship.md:55-57, 70 (a rollback plan with trigger conditions and exact steps, mandatory before any GO)
  - merged from: reference_harnesses/agent-skills/.claude/commands/ship.md:52-53, 71 (a Critical finding is NO-GO unless the user explicitly accepts the risk)
  - modified: Rollback plan only for a pull request whose Merge danger names a one-way door (pr's definition), not before every merge; it lives in the pull request's body, and a missing one stops Shipping for that pull request (rollback-plan-before-risky-merge).
  - modified: No recovery-time objective.
  - modified: Acceptance applies to Shipping's FAIL verdict, not a Critical severity; only the owner's own message accepts, naming the FAIL's exact key and every finding it rests on; it starts no new review, is recorded as a file under its own exact key (`accepted <pr>@<tree sha>#<n>`) posted beside the verdict on the pull request and the bead, and covers that verdict only; an accepted FAIL is usable for a fresh and a reused verdict alike (owner-accepted-named-risk).
  - dropped: The three-persona parallel fan-out and its small-change skip (ship.md:7-26, 68-69, 72): a second review beside Shipping's one independent verdict per pull request, the persona ceremony declined in 2026-11-22-rejects-review:056.
  - dropped: The merged code-quality, security, performance, accessibility, infrastructure and documentation checklist (ship.md:28-37): specific to each project; the verdict's reviewer runs the change as a user would with the project's own checks.
  - dropped: The GO/NO-GO document with recommended fixes and full specialist reports (ship.md:39-64): Shipping's verdict record and receipts are its output.
<!-- /registry:generated lineage -->

<!-- registry:generated history -->
- `2026-12-11` **update** (2026-12-11-adlc-placement:020): Placed as playbook-shipping at engineering · Delivery · Integration; secondary Closure (ADLC change 1): its outcome is merged PRs, each independently verified:…
- `2026-12-08` **update** (2026-12-08-playbook-metadata:017): Owner ruling 2026-12-08 (bead cr-r2pa.3.25): the playbook's metadata (trigger, traits, steps, with its comments) moved unchanged from the file's leading block …
- `2026-11-27` **update** (2026-11-27-prose-pass:016): Prose revision pass (bead cr-r2pa.3.4; owner ruling 2026-11-27 approving the ruling sheet as recommended). Wording, exits, conditions and routing lines revised…
- `2026-11-23` **adopt-merged** (2026-11-23-adoptions-batch-2:034): Owner ruling 2026-11-23 (conversation), from the rejections re-review (bead cr-r2pa.3.3), superseding the reject 2026-11-22-rejects-review:056: Shipping adopts…
- `2026-11-23` **update** (2026-11-23-adoptions-batch-2:003): Delivers cr-r2pa.3.17 (owner ruling 2026-11-23, from the rejections re-review, bead cr-r2pa.3.3). steps diff: shipping#2 traits +owner-accepted-named-risk; shi…
- `2026-11-23` **update** (2026-11-23-adoptions-batch-1:008): Delivers Shipping's share of cr-r2pa.3.10 and of cr-r2pa.3.6 (owner ruling 2026-11-22, rejections re-review, bead cr-r2pa.3.3; critic fix round 2026-11-23). st…
- `2026-11-21` **update** (2026-11-21-mirror-skill-guidance:017): Mirror stage M3.2, corrects :008. steps diff unchanged from :008 (shipping#5 calls skill:tracker after a merge read back). Text: the grant and Hands off now na…
- `2026-11-21` **update** (2026-11-21-mirror-skill-guidance:008) *(superseded)*: Mirror stage M3.2, corrects :005. steps diff: shipping#5 gains a call to skill:tracker when a pull request was read back as merged; the close-out closes the be…
- `2026-11-21` **update** (2026-11-21-mirror-skill-guidance:005) *(superseded)*: Mirror stage M3.2. steps diff: shipping#5 gains a call to skill:tracker when a pull request was read back as merged; the close-out closes the bead through trac…
- `2026-11-20` **update** (2026-11-20-delivery-playbooks-r4:001): Critic-107 round 3 fixes, coordinator-triaged. shipping#4 gains trunk-ancestor-before-merge (fetch trunk before each merge; a tip that is not an ancestor of th…
- `2026-11-20` **update** (2026-11-20-delivery-playbooks-r3:001): Critic-107 round 2 fixes (B1-B3, M10). Verdict reuse moves from patch-id to tree equality (verdict-reuse-on-tree replaces verdict-reuse-on-patch-and-base-tree)…
- `2026-11-20` **update** (2026-11-20-delivery-playbooks-r2:003): Critic-107 fixes (B1-B3, M1, M10, M12). A new shipping#1 snapshots the stack (stack-snapshot-before-writes) and checks trunk for a queue rule. shipping#2 reuse…
- `2026-11-20` **adopt-merged** (2026-11-20-delivery-playbooks:006): Map 2.15 and the owner ruling of 2026-11-20: land a pull request or stack bottom-up, reusing verdicts by patch-id; the owner's answers 2 and 3 set the merge gr…
- `2026-11-20` **add** (2026-11-20-delivery-playbooks:005): New playbook, owner ruling of 2026-11-20. Steps: (1) an older verdict rechecked by patch-id at the current head; (2) a verifier that did not write the change r…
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
