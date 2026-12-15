---
name: harness-evaluate
description: Use to evaluate one reference-harness capability or an ad-hoc external skill/URL against this repository's ADLC coordinates and trait vocabulary, recommending adopt, adapt, reject or defer with no edits. Scanning submodules for drift is harness-scan; deep side-by-side skill comparison is harness-skill-compare; recording rulings or adopting is the skill-curation playbook.
---

# Harness Evaluate

Evaluate one external capability — either inside a pinned `reference_harnesses/`
submodule or from an ad-hoc external repository/URL — against our shared
harness, returning evidence and a recommendation with no project edits or ledger
writes.

## 1. Read the primary source and closest local peer

- **Pinned reference-harness capability:** Read the candidate's canonical source
  folder (including references and scripts) under `reference_harnesses/`, plus
  any prior ledger decision in `harness_lifecycle/registry/references/<harness>.md`
  and `traits/<harness>.yaml`. Reference submodules remain read-only.
- **Ad-hoc external skill, repository or URL (not in `reference_harnesses/`):**
  Fetch the primary source read-only into gitignored `scratchpad/` — never judge
  from memory or secondary summaries. Record immutable provenance: upstream URL,
  pinned commit or git tree SHA (when available) and the fetched file's SHA-256
  digest.
- **Closest local implementation:** Always read the closest existing skill,
  playbook or policy file in this repository before judging overlap or gain.

## 2. Place on the ADLC and map traits

1. **ADLC coordinate:** Place the candidate on `domain · stage · sub-stage`
   (`harness_lifecycle/adlc/GUIDE.md` §1) and inspect every active unit already
   in that sub-stage via `harness_lifecycle/registry/INDEX.md`.
2. **Trait comparison:** Extract the candidate's concrete mechanisms and compare
   them against `harness_lifecycle/registry/trait-definitions.yaml` and the
   nearest local peer's entry in `traits/ours.yaml` (run
   `uv run python harness_lifecycle/registry/registry.py overlap <nearest-peer>`
   when checking shared or `distinct_from` traits). Separate:
   - mechanisms we already hold;
   - deliberate variants where our trade-off differs;
   - genuine gaps worth considering.
3. Call `harness-skill-compare` in **read-only chat mode** (writing no review
   file) when the evaluation needs a component-by-component comparison against
   an existing skill.

## 3. Weigh five dimensions

Compare the candidate on:

- **Behavioral gain** over what our nearest unit already enforces;
- **Overlap and boundary ownership** (new standalone unit vs fold into an
  existing unit vs separate plugin for a distinct runtime/dependency boundary);
- **Dependencies** (tools, CLIs, trackers, other skills);
- **Context cost** (model-invocable vs slash-only `disable-model-invocation: true`,
  plus reference size);
- **Maintenance** (how often upstream churns and how tightly coupled it is).

## 4. Return a recommendation (stop before edits)

Recommend one disposition with cited evidence:

- `adopt` (take whole) or `adopt-merged` / adapt (borrow the smallest useful
  mechanisms, rewritten in our words);
- `reject` (not taken, on merit);
- `defer` (with a concrete `revisit_when` trigger);
- `out-of-scope` (not our kind of work).

If recommending adoption or adaptation, state the proposed target (existing
skill vs new standalone unit), proposed ADLC coordinate and boundary, and
whether it should be model-invocable or slash-only.

Inspection alone authorizes no adoption, file edits, submodule changes or ledger
writes. Once the owner rules, hand off recording, implementation, `registry.py`
updates and review to `.agents/skills/mvp-mode/playbooks/skill-curation.md`.
