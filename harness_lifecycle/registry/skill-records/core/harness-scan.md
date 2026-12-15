---
skill: harness-scan
domain: core
stage: Improvement
substage: Codification
secondary: []
family:
aliases: []
status: active
---
# harness-scan

Use to check upstream drift across all reference_harnesses submodules, or drift, unruled gaps and trait-curation status for a named submodule without moving pinned commits. Evaluating one capability or an external URL is harness-evaluate; deep side-by-side comparison is harness-skill-compare; recording rulings or adopting is the skill-curation playbook.

**Boundary:** Sweeps upstream drift across all reference_harnesses submodules (from .gitmodules) without moving pins, and checks drift plus catalog-backed gaps and trait-curation status for a named submodule; evaluating one candidate or external URL is harness-evaluate, and comparing skills in depth is harness-skill-compare.

<!-- registry:generated traits -->
- `resolve-target`: Resolve the named reference harness or path, asking only when it is ambiguous.
- `gitmodules-submodule-discovery`: Discover every reference_harnesses submodule path from .gitmodules, including nested submodules, rather than assuming a flat directory.
- `drift-scan`: Run the drift scan to surface upstream changes since our pin.
- `summary-table`: Summarise the result as a table of repo, added, removed, material-changed and minor.
- `scan-candidates`: Flag the repos with material changes as candidates for a deeper scan.
- `offline-continue`: On a failed fetch, note it and continue with the remaining repos.
- `concise-output`: Keep status output to the table plus a one-line recommendation, never dumping full diffs.
- `catalog-presence-check`: Distinguish submodule paths from catalog identifiers, running gap and status only when a catalog exists and reporting unavailability explicitly without writing a catalog unasked.
- `gap-report`: Run the gap report for capabilities never ruled on, changed upstream since their ruling, or held but never ruled on.
- `trait-curation-status-check`: Run registry.py status during a single-harness scan to show each upstream skill's trait-curation stage alongside drift and gap results.
- `adlc-and-trait-framing`: Frame upstream scan findings and candidate capabilities using ADLC coordinates and existing trait coverage.
- `material-report`: Report the material drift and useful candidates against existing equivalents.
- `pin-move-catalog-refresh`: When the submodule pointer moves, regenerate the catalog at the new pin and report which skills need analysis, leaving the review itself to the curation route.
- `catalog-refresh-pin-verify`: When refreshing a catalog after an authorized pin move, pass an explicit --out path and confirm its source_commit matches the submodule HEAD.
- `beads-followup`: Let the gap command print tracker-create lines to review by hand, never auto-running them, and only within filing authority.
- `pin-preserving-fetch`: Fetching upstream refs updates only the local cache and never moves pinned submodule commits, with a no-fetch option to skip the network when offline.
- `reject-valid`: Treat reject or defer as a valid outcome when a candidate adds no durable behavioural value.
<!-- /registry:generated traits -->

<!-- registry:generated lineage -->
No adopted lineage recorded.
<!-- /registry:generated lineage -->

<!-- registry:generated history -->
- `2026-12-13` **update** (2026-12-13-workshop-skills-overhaul:002): Owner ruling (2026-12-13): absorb harness-status sweep from .gitmodules (including nested kun/*), become model-invocable, distinguish submodule paths from cata…
- `2026-12-13` **merge** (2026-12-13-workshop-skills-overhaul:001): Owner ruling (2026-12-13): merge harness-status into harness-scan per skill review 2026-12-13-skill-harness-scan.md, removing harness-status folder and updatin…
- `2026-11-12` **update** (2026-11-12-skill-curation-playbook:005): Plan 65 D5 and critic-65b F4: on a pin move it regenerates the catalog and reports which skills need analysis, then hands the review back through mvp-mode to t…
<!-- /registry:generated history -->

<!-- registry:generated reviews -->
- [2026-12-13-skill-harness-scan.md](../../reviews/2026-12-13-skill-harness-scan.md)
<!-- /registry:generated reviews -->

<!-- registry:generated sources -->
No adopted traits recorded.
<!-- /registry:generated sources -->

<!-- registry:generated declined -->
No declined traits recorded.
<!-- /registry:generated declined -->
