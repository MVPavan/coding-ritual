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

Use to evaluate one reference-harness capability or an ad-hoc external skill/URL against this repository's ADLC coordinates and trait vocabulary, recommending adopt, adapt, reject or defer with no edits. Scanning submodules for drift is harness-scan; deep side-by-side skill comparison is harness-skill-compare; recording rulings or adopting is the skill-curation playbook.

**Boundary:** Evaluates one reference-harness capability or ad-hoc external skill/URL against ADLC coordinates and traits, recommending adopt, adapt, reject or defer with no edits; scanning submodules is harness-scan, deep side-by-side comparison is harness-skill-compare, and recording rulings or building is playbook-skill-curation.

<!-- registry:generated traits -->
- `read-first`: Before judging a candidate, read its canonical source, the relevant prior ledger decision and the closest local implementation, keeping reference repositories as read-only evidence.
- `adhoc-external-provenance`: Fetch an ad-hoc external skill, repository or URL read-only into scratchpad and record its upstream URL, pinned commit or git tree SHA, and SHA-256 digest.
- `adlc-candidate-placement`: Place an evaluated candidate on the repository's ADLC coordinate (domain, stage, sub-stage) and inspect every active unit already at that sub-stage.
- `trait-gap-classification`: Compare an evaluated candidate's mechanisms against trait-definitions.yaml, traits/ours.yaml and registry.py overlap to separate held mechanisms, deliberate variants and gaps.
- `chat-only-compare-handoff`: Invoke skill comparison in read-only chat mode (writing no review file) when an evaluation needs a component breakdown.
- `decision-dimensions`: Weigh a candidate on behavioural gain, overlap, dependencies, context cost and maintenance.
- `disposition-choice`: Choose among reject or defer, merge into an existing capability, a separate plugin for a distinct dependency or domain, or shared-template adoption for broadly useful low-cost guidance.
- `target-and-boundary-proposal`: When recommending adoption or adaptation of a capability, propose its target (existing unit vs new standalone unit), ADLC coordinate and boundary.
- `invocation-mode-proposal`: When recommending adoption or adaptation of a capability, state whether it should be model-invocable or slash-only.
- `recommendation-only-stop`: Stop an evaluation at cited evidence and a disposition recommendation with no project edits or ledger writes, handing off rulings and builds to the curation playbook.
<!-- /registry:generated traits -->

<!-- registry:generated lineage -->
No adopted lineage recorded.
<!-- /registry:generated lineage -->

<!-- registry:generated history -->
- `2026-12-13` **update** (2026-12-13-workshop-skills-overhaul:003): Owner ruling (2026-12-13): keep model-invocable, preserve read-first (candidate + closest local implementation), remove stale pre-Model-B ledger/template-build…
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
