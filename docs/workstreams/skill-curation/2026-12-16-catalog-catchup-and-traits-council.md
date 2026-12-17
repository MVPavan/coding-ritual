# 2026-12-16 Catalog Catch-Up Analysis & `[model.pro]` Traits Council Report

> **Status:** Working-tree catch-up changes on `dev` (HEAD `a8d6ed13`) remain **uncommitted and unsealed** pending owner disposition of the `[model.pro]` Model Council recommendation. All findings below are verified against primary repository artifacts and the independent council reports under `scratchpad/council/traits-usefulness-2026-12-16/`.

---

## 1. Executive Summary

1. **Upstream catalog catch-up prepared (uncommitted on `dev`, `mvp-harness` on `main` at `c9f4639`):**
   - Covered the three remaining active cataloged reference harnesses: `agent-skills` (`aeac41d4`), `mattpocock_skills` (`4ae2317d`), and `cursor_plugins` (`pstack` only, `2776ddd2`; ignoring `harness/pstack/claude-code` copy and the 184 non-`pstack` monorepo plugins).
   - Retired local `resolving-merge-conflicts` (with council caveat in §3.2 below), folded `constraint-driven-development` and the substantive `agent-skills` diffs in our own words into `security`, `review`, `performance-optimization`, and `to-spec`, updated `publish-manifest.txt` (`expect template/agents/skills 61`) and `CHANGELOG.md` (`[Unreleased]` breaking removal), and drafted the `mvp-minimal` plugin spec (`docs/specs/2026-12-16-mvp-minimal-plugin.md`, bead `cr-0r3j`).
   - All local non-ledger gates passed: `skill-catalog.py --check` (65 skills: 37 model-invocable, 28 slash-only; 112 slash refs, 162 path refs, 36 principle citations, 65 `openai.yaml` sidecars), `sync-codex.py --check`, `registry.py hash`, and `publish-plugin.sh --check --allow-dirty` (61 shipped skills, provider-neutrality clean).
2. **Stage 3 validator wall encountered:**
   - Attempting to record unit-first whole-skill `adopt` / `adopt-merged` events (piloting `cr-1clr`) into `harness_lifecycle/registry/ledger/2026-12-16-catalog-catchup.jsonl` hit `curation/registry/ledger.py:184-210` and `curation/registry/checks/traits.py:364-373` (`WHOLE_SKILL_KINDS = {"defer", "reject", "out-of-scope"}`, tested at `tests/curation/test_registry.py:1871-1912`), which refuse any whole-skill adoption on an unanalysed upstream skill even when `trait_level: false`.
3. **`[model.pro]` Model Council verdict on traits (`cr-r2pa.3.36` & `cr-1clr`):**
   - Saved `[model.pro]` in `.delegation/councils.toml` (members: `gpt-6.3-astra` high, `claude-opus-5-5` high, `gemini-4-neon` high; judge: `gpt-6.3-astra` high).
   - **Judge ruling:** **Yes, traits have specific, narrow value — retire compulsory universal tagging, but preserve live enforceable adoption obligations (1,194 retained delivery links across 68 destinations, 57 multi-destination upstream units), selective unit-first intake exceptions, and a smaller playbook step/call graph.** Reject both an unvalidated 5-line `_is_trait_level` bypass and a naive single-target flat `decisions.yaml` (which drops 179 checked delivery links) or catalog-only playbook check (which breaks 72 of 76 playbook delivery links).

---

## 2. Newly Cataloged & Drifted Upstream Skills Analysis

### 2.1 `reference_harnesses/agent-skills` (`7676817..aeac41d4` — 2 new, 22 changed)

| Capability | Upstream Status | Proposed Ruling | Local Destination / Disposition | Notes & Council Verification |
|---|---|---|---|---|
| `skill:skills/constraint-driven-development` | New | `adopt-merged` (partial) | `review/references/code.md` (5-move quality-bar weakening guard, external-vs-suite check independence); `security/references/boundary-controls.md` (mandatory `--redact` secret-scanner output redaction); `performance-optimization/SKILL.md` (ratchet baseline floors) | Declined competing root `CONSTRAINTS.md`, automatic thresholds, and Node script. Council confirmed partial multi-destination split (`consolidation.md:91`). |
| `command:commands/constraints` | New | `reject` | — | Command wrapper for declined `CONSTRAINTS.md` workflow. |
| `skill:skills/security-and-hardening` | Changed (+106/-357 + 324-line ref) | `adopt-merged` | `security/SKILL.md` + `security/references/boundary-controls.md` | Folded shared-store rate limiting, destructive derived-path guard triad, and personal-data privacy/retention/third-party consent/configurable policy. |
| `skill:skills/performance-optimization` | Changed | `adopt-merged` | `performance-optimization/SKILL.md` + `references/measurement-recipes.md` | Folded `Sort`-node diagnosis, composite index column order, leading-wildcard B-tree limits, and write-heavy table overhead. Existing `EXPLAIN (ANALYZE, BUFFERS)` / `ANALYZE` / selectivity / function-on-column guidance was already present locally. |
| `skill:skills/spec-driven-development` | Changed | `adopt-merged` | `to-spec/SKILL.md` | Folded Phase 0 multi-capability scope map + external artifact ownership. Note: prior checkpoint resolved to `settle-open-questions`; new destination `to-spec` must be captured explicitly. |
| `skill:skills/code-review-and-quality` | Changed (+3/-1) | `adopt-merged` | `review/references/code.md` | Folded inline pasted-diff review scope and conditional reversible mutation regression check (preserving read-only review authority). |
| `skill:skills/documentation-and-adrs` | Changed | `adopt` (re-baseline) | `domain-modeling` / `unslop` | Local `unslop/SKILL.md:9-17` and `domain-modeling/ADR-FORMAT.md:19-21` already cover source-preserving prose and optional `proposed` status; council noted verifying command-testing semantics (`consolidation.md:89`). |
| `skill:skills/interview-me` | Changed (+10 lines) | **Requires explicit exception** | `settle-open-questions` | **Council catch (`consolidation.md:84`):** Upstream `interview-me/SKILL.md:124-130,215,234` added a blanket post-confirmation stop ban (no tools / no downstream work), conflicting with `settle-open-questions/SKILL.md:74-97` (which writes a record). Must be explicitly declined rather than treated as a minor tweak. |
| `skill:skills/idea-refine` | Changed (+20/-5) | Review & re-baseline | `settle-open-questions` | **Council note (`consolidation.md:88`):** Includes routing exclusions and rationalizations (`U/idea-refine/SKILL.md:12-19,163-172`) beyond a 1-line description edit; confirm disposition explicitly. |
| `skill:skills/debugging-and-error-recovery`, `incremental-implementation`, `source-driven-development`, `test-driven-development` | Changed (+1/-1 desc) | `adopt` (re-baseline) | `systematic-debugging`, `to-plan`, `research`, `tdd` | Confirmed +1/-1 description-only diffs (`consolidation.md:82`). |
| `skill:skills/deprecation-and-migration`, `observability-and-instrumentation`, `shipping-and-launch` | Changed | `defer` (re-confirm) | — | Re-confirm `defer` with concrete `revisit_when`. |
| `agent:agents/test-engineer`, `command:commands/{plan,review,spec}`, `hook:hooks/session-start`, `plugin:agent-skills`, `skill:skills/{planning-and-task-breakdown,using-agent-skills}` | Changed (8 items) | `reject` (re-confirm) | — | Re-confirm `reject` at `aeac41d4`. |

### 2.2 `reference_harnesses/mattpocock_skills` (`84fdeff..4ae2317d` — 2 changed, 1 removed)

- `plugin:mattpocock-skills` (`1.2.3 → 1.3.2`): re-confirm `reject` (umbrella packaging).
- `skill:skills/productivity/grill-me` (1-line edit): re-confirm `reject` (alias to `/grilling`).
- `skill:skills/engineering/resolving-merge-conflicts`: removed upstream in `1.3.2`; local skill folder removed in working tree (see §3.2 for council caveat on uncovered duties).

### 2.3 `reference_harnesses/cursor_plugins` (`2776ddd2` — scoped strictly to `pstack`)

- `agent:pstack/agents/comment-sicko` + `agent:harness/pstack/claude-code/agents/comment-sicko`: `reject` (behavior already covered by `no-comments` skill and principle).
- `agent:pstack/agents/poteto-agent` + `agent:harness/pstack/claude-code/agents/poteto-agent`: `reject` (provider-specific delegate agent superseded by our `delegation` skill and `.delegation/roster.toml`).
- The remaining 184 non-`pstack` monorepo capabilities stay out of scope.

### 2.4 Local Uncommitted Artifacts on `dev` + `mvp-harness`

- **Edited local skills (6):** `.agents/skills/security/{SKILL.md,references/boundary-controls.md}`, `.agents/skills/review/references/code.md`, `.agents/skills/performance-optimization/{SKILL.md,references/measurement-recipes.md}`, `.agents/skills/to-spec/SKILL.md`, `.agents/skills/land/SKILL.md`, `.agents/skills/mvp-mode/references/catalog.md`.
- **Deleted local skill (1):** `.agents/skills/resolving-merge-conflicts/{SKILL.md,agents/openai.yaml}`.
- **Local trait & registry drafts (unsealed):** 15 atomic trait definitions added to `harness_lifecycle/registry/trait-definitions.yaml` (3,093 → 3,108), updated `harness_lifecycle/registry/traits/ours.yaml` (all 6 `tree_hash`es current), updated `harness_lifecycle/registry/skills.yaml`, empty open round `harness_lifecycle/registry/ledger/2026-12-16-catalog-catchup.jsonl` (header only).
- **Submodule `mvp-harness` (`main@c9f4639`):** `plugins/mvp-plugin/publish-manifest.txt` (`expect template/agents/skills 61`) and `plugins/mvp-plugin/CHANGELOG.md` (`[Unreleased]` breaking removal note).
- **New spec & council config:** `docs/specs/2026-12-16-mvp-minimal-plugin.md` (30 skills: 20 MI / 10 slash-only; tracked in bead `cr-0r3j`), `.delegation/councils.toml` (`[model.pro]`, `default_model = "pro"`).

---

## 3. `[model.pro]` Model Council Synthesis (2026-12-16)

**Configuration & verified models:**
- Brief: `scratchpad/council/traits-usefulness-2026-12-16/BRIEF.md`
- Members: `astra` (`codex` / `gpt-6.3-astra`, `reasoningEffort: high`, `astra.md`), `opus` (`claudeAgent` / `claude-opus-5-5`, `effort: high`, `opus.md`), `neon` (`antigravity` / `gemini-4-neon-high`, `thought_level: high`, `neon.md`)
- Judge: `gpt-6.3-astra` (`codex`, `reasoningEffort: high`, `consolidation.md`)

### 3.1 Verified Baseline Metrics (Dec 11 `a3f07a09` → Dec 16 Disk)

- **Activity:** 120 ledger headers (119 sealed, 1 open), 5,056 events. Dec 11–16 has 10 sealed rounds, 61 events (37 subjects, **0 upstream events**); excluding the 2 Dec 11 placement rounds leaves 34 events on 23 subjects. Activity gate for `cr-r2pa.3.36` is met for routine local tagging.
- **Vocabulary & singleton entropy:** `trait-definitions.yaml`: 3,007 → 3,093 → **3,108** definitions (19 retired; **72** unused total vs 44 on Dec 9). Active `ours.yaml`: **1,569** top-level traits (1,487 singletons = 94.8%); **1,824** including playbook `steps[].actions` (1,712 singletons = **93.9%**, up from 93.4% on Dec 9). Of 86 committed Dec 11–16 additions, 83 are single-holder; all 15 uncommitted additions today are single-holder.
- **Overlap signal:** Running `registry.py overlap` on today's 5 edited skills produced 0 new exact shares and 4 new neighbor hints (all derived from manually authored `distinct_from` links added in the same edit).
- **Code & storage footprint:** `curation/registry/` = **9,622 LOC** (31 files); `tests/curation/` = **7,501 LOC** (16 files, 220 tests); `curation/scan/` = **1,311 LOC**; `harness_lifecycle/registry/` = **18.16 MiB** (`skills.yaml` + `owners.yaml` + `INDEX.md` = 89.6 KiB). One timed `registry.py check` took ~5.1–6.3s.

### 3.2 Key Council Disputes & Judge Rulings

| Dispute | Member Split | Verified Evidence & Judge Ruling |
|---|---|---|
| **Retained obligations vs flat `decisions.yaml`** | Astra: keep live obligations; Opus: fresh ~400–600 LOC capability registry; Neon: flat single-target `decisions.yaml` + archive all. | **Uphold Astra.** **1,194 retained delivery links** span 68 local destinations from 91 supplying upstream units (**57** feed 2–6 destinations). A single-target export drops **179** checked links across 60 units; deletion probes confirmed `_check_trait_level` catches removed local obligations (`hand-first-recipe`, `missing-seam-finding`). |
| **Playbook shadow YAML vs `skill-catalog.py`** | Astra: keep graph; Opus: keep calls/loads; Neon: drop shadow YAML for `skill-catalog.py`. | **Keep slimmed graph (step IDs, calls, loads, action anchors, explicit `needs`); drop duplicate hand-written `when` prose once condition-change tests pass.** 72 of 76 playbook delivery links depend on step action lists, and `skill-catalog.py` cannot inspect bare backticked calls (e.g. `feature.md:74`) or callee `needs`. |
| **Unblocking today's round (`_is_trait_level`)** | Opus: 5–10 line patch to honor `trait_level: false`; Neon: wait for retirement; Astra: hold open for pilot. | **Reject unvalidated 5-line bypass.** Without explicit source/exception/destination validation, flipping `trait_level: false` silently bypasses completeness checks. Hold `2026-12-16-catalog-catchup` open until owner approves either the explicit unit-first schema or a rescoped split. |
| **Retiring `resolving-merge-conflicts`** | Uncommitted draft removed folder citing `AGENTS.md` Safety. | **Council caveat (`consolidation.md:112`):** `resolving-merge-conflicts/SKILL.md:6-15` also carried conflict-capture, dual-intent preservation, abort-gate, and whole-index checks not covered by `AGENTS.md:83-89`, while `land/SKILL.md:3,11-12` excludes conflicted merges. Confirm explicit acceptance of dropping those duties (or keep a short note) before retiring. |
| **Bead dispositions (`cr-r2pa.3.36` & `cr-1clr`)** | Neon: close `cr-r2pa.3.36` (full retire) & `cr-1clr` (`wontfix`); Opus: close both; Astra: bounded retire on `cr-r2pa.3.36`, keep `cr-1clr` open. | **Judge ruling:** Under `cr-r2pa.3.36`, recommend **retiring compulsory universal tagging** (T1–T6 on routine edits, blanket Stage 1–3 extraction, mandatory `overlap`, blanket `trait-sharing.yaml`, live `TRAITS.md`) while keeping enforceable adoption obligations, unit-first checkpoints with explicit exceptions, and the trimmed playbook graph (~570–1,300 changed/new production LOC + ~500–1,200 test LOC). Keep **`cr-1clr` open** for a real side-by-side comparative pilot on frozen pinned inputs (a description diff, `interview-me`'s stop-rule conflict, and `constraint-driven-development`'s multi-destination split) unless owner explicitly supersedes it. |

---

## 4. Open Owner Decisions Before Touching `dev` Catch-Up

1. **Trait architecture ruling (`cr-r2pa.3.36` / `cr-1clr`):** Adopt the judge's bounded retirement (~570–1,300 LOC, keeping live multi-destination obligations & trimmed playbook graph), Opus's fresh ~400–600 LOC capability registry, or Neon's full decoupled retirement?
2. **`2026-12-16-catalog-catchup` disposition:** Hold open, rescope to land the local skill edits + negative rulings now, or run the `cr-1clr` side-by-side pilot first? (And confirm disposition of `interview-me`'s stop-rule conflict and `resolving-merge-conflicts`'s uncovered duties.)
3. **Full primary council artifacts:** `scratchpad/council/traits-usefulness-2026-12-16/{BRIEF.md,astra.md,opus.md,neon.md,consolidation.md}`.
