---
skill: harness-evaluate
domain: core
stage: Improvement
substage: Codification
secondary: []
family:
aliases: []
status: active
---
# harness-evaluate

Use when evaluating one reference-harness capability and recommending adoption, rejection, deferral or synchronization, with no ruling wanted; recording a ruling, adopting, or reviewing an upstream release is the skill-curation playbook. Inspection alone authorizes no adoption.

**Boundary:** Decides one reference capability (adopt, reject, defer, sync); finding candidates is harness-scan, and a deep side-by-side analysis is harness-skill-compare.

<!-- registry:generated traits -->
- `read-first`: Before judging a candidate, read its canonical source, the relevant prior ledger decision and the closest local implementation, keeping reference repositories as read-only evidence.
- `decision-dimensions`: Weigh a candidate on behavioural gain, overlap, dependencies, context cost and maintenance.
- `disposition-choice`: Choose among reject or defer, merge into an existing capability, a separate plugin for a distinct dependency or domain, or shared-template adoption for broadly useful low-cost guidance.
- `recommendation-vs-record`: Treat evaluation as yielding only a recommendation and record a curation event solely under authorization, one per capability in the open round.
- `record-command`: Append a curation decision with the registry record command carrying its kind, subject, reason and evidence.
- `edit-canonical-source`: Make an authorized adoption edit the one canonical source, placing shared policy in the shared files without duplicating it across provider directories.
- `template-adoption-gate`: For template adoption, verify the initialized template tools, run the sync and template-build scripts, and inspect the neutrality and leak results.
- `material-risk-review`: Route an artifact or change with material risk or a broad blast radius through an independent critic review before it is accepted.
- `adopt-after-state-exists`: Record the event that delivers an adoption only after the adopted state exists (a trait adopt's completing event, or a whole capability's one adopt or adopt-merged), passing the adaptation as JSON for a merge, then update the skill's record.
<!-- /registry:generated traits -->

<!-- registry:generated lineage -->
No adopted lineage recorded.
<!-- /registry:generated lineage -->

<!-- registry:generated history -->
- `2026-11-27` **update** (2026-11-27-prose-pass:037): Prose revision pass (bead cr-r2pa.3.4; owner ruling 2026-11-27 approving the ruling sheet as recommended). Wording, exits, conditions and routing lines revised…
- `2026-11-20` **update** (2026-11-20-lifecycle-bug-fixes-r2:001): Critic round 1, findings 1 and 2: the adoption order now takes the curation playbook branch for its kind. A trait adopt goes owner ruling, pending adopt, build…
- `2026-11-20` **update** (2026-11-20-lifecycle-bug-fixes:002): Harness review defect: it said to record adopt only after the adopted state exists, against the curation playbook ruling-first gate. It now follows the playboo…
- `2026-11-12` **update** (2026-11-12-skill-curation-playbook:004): Plan 65 D5: its pointer to the curation method follows the move of harness_lifecycle/playbook.md to .claude/skills/mvp-mode/playbooks/skill-curation.md and its…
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
