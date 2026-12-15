---
name: harness-scan
description: Use to check upstream drift across all reference_harnesses submodules, or drift, unruled gaps and trait-curation status for a named submodule without moving pinned commits. Evaluating one capability or an external URL is harness-evaluate; deep side-by-side comparison is harness-skill-compare; recording rulings or adopting is the skill-curation playbook.
---

# Harness Scan

Inspect upstream drift across `reference_harnesses/` submodules, plus unruled
gaps and trait-curation status for catalogued harnesses, without moving pinned
commits.

## Sweep all reference harnesses (no name given, or `--all`)

1. Discover every submodule under `reference_harnesses/` from `.gitmodules`
   (including nested paths such as `reference_harnesses/kun/*`) — never assume a
   single flat directory level.
2. For each submodule path, run:
   `uv run python harness_lifecycle/scan.py drift <path>`
   Pass `--no-fetch` when offline or when network access is outside the request.
   If a fetch fails, note it and continue with the remaining submodules.
3. Report one concise summary table:
   `repo | added | removed | changed (material) | minor`
   plus a one-line recommendation naming repos with material changes for a
   single-harness scan. Do not dump full diffs.

## Scan one reference harness (`<name>` or `<path>`)

Resolve the named submodule path from `.gitmodules` (ask only when ambiguous)
and distinguish that **submodule path** (for example `reference_harnesses/kun/firstmate`)
from its **catalog identifier** (`harness_lifecycle/catalogs/<catalog-name>.json`):

1. Run `uv run python harness_lifecycle/scan.py drift <submodule-path>` (or
   `--no-fetch`).
2. Check whether `harness_lifecycle/catalogs/<catalog-name>.json` exists:
   - **Catalog present:** run
     `uv run python harness_lifecycle/registry/registry.py gap harness_lifecycle/catalogs/<catalog-name>.json`
     (pass the explicit catalog path so `gap` reads the catalog rather than a
     directory under `reference_harnesses/`; lists capabilities never ruled on,
     changed upstream since their ruling, present in our harness but unruled,
     or removed upstream) and
     `uv run python harness_lifecycle/registry/registry.py status <catalog-name>`
     (per-skill trait-curation stage: not analysed, needs re-analysis, reported,
     decided).
   - **No catalog yet:** report explicitly that `gap` and `status` are
     unavailable because no catalog exists for this submodule yet; never write a
     catalog without authorization.

Report material drift and candidate capabilities framed by **ADLC coordinates**
(`harness_lifecycle/adlc/GUIDE.md`, `harness_lifecycle/registry/INDEX.md`) and
our current trait coverage (`traits/ours.yaml`). Route a single capability that
needs a recommendation to `harness-evaluate`.

## Authorized pin moves

When an authorized pin move happens, regenerate the catalog at the new pin with
an explicit `--out` path (adding `--name <catalog-name>` when `<catalog-name>`
differs from the submodule's directory basename) and confirm its `source_commit`
matches the authorized pin before checking status:

```bash
uv run python harness_lifecycle/scan.py catalog <submodule-path> \
  --out harness_lifecycle/catalogs/<catalog-name>.json
uv run python harness_lifecycle/registry/registry.py status <catalog-name>
```

Verify that the catalog's `source_commit` equals `git -C <submodule-path> rev-parse HEAD`,
then hand the release review to the `skill-curation` playbook
(`.agents/skills/mvp-mode/playbooks/skill-curation/upstream-review.md`, or report
that route to the parent inside a delegated task); do not run the upstream
review here.

## Authority boundaries

- Fetch updates local ref caches only; never move submodule pins without
  explicit authorization.
- Scanning authorizes no catalog writes, ledger records, trait edits or
  adoptions. When filing follow-up work is authorized and a catalog exists,
  `registry.py gap harness_lifecycle/catalogs/<catalog-name>.json --beads`
  prints creation commands to review without running them.
- Reject or defer is a valid outcome when a candidate adds no durable
  behavioral value.
