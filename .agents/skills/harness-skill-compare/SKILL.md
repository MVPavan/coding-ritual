---
name: harness-skill-compare
description: Use for a substantive comparison of two or more skills' triggers, ADLC placement, traits, behavior or curation choices; evaluating one candidate for a recommendation is harness-evaluate, and scanning submodules for drift is harness-scan. Scale narrow overlap questions to the relevant branches.
---

# Harness Skill Compare

Compare selected skills at the depth the question requires, grounded in our ADLC
lifecycle placement and trait vocabulary.

## 1. Consult the registry first

Before reading full skill bodies, check `harness_lifecycle/registry/`:

- `INDEX.md` for **ADLC coordinates** (`domain · stage · sub-stage`) and
  declared boundaries;
- `traits/ours.yaml`, `traits/<harness>.yaml` and `trait-definitions.yaml` for
  each compared skill's atomic traits;
- `uv run python harness_lifecycle/registry/registry.py overlap <unit>` for
  exact shared traits, cross-unit `distinct_from` neighbours and
  `.repo-context` co-holders;
- `skill-records/` for lineage, history and earlier reviews, and
  `references/<harness>.md` for rulings on reference capabilities.

## 2. Scale to the question and authority

- **Read-only chat mode** (narrow overlap questions, or any call from
  `harness-evaluate`): Read descriptions, ADLC boundaries, trait overlap and the
  relevant body branches (plus direct dependencies). Keep the comparison in chat
  and write no file.
- **Durable skill review file** (only during an authorized `skill-curation`
  merge, split, upgrade or rebuild operation): Inventory all shipped
  instructions, metadata, traits and scripts, distinguishing inspected code from
  executed behavior, and write the review file below. Use configured bounded
  delegation only when helpful.

## 3. Durable skill review file (authorized curation only)

Write `harness_lifecycle/registry/reviews/<yyyy-mm-dd>-skill-<our-skill>.md`
(`harness_lifecycle/registry/README.md` §5a) with these sections in order:

1. **Set:** our skill and each counterpart, with repo, path and pinned commit
   (or tree/content digest for an ad-hoc external source).
2. **ADLC and traits:** coordinate (`domain · stage · sub-stage`), declared
   boundaries, shared traits and `distinct_from` variants from the registry.
3. **Components:** each behavioral component (step, gate, template, rule,
   heuristic, red-flag table) with `file:line`. A heading is not a component.
4. **Matrix:** one row per component, one column per skill: `✓` present, `~`
   variant, `—` absent.
5. **Differences:** for every `~` row and differing `✓` row, how each skill
   realises it and which mechanism is stronger, with the reason.
6. **Verdict:** substitutes or complements; what to take, from where and what
   to leave, each with its reason.

State coverage and unverified behavior; description text alone does not prove
actual invocation frequency. Comparison is read-only on the compared skills.
Rulings and edits belong to `.agents/skills/mvp-mode/playbooks/skill-curation.md`,
which cites the review in each event's `evidence`.
