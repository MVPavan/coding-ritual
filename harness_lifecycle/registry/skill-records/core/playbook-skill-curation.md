---
skill: playbook-skill-curation
domain: core
stage: Improvement
substage: Codification
secondary: []
family:
aliases: []
status: active
---
# playbook-skill-curation

adding, placing, reviewing for a merge, split or retirement, comparing, updating or retiring a skill of this repository, reviewing an upstream harness release, or maintaining `mvp-plugin` scripts and hooks. A wording change that changes no trait, placement or trigger is `authoring-for-agents` with the checks in `.repo-context/verification.md` (and `registry.py hash` + `registry.py build` for the hash entries); a critique of one skill's text is `review`.

**Boundary:** Runs a change to one of this repository's units, an upstream harness review, or direct mvp-plugin script and hook maintenance through placement, comparison, ledger and checks; a wording change that changes no trait, placement or purpose is authoring-for-agents, and evaluating one capability or external URL without a ruling is harness-evaluate.

<!-- registry:generated traits -->
- `curation-role-separation`: Split curation into an owner who decides every ruling and approves delivery, an author who gathers evidence and drafts but never approves its own work, and a critic who reviews from a separate context and never edits during review.
- `plugin-only-curation-branch`: For direct plugin-only edits touching no registered root unit, run intake, plugin maintenance, edit, plugin and hook tests, critic review and separate plugin commit while explicitly skipping registry recording and round sealing.
- `curation-intake-bead-or-ruling`: Open each curation change as a typed bead (spike, bug or feature), or start from an explicit owner ruling when untracked.
- `artifact-owned-placement`: Place a skill at the sub-stage that owns the artifact it produces, reject a placement that needs a boundary exception, add at most two secondary tags for real spans, and make two active skills in one sub-stage each state their boundary or become merge candidates.
- `placement-vs-description`: Record a skill's placement and boundary in the registry's skill entry, and leave what the skill does and when it fires to its own description.
- `blind-extract-then-map`: List a skill's traits in two passes: an extraction from the skill folder alone, its brief naming no trait vocabulary, then a separate mapping that reuses a definition only for the same mechanism, splits a partial match and defines a variant with distinct_from.
- `skill-entries-with-change`: Change a skill together with its registry entries (its placement entry when placement or boundary change, its trait list and its folder hash; a playbook's traits/ours.yaml entry and the hash its update event stores), then regenerate the records with the registry build, never editing a generated record.
- `upstream-review-on-pin-move`: When the submodule pointer moves, write the upstream review in the same change and regenerate the catalog at the new pin.
- `append-only-trait-analysis`: Add an upstream skill's trait list as a new proposed analysis at the new sha, giving a changed skill's added, changed and removed traits from the diff and leaving untouched traits in place, and never edit an earlier analysis.
- `report-pairing-coverage`: Draft one report per upstream skill against one compared skill of ours or none, picked from trait overlap, placement and purpose, flagging the pairing with a reason when those signals disagree, and count a trait present only in the compared skill or AGENTS.md, never in another of our skills.
- `row-recommendation-rules`: Fill each upstream report row with our file:line citations for a present or variant row and a recommendation set by its presence: present adopts as delivered; a deliberate variant adopts modified, saying how; any other variant adopts pending an edit; absent adopts pending an edit, defers with a revisit condition, rejects with a reason or rule, or is out of scope.
- `guide-wording-check`: Check the wording each adopted trait will carry against the prompting guide's rule IDs and the writing principles, marking it ok, reword with the new wording, or conflict with a recommended rejection.
- `failure-first-update`: Record the failure (the task, what the agent did, what it should have done) before changing anything, fix it in the skill that owns it, and keep a rerun of the task or a fresh-context test as the update's evidence.
- `adopter-reproducer-intake`: Accept an optional, human-reviewed failure reproducer from an adopted repository (never auto-exported), place it under harness_lifecycle/reproducers/<id>/, and validate its schema and sanitization before fixing.
- `reproducer-resolution-tracking`: Rerun an adopter reproducer against the candidate package before closing it, cite its path in the fix evidence, and mark it resolved with resolved_in only after verification passes.
- `withdraw-on-local-update`: When a fix from our own failure drops a trait adopted from upstream, name that trait in the update event's withdraws, since an upstream ruling never removes it for us.
- `plugin-bash32-bsd-portability`: Keep user-facing plugin scripts compatible with stock macOS Bash 3.2 and BSD userland without GNU-only flags, verified by bash32-guard.sh.
- `plugin-verification-suites`: Verify direct plugin edits with the applicable plugin syntax, build, publish, update-merge and installer integration suites before review and commit.
- `plugin-unreleased-changelog`: Record adopter-facing lines under Unreleased in the plugin's CHANGELOG.md in the same commit as direct plugin script or skill changes.
- `hook-sync-categories`: Maintain root Claude Code and Codex hooks across their three declared categories (byte-identical synced hooks, deliberately different pairs, and root-only hooks absent from Codex) via sync-codex.py.
- `antigravity-hook-adapter-maintenance`: Maintain Antigravity hook registrations in .agents/hooks.json and .agents/hooks/ag-hook.py wrapping the shared root hook scripts.
- `hook-behavioral-tests`: Run the behavioral test suites covering whichever root hook changed alongside sync-codex.py --check.
- `owner-ruling-and-record-timing`: Require the owner's ruling before any edit; record non-build rulings (reject, defer, out-of-scope) and pending trait adopts before building, and record post-build state events (add, update, merge, retire, whole-capability adopt, completing adopt) once the edited files exist so live hashes resolve.
- `record-command`: Append a curation decision with the registry record command carrying its kind, subject, reason and evidence.
- `per-trait-ruling`: Rule an upstream release trait by trait from a sealed report that two critics checked, one for the extraction and mapping and one for the facts and recommendations, recording one event per in-scope trait and one checkpoint per reviewed skill, ruling a skill not analysed only whole as defer, reject or out-of-scope, promoting each decided analysis to accepted, and never re-deciding an earlier take or decline.
- `worktree-when-needed-build`: Build unit changes in a git worktree on its own branch when running unattended or when isolation is needed, while allowing attended workshop edits on the active working branch.
- `rewrite-borrowed-ideas`: Rewrite every idea borrowed from a reference harness in our own words, never pasting upstream text.
- `writing-idea-destination`: Put a writing idea taken from a reference harness into the authoring skill's writing principles, never into the prompting guide.
- `merge-split-reference-fix`: Fix every reference to a merged or split skill in the same change as the merge or split.
- `retire-immediate-folder-removal`: Retire an unused skill by recording retire and removing its folder and repo-owned line directly without keeping a stub release.
- `retire-shipped-migration-note`: Document breaking removals of shipped skills and their replacements in the plugin's CHANGELOG.md.
- `retire-shipped-major-bump`: Ship the removal of a shipped skill with a major version bump at the next plugin publish.
- `skill-catalog-check`: After changing a skill, run the catalog check that validates the generated catalog, its pointers and invocation metadata.
- `pending-adoption-completion`: When a pending adoption's edit lands, record the completing adopt superseding the pending event in the same change as the edit, and refresh the skill's hash.
- `curation-registry-gates`: Before delivering a skill change, run the registry build and check.
- `seal-round-after-critic`: Keep a curation ledger round unsealed until the cross-family critic passes, then seal the round and re-run registry.py check before committing.
- `authority-separation`: Confirm publication and commit authority separately, treating a no-commit instruction as binding.
- `curation-delivery-order`: Deliver a skill change in order: commits, then the merge that promotes it, then the .codex sync, then the publish.
- `curation-closeout-with-seal`: On every exit of a curation run, note or close the bead (or state the untracked owner ruling), report ledger and seal state (or plugin-only), and confirm nothing was built without owner authorization.
<!-- /registry:generated traits -->

<!-- registry:generated lineage -->
- **cursor_plugins:playbook:pstack/skills/poteto-mode/playbooks/authoring-a-skill** `pstack/skills/poteto-mode/playbooks/authoring-a-skill.md` @ 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe
  - merged from: reference_harnesses/cursor_plugins/pstack/skills/poteto-mode/playbooks/authoring-a-skill.md
  - merged from: harness_lifecycle/playbook.md section 2
  - merged from: .claude/skills/authoring-for-agents
  - modified: authoring-for-agents takes the place of Cursor's built-in create-skill.
  - modified: Validating frontmatter, referenced files and links is the playbook's Verify row.
  - modified: Delivery is by merge, not a PR.
  - modified: It now lives at .claude/skills/mvp-mode/playbooks/skill-curation.md, routed; the shipped plugin drops it at the end-of-project sync.
  - dropped: Cursor's built-in create-skill.
  - dropped: PR delivery.
<!-- /registry:generated lineage -->

<!-- registry:generated history -->
- `2026-12-16` **update** (2026-12-16-adopter-reproducers:002): cr-q8fv: route adopter-returned reproducers through failure-update.md (separating ledger-capable units, non-playbook root docs with unconditional tree_hash ref…
- `2026-12-13` **update** (2026-12-13-workshop-skills-overhaul:007): Owner ruling (2026-12-13): add explicit plugin-only branch and plugin-maintenance.md (3 sync-codex hook categories, Bash 3.2/BSD portability, per-file bash -n,…
- `2026-12-11` **update** (2026-12-11-adlc-placement:026): Building row of the playbook and its reference failure-update.md no longer say a playbook entry holds a trigger: the entry holds traits and steps and the route…
- `2026-12-11` **update** (2026-12-11-adlc-placement:025): Reference skill-curation/placing.md now places all three unit kinds (ADLC change 3): find the nearest alternative by registry.py overlap, same-kind units in th…
- `2026-12-11` **update** (2026-12-11-adlc-placement:021): Placed as playbook-skill-curation at core · Improvement · Codification (ADLC change 1): its outcome is a changed, placed or ruled harness unit: Improvement · C…
- `2026-12-10` **update** (2026-12-10-trait-policy-leftovers:001): trait-policy.yaml was retired (cr-r2pa.3.33): upstream-review.md steps 4 and 6 drop the instructions to follow a pre-filled trait-policy stance and to add a tr…
- `2026-12-10` **update** (2026-12-10-trait-policy-retire:001): cr-r2pa.3.33: skill-curation/failure-update.md step 5 cites lookup rule T6 and runs registry.py overlap <unit> before a new trait is named; no step change.
- `2026-12-10` **update** (2026-12-10-review-rule-r3:007): Round 3 (cr-r2pa.3.30): step 5 and Done name the router's review gate for the edit. steps diff since round 2: skill-curation#5 traits -curation-verify +curatio…
- `2026-12-10` **update** (2026-12-10-review-rule-r2:006): Round 2 (cr-r2pa.3.30): step 5 calls the router's review of the edit in place of a critic for new or rewritten bodies only; Done depends on that review's findi…
- `2026-12-08` **update** (2026-12-08-playbook-metadata-fixes:001): Owner ruling 2026-12-08 (bead cr-r2pa.3.25), correcting 2026-12-08-playbook-metadata:018: the metadata (trigger, traits, steps, with its comments) moved unchan…
- `2026-12-08` **update** (2026-12-08-playbook-metadata:018) *(superseded)*: Owner ruling 2026-12-08 (bead cr-r2pa.3.25): the playbook's metadata (trigger, traits, steps, with its comments) moved unchanged from the file's leading block …
- `2026-11-27` **update** (2026-11-27-prose-pass:017): Prose revision pass (bead cr-r2pa.3.4; owner ruling 2026-11-27 approving the ruling sheet as recommended). Wording, exits, conditions and routing lines revised…
- `2026-11-20` **update** (2026-11-20-lifecycle-bug-fixes-r2:003): Critic round 1, findings 1 and 2: section 2 gives one adoption branch per kind. Trait adopt: owner ruling, pending adopt, build and behaviour checks, the compl…
- `2026-11-20` **update** (2026-11-20-lifecycle-bug-fixes:003): Harness review defect: section 2 gave two orders for a first adoption (ruling before the change, and adopt waiting for the adopted state). It now states one: o…
- `2026-11-12` **adopt-merged** (2026-11-12-skill-curation-playbook:002): Relocation of 2026-11-01-pstack-playbooks:002: harness_lifecycle/playbook.md, its target, moved to .claude/skills/mvp-mode/playbooks/skill-curation.md under Ow…
- `2026-11-12` **add** (2026-11-12-skill-curation-playbook:001): Owner ruling 2026-11-01, pstack report decision 15 (a) (docs/workstreams/skill-curation/pstack-report.md §6 item 15): the curation playbook stays where it is u…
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
