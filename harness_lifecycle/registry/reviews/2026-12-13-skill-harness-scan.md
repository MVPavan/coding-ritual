# Skill review: merging `harness-status` into `harness-scan`

## 1. Set

| Skill | Repo | Path | Pinned commit |
|---|---|---|---|
| `harness-scan` | `coding-ritual` | `.agents/skills/harness-scan/SKILL.md` | `abd46538` |
| `harness-status` | `coding-ritual` | `.agents/skills/harness-status/SKILL.md` | `abd46538` |

## 2. ADLC and traits

- **Coordinate:** Both skills occupy `core · Improvement · Codification`.
- **Declared boundaries (`harness_lifecycle/registry/skills.yaml` at `abd46538`):**
  - `harness-scan`: `"Finds drift and unruled candidates in one reference harness and reports them; the decision is harness-evaluate, and the quick view across all harnesses is harness-status."`
  - `harness-status`: `"Summarises drift across every reference harness in one table without moving pins; candidates within one harness are harness-scan."`
- **Shared traits before merge (`trait-sharing.yaml`):** `drift-scan`, `pin-preserving-fetch`.
- **`distinct_from` variants (`trait-definitions.yaml`):** `pin-move-catalog-refresh` (`harness-scan`) is `distinct_from` `upstream-review-on-pin-move` (`playbook-skill-curation`); none of the other traits held by `harness-scan` or `harness-status` declare `distinct_from`.
- **Unique to `harness-status`:** `summary-table`, `scan-candidates`, `offline-continue`, `concise-output`.
- **Unique to `harness-scan`:** `resolve-target`, `gap-report`, `material-report`, `pin-move-catalog-refresh`, `beads-followup`, `reject-valid`.

## 3. Components

| # | Component | `harness-scan` (`abd46538`) | `harness-status` (`abd46538`) |
|---|---|---|---|
| C1 | Target resolution (one harness vs all) | `SKILL.md:9` | `SKILL.md:13` (flat `reference_harnesses/` loop; misses nested `kun/*`) |
| C2 | Drift command (`scan.py drift`, `--no-fetch`, pin-preserving) | `SKILL.md:11,29-30` | `SKILL.md:14-16,24-25` |
| C3 | Offline fault tolerance across multiple repos | — | `SKILL.md:26` |
| C4 | Concise multi-repo summary table + candidate callout | — | `SKILL.md:17-18,27` |
| C5 | Gap report (`registry.py gap`) + optional `--beads` | `SKILL.md:12-13,26` | — |
| C6 | Per-skill trait status (`registry.py status`) | `SKILL.md:17` (pin move only) | `SKILL.md:19` (excludes it) |
| C7 | Pin-move catalog refresh & handoff to `skill-curation` | `SKILL.md:16-23` | — |
| C8 | Read-only authority boundary (no pin moves, no ledger writes) | `SKILL.md:25-27,29` | `SKILL.md:24-25` |

## 4. Matrix

| Component | `harness-scan` | `harness-status` |
|---|---|---|
| C1 Target resolution | ✓ (single) | ~ (flat all) |
| C2 Pin-preserving drift + `--no-fetch` | ✓ | ✓ |
| C3 Offline continue | — | ✓ |
| C4 Multi-repo summary table + callout | — | ✓ |
| C5 Gap report + `--beads` | ✓ | — |
| C6 Trait curation status | ~ | — |
| C7 Pin-move catalog refresh + handoff | ✓ | — |
| C8 Read-only authority boundary | ✓ | ✓ |

## 5. Differences

- **C1/C2:** Both skills invoke the exact same `scan.py drift` command under the same pin-preserving and `--no-fetch` rules. `harness-status`'s flat directory glob breaks on the 12 nested submodules under `reference_harnesses/kun/*`; discovering submodule paths from `.gitmodules` inside `harness-scan` fixes that defect cleanly.
- **C3/C4 vs C5/C6/C7:** `harness-status` adds only a 3-line sweep wrapper (table, offline continue, concise output) that points straight back to `harness-scan`. Folding the all-submodules sweep into `harness-scan` eliminates an extra skill and removes two shared-trait justifications without losing any behavior.

## 6. Verdict

**Substitutes (merge `harness-status` into `harness-scan`).** Keep `harness-scan` as the single survivor (made model-invocable per owner ruling 2026-12-13): take `summary-table`, `scan-candidates`, `offline-continue` and `concise-output` from `harness-status`, replace the flat directory loop with `.gitmodules` discovery, add `registry.py status` and ADLC/trait framing for catalogued single-harness scans, and retire `harness-status` (removing its folder and `repo-owned` line).

## 7. Coverage and unverified behavior

This review is a static source-level comparison of both `SKILL.md` files and their registry metadata at `abd46538`. It did not execute live model-triggering trials or measure actual invocation frequency for either description; trigger behavior after making `harness-scan` model-invocable is unverified by this comparison.
