---
skill: harness-publish
domain: core
stage: Delivery
substage: Release
secondary: []
family:
aliases: []
status: active
---
# harness-publish

Publish this repo's harness into the mvp-plugin (the mvp-harness submodule) — stage the shippable skills as the plugin's template payload, run the provider-neutrality and leak audits, regenerate the shipped router and Codex sidecars, rebuild the residue template, validate both manifests, bump the version. Root-only; never runs in adopted repos.

<!-- registry:generated traits -->
- `manual-root-only`: Run publishing as a manual, user-run step only in the source workshop, never in an adopted repo.
- `prerequisites-scope`: Confirm the plugin submodule is initialized with its publish script present, reporting a missing prerequisite rather than pretending publication ran.
- `publish-manifest-expect-check`: Confirm publish-manifest.txt's expected shipped skill count matches the current shipped set and update it in the plugin repository with commit authority only when the shipped count changed.
- `authority-separation`: Confirm publication and commit authority separately, treating a no-commit instruction as binding.
- `preflight-gates`: Before publishing, run the catalog check and require a clean tree unless an explicitly authorized dirty-tree mode applies.
- `publish-hook-sync-preflight`: Run sync-codex.py --check during publish preflight to verify root hook parity before staging.
- `publish-registry-preflight`: Run registry.py check during publish preflight to verify the curation registry is clean before staging.
- `dry-run`: Run the publish script's check mode to preview the gates, neutrality audit and rsync diff while writing nothing, fixing anything it reports in the source repo rather than the shipped plugin.
- `publish-bump`: Run the publish bump at the level chosen from what changed, with an optional throwaway smoke install and a dirty-tree override only on explicit consent.
- `deterministic-release-acceptance`: Run deterministic acceptance.sh for both fresh adoption and legacy upgrade on the candidate plugin tree using an isolated temporary directory and fail-fast shell checks before committing a release.
- `release-reproducer-gate`: Validate adopter reproducers during release acceptance, requiring open and resolved deterministic reproducers to pass against the candidate plugin and warning on open behavioral reproducers that require manual verification.
- `semver-bump-promise`: Choose each release's semver bump from observable effects on adopters across all shipped inputs since the last release, treating breaking changes as major even before 1.0.
- `release-changelog-curated`: Maintain a curated adopter-facing changelog at the plugin root updated in each release commit, with migration notes for breaking changes and an Unreleased section for direct plugin commits.
- `version-changelog-tag-alignment`: Let the publish script alone set version numbers across manifests and publish-info, match the changelog heading to that version, and create plugin-scoped annotated tags when the user chooses to without moving published tags.
- `plugin-repo-review`: Review the separate plugin repository, stage explicit paths, and commit naming the plugin version and source commit only when commit authority was granted, never pushing.
- `submodule-pointer`: Bump and commit the submodule pointer only when authorized, otherwise report the prepared state and proposed update with an update command verified against the consumer's current CLI.
- `failure-table`: Map each publish-script failure line to its cause and fix.
- `never-edit-build-output`: Never hand-edit the shipped plugin's skills or agents, which are build output; edit plugin-owned skills and scripts in the plugin itself.
<!-- /registry:generated traits -->

<!-- registry:generated lineage -->
- **agent-skills:skill:skills/git-workflow-and-versioning** `reference_harnesses/agent-skills/skills/git-workflow-and-versioning/SKILL.md` @ aeac41d
  - merged from: git-workflow-and-versioning (semver and changelog sections)
  - modified: semver and changelog become harness-publish release steps
  - dropped: commit cadence
  - dropped: trunk-based and Conventional Commit defaults
  - dropped: destructive recovery guidance
  - dropped: merge-conflict and worktree content
<!-- /registry:generated lineage -->

<!-- registry:generated history -->
- `2026-12-16` **update** (2026-12-16-adopter-reproducers:001): cr-q8fv: document acceptance.sh validation and rerunning of adopter reproducers (open and resolved deterministic checks, warning on open behavioral reproducers…
- `2026-12-13` **update** (2026-12-13-workshop-skills-overhaul:005): Owner ruling (2026-12-13): update preflight gates (sync-codex.py --check, registry.py check, shipped-only publish-manifest.txt expect check with commit authori…
- `2026-12-12` **update** (2026-12-12-pre-publish-overhaul:001): Bead cr-fxo8 (2026-12-12): add Release contract (semver bump promises across all shipped inputs since last publish-info source-commit plus plugin commits, cura…
- `2026-12-07` **update** (2026-12-07-review-fixes:005): Defect fixes from an independent harness review (bead cr-r2pa.3.19; owner approval 2026-12-07, 'Go ahead'); coordinator-verified. Describes the current plugin …
- `2026-11-20` **update** (2026-11-20-lifecycle-bug-fixes-r2:002): Critic round 1, finding 8: skill-catalog.py now needs PyYAML, which the project environment declares, so the publish preflight runs it as uv run python instead…
- `2026-10-14` **adopt-merged** (2026-10-14-owner-review:001): Owner ruling: the 2026-08-11 merge target was never built, and the 2026-07-15 objections still hold (commit cadence, trunk and Conventional Commit defaults, de…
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
