---
skill: playbook-worktree-cleanup
domain: engineering
stage: Operations
substage: Maintenance
secondary: []
family:
aliases: []
status: active
---
# playbook-worktree-cleanup

stale Git worktrees to audit and prune.

**Boundary:** Audits stale Git worktrees and prunes those the owner approves, then remeasures disk; decay in the code itself is the improve-codebase-architecture skill, and committing or merging finished work is land or shipping.

<!-- registry:generated traits -->
- `advisory-audit-bucket`: Treat an audit's cleanup bucket as advice that the owner's list of pinned work overrides.
- `prune-on-approval-gate`: Remove a worktree only after the owner approves that exact worktree, even when it is clean and merged.
- `listed-worktree-audit`: Audit worktrees from the paths Git lists, never typed ones, classifying each read-only by uncommitted work, last activity, prunable record and merge state against one base commit resolved once for all of them.
- `base-ref-fallback-and-fetch`: Judge merge state against a ref given by flag, else the remote default, main or master with a warning, fetching it first and only warning if the fetch fails.
- `remote-push-state`: Report each worktree branch as detached, pushed, ahead by a count, or with no remote branch.
- `pr-state-as-merge-signal`: Treat a pull request's merged state as the merge signal for squash merges, which ancestor checks miss.
- `pinned-set-cross-check`: Cross-check every cleanup candidate against the owner's list of pinned or in-use worktrees, holding a recently active one to ask.
- `uncommitted-work-pause`: Pause on a worktree with uncommitted work, show its diff or name its untracked files, and wait for the owner's decision.
- `removal-proposal`: Propose each removal with its branch, merge state, last activity and the ignored files removal would also delete, then wait for approval by name.
- `approved-worktree-prune`: Remove only the approved worktrees and records, each by its exact path and never by a global prune, keeping their branch refs and forcing only if the owner approves it after Git refuses.
- `cleanup-closeout`: On every exit of a cleanup, rerun the audit and the disk snapshot and record what changed.
<!-- /registry:generated traits -->

<!-- registry:generated lineage -->
- **cursor_plugins:playbook:pstack/skills/poteto-mode/playbooks/worktree-cleanup** `pstack/skills/poteto-mode/playbooks/worktree-cleanup.md` @ 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe
  - merged from: reference_harnesses/cursor_plugins/pstack/skills/poteto-mode/playbooks/worktree-cleanup.md
  - modified: Clean and merged is proposed and pruned only on approval of that worktree, never automatically.
  - modified: Our own read-only audit.py, without size, PR state or chat scanning; it adds ignored-file, on-a-ref, locked and current-worktree facts, judges every worktree against one base commit resolved once in the selected repo, and holds any worktree with no base to judge by.
  - modified: git worktree remove <path> for an approved worktree or prunable record, so a named approval removes only that one, never git worktree prune; without --force, so Git's own refusal stays a gate; forcing needs approval after the refusal.
  - modified: Untracked files pause like tracked edits and are named, rather than being dropped as safe.
  - dropped: Simulators, editor state and package caches; revisit_when: that tooling enters our toolchain.
  - dropped: Fanning subagents out over chat transcripts and the pinned-chat sidebar: Cursor-only, so the owner's list replaces them.
  - dropped: rm -rf of a surviving directory.
- **cursor_plugins:skill:pstack/skills/poteto-mode#base-ref-fallback-and-fetch** `pstack/skills/poteto-mode/SKILL.md` @ 2776ddd2355d6d6c8747d3964600f28daf62f049
- **cursor_plugins:skill:pstack/skills/poteto-mode#pr-state-as-merge-signal** `pstack/skills/poteto-mode/SKILL.md` @ 2776ddd2355d6d6c8747d3964600f28daf62f049
- **cursor_plugins:skill:pstack/skills/poteto-mode#remote-push-state** `pstack/skills/poteto-mode/SKILL.md` @ 2776ddd2355d6d6c8747d3964600f28daf62f049
<!-- /registry:generated lineage -->

<!-- registry:generated history -->
- `2026-12-11` **update** (2026-12-11-adlc-placement-r2:001): Corrects the placement of 2026-12-11-adlc-placement:024: playbook-worktree-cleanup moves from engineering · Delivery · Closure to engineering · Operations · Ma…
- `2026-12-11` **update** (2026-12-11-adlc-placement:024) *(superseded)*: Placed as playbook-worktree-cleanup at engineering · Delivery · Closure; secondary Maintenance (ADLC change 1): its outcome is stale worktrees audited and prun…
- `2026-12-08` **update** (2026-12-08-playbook-metadata:021): Owner ruling 2026-12-08 (bead cr-r2pa.3.25): the playbook's metadata (trigger, traits, steps, with its comments) moved unchanged from the file's leading block …
- `2026-11-27` **update** (2026-11-27-prose-pass:020): Prose revision pass (bead cr-r2pa.3.4; owner ruling 2026-11-27 approving the ruling sheet as recommended). Wording, exits, conditions and routing lines revised…
- `2026-11-23` **adopt** (2026-11-23-adoptions-batch-1:017): Owner ruling 2026-11-22 (conversation), rejections re-review, bead cr-r2pa.3.3; delivered by cr-r2pa.3.9. The audit step reports each worktree's push state: de…
- `2026-11-23` **adopt** (2026-11-23-adoptions-batch-1:016): Owner ruling 2026-11-22 (conversation), rejections re-review, bead cr-r2pa.3.3; delivered by cr-r2pa.3.9. Where the forge can be read, a pull request it report…
- `2026-11-23` **adopt** (2026-11-23-adoptions-batch-1:015): Owner ruling 2026-11-22 (conversation), rejections re-review, bead cr-r2pa.3.3; delivered by cr-r2pa.3.9. Worktree-cleanup's audit step resolves the base first…
- `2026-11-23` **update** (2026-11-23-adoptions-batch-1:009): Delivers cr-r2pa.3.9 (owner ruling 2026-11-22, rejections re-review, bead cr-r2pa.3.3; critic fix round 2026-11-23). steps diff: worktree-cleanup#1 traits +bas…
- `2026-11-22` **adopt** (2026-11-22-rejects-review:007) *(superseded)*: Owner ruling 2026-11-22 (conversation), rejections re-review, bead cr-r2pa.3.3. Adopted, pending cr-r2pa.3.9: the audit reports each worktree branch as detache…
- `2026-11-22` **adopt** (2026-11-22-rejects-review:006) *(superseded)*: Owner ruling 2026-11-22 (conversation), rejections re-review, bead cr-r2pa.3.3. Adopted, pending cr-r2pa.3.9: worktree-cleanup takes a pull request the forge r…
- `2026-11-22` **adopt** (2026-11-22-rejects-review:005) *(superseded)*: Owner ruling 2026-11-22 (conversation), rejections re-review, bead cr-r2pa.3.3. Adopted, pending cr-r2pa.3.9: worktree-cleanup's audit judges merge state again…
- `2026-11-01` **adopt-merged** (2026-11-01-batch-0:004): Map 2.23 and owner ruling 2026-11-01: the Git half, with clean and merged becoming propose, then prune on approval (AGENTS.md Authority and Safety).
- `2026-11-01` **add** (2026-11-01-batch-0:003): New playbook, map 2.23, Git half. Steps: (1) df snapshot and audit.py, read-only, paths from Git; (2) cross-check the owner's pinned set; (3) pause on uncommit…
<!-- /registry:generated history -->

<!-- registry:generated reviews -->
None yet.
<!-- /registry:generated reviews -->

<!-- registry:generated sources -->
- `base-ref-fallback-and-fetch`:
  - `cursor_plugins:skill:pstack/skills/poteto-mode#base-ref-fallback-and-fetch` (adopted at 2776ddd2355d6d6c8747d3964600f28daf62f049)
- `pr-state-as-merge-signal`:
  - `cursor_plugins:skill:pstack/skills/poteto-mode#pr-state-as-merge-signal` (adopted at 2776ddd2355d6d6c8747d3964600f28daf62f049)
- `remote-push-state`:
  - `cursor_plugins:skill:pstack/skills/poteto-mode#remote-push-state` (adopted at 2776ddd2355d6d6c8747d3964600f28daf62f049)
<!-- /registry:generated sources -->

<!-- registry:generated declined -->
No declined traits recorded.
<!-- /registry:generated declined -->
