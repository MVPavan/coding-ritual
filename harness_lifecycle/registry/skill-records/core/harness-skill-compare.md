---
skill: harness-skill-compare
domain: core
stage: Improvement
substage: Codification
secondary: []
family:
aliases: []
status: active
---
# harness-skill-compare

Use for a substantive comparison of two or more skills' triggers, ADLC placement, traits, behavior or curation choices; evaluating one candidate for a recommendation is harness-evaluate, and scanning submodules for drift is harness-scan. Scale narrow overlap questions to the relevant branches.

**Boundary:** Compares two or more skills' triggers, ADLC placement, traits, behaviour and curation choices as read-only evidence; evaluating one candidate is harness-evaluate, scanning submodules is harness-scan, and recording rulings is playbook-skill-curation.

<!-- registry:generated traits -->
- `scale-to-question`: Scale comparison depth to the question — descriptions and relevant branches for a narrow overlap, every shipped instruction, metadata and script for a full comparison.
- `inspected-vs-executed`: Distinguish inspected code from executed behaviour and never infer invocation frequency from description text.
- `registry-consult`: Consult the registry index, skill records and reference pages for classification and prior decisions.
- `registry-traits-and-overlap-first`: Consult INDEX.md ADLC coordinates, trait files and registry.py overlap before reading full skill bodies during a skill comparison.
- `read-only-vs-durable-compare-mode`: Run comparisons in read-only chat mode (writing no file) for narrow questions and evaluation calls, reserving durable review files for authorized curation operations.
- `skill-review-file`: For a durable merge, upgrade or rebuild decision, write a dated skill review file that opens with the compared set and that a later ruling cites as evidence.
- `review-adlc-and-traits-section`: Include an ADLC and traits summary section (coordinate, boundaries, shared traits and distinct_from variants) in durable skill review files.
- `component-inventory`: Cite each behavioural component — step, gate, template, rule, heuristic or red-flag table — with file and line, treating a heading as not a component.
- `presence-matrix`: Tabulate one row per component and one column per skill, marking present, variant or absent, and explain how each varying row is realised and which is stronger.
- `verdict`: Conclude whether the skills substitute or complement, stating what to take, from where, and what to leave, each with a reason.
- `narrow-stays-in-chat`: Keep a narrow comparison in chat with no file, stating its coverage and any unverified behaviour.
<!-- /registry:generated traits -->

<!-- registry:generated lineage -->
No adopted lineage recorded.
<!-- /registry:generated lineage -->

<!-- registry:generated history -->
- `2026-12-13` **update** (2026-12-13-workshop-skills-overhaul:004): Owner ruling (2026-12-13): keep standalone and model-invocable, consult ADLC coordinates/traits/overlap first, distinguish read-only chat mode (for narrow ques…
- `2026-11-27` **update** (2026-11-27-prose-pass:038): Prose revision pass (bead cr-r2pa.3.4; owner ruling 2026-11-27 approving the ruling sheet as recommended). Wording, exits, conditions and routing lines revised…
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
