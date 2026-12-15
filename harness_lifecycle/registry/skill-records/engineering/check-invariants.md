---
skill: check-invariants
domain: engineering
stage: Verification
substage: Testing
secondary: []
family:
aliases: []
status: active
---
# check-invariants

Use for /check-invariants to run the commands listed in `.repo-context/invariants.md` and report pass or fail for each; the full gate for a change is `.repo-context/verification.md`.

**Boundary:** Runs the project overlay's mechanically checkable invariants and reports pass or fail; judging what a test asserts is principle-test-behavior-not-implementation.

<!-- registry:generated traits -->
- `read-overlay`: Read the project's declared invariants file and run each listed check against the current tree.
- `explicit-commands-only`: Run only invariants that carry an explicit runnable command, leaving everything else unexecuted.
- `pass-fail-report`: Report a plain pass or fail result for each invariant that was run.
- `skip-aspirational`: Name and skip any invariant that is aspirational rather than mechanically checkable instead of guessing a verdict.
- `repo-relative-paths`: Present every result using repository-relative paths only.
<!-- /registry:generated traits -->

<!-- registry:generated lineage -->
No adopted lineage recorded.
<!-- /registry:generated lineage -->

<!-- registry:generated history -->
- `2026-11-27` **update** (2026-11-27-prose-pass:025): Prose revision pass (bead cr-r2pa.3.4; owner ruling 2026-11-27 approving the ruling sheet as recommended). Wording, exits, conditions and routing lines revised…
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
