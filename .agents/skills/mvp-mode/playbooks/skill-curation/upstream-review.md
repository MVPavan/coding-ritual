# Upstream review: a reference harness released

Unit: one harness, from the pinned commit to the new one. Skills are ruled
trait by trait, so a release review covers only what changed and never
re-decides an earlier take or decline. Other kinds (agents, commands, hooks)
keep one ruling per capability. Traits and their rules:
`harness_lifecycle/registry/README.md` §4a; the stages and status: §5c; the ruling rules: §5b.

1. **What needs analysis.** Distinguish the submodule path from `.gitmodules`
   (`<submodule-path>`, for example `reference_harnesses/superpowers` or
   `reference_harnesses/kun/firstmate`) and its top-level catalog identifier
   (`<catalog-name>`, the stem of `harness_lifecycle/catalogs/<catalog-name>.json`).
   Run `uv run python harness_lifecycle/scan.py drift <submodule-path>`
   and (when a catalog exists)
   `uv run python harness_lifecycle/registry/registry.py gap harness_lifecycle/catalogs/<catalog-name>.json`
   (or `harness-scan`). Pass the explicit catalog JSON path to `gap` so it
   reads the catalog rather than preferring a directory under
   `reference_harnesses/`.
   Add `--no-fetch` to `drift` when offline or when network access is outside the
   request, and report drift against the locally available upstream ref.
   With the owner's authorization, move the pin and regenerate the catalog
   (`uv run python harness_lifecycle/scan.py catalog <submodule-path> --out harness_lifecycle/catalogs/<catalog-name>.json`,
   adding `--name <catalog-name>` when `<catalog-name>` differs from the
   submodule's directory basename), confirming its `source_commit` matches the
   authorized pin.
   `registry.py status <catalog-name>` then shows each skill's
   stage: *not analysed* (new) or *needs re-analysis* (its folder's
   `tree_hash` changed). Every other skill keeps its stage.
2. **Analysis.** For each new or changed skill, list its traits in two
   passes:
   1. **Extract blind.** An agent reads only the upstream skill folder (and,
      for a changed skill, `git diff <accepted sha>..<new sha> -- <folder>`)
      and lists every material mechanism, one line each, by the rules in
      README §4a. Its brief does not name the trait files, so the existing
      vocabulary cannot anchor it.
   2. **Map**, as a separate pass: each extracted line gets an existing
      trait ID when the mechanism is the same, is split when it only partly
      matches, or gets a new definition. A looser or stricter variant is a
      new trait with `distinct_from`.

   Add the result to the skill's entry in `harness_lifecycle/registry/traits/<catalog-name>.yaml` as
   a new analysis at the new sha, named by `proposed`: for a changed skill,
   `added`, `changed` (same meaning) and `removed` traits from the diff;
   untouched traits stay. Never edit an earlier analysis.
3. Evaluate each **new non-skill** capability by `candidate-evaluation.md`.
4. **Report.** `registry.py report draft <catalog-name> --skill <id> --with <our
   skill|none>` per skill. Pick the compared skill from the pairing signals
   (trait overlap, placement, and purpose: what each produces and when it
   fires); set `pairing.flag` with the reason when they disagree. The tool
   fills the facts; only the compared skill or AGENTS.md makes a trait
   present, and a trait elsewhere in our skills is never coverage. The
   author fills, per row:
   - `ours` citations (`file:line`) for a `present` or `variant` row;
   - the recommendation: `present` → adopt, delivered; `variant` → adopt
     modified (`via`, `modification`) when our difference is deliberate,
     else adopt pending an edit; `absent` → adopt pending an edit, `defer`
     (`revisit_when`), `reject` (reason or rule) or `out-of-scope`;
   - **the prompting-guide check** on every adopt row: the wording our
     target will carry, against `harness_lifecycle/prompting-guides/GUIDE.md` rule IDs and
     the writing principles of `authoring-for-agents` (`ok`; `reword`, an
     adopt pending with `rewording`; `conflict`, recommend reject).
5. **Critics.** One checks the blind lists against the folders (nothing
   missed or bundled) and the mappings (nothing forced); one checks the
   facts against the files, the recommendations against step 4 and the
   guide verdicts. Their verdicts go in the report's `analysis_critic` and
   `comparison_critic`. Then `registry.py report seal <path>`.
6. **The owner rules** each in-scope trait. Open a round. Record one trait
   event per in-scope trait, citing the report (`record` refuses a stale row
   or a broken rule), and one checkpoint per reviewed skill at the new pin
   whose kind agrees with its traits (README §5b). A skill not analysed may
   be ruled whole (`defer`, `reject`, `out-of-scope`). Promote each
   decided entry (`accepted` ← the proposed sha, `proposed` ← null). Then
   `build`, `check` and `status`.
7. Move the submodule pointer in the same commit as the report, the round,
   the catalog and the trait files.
8. When a pending adoption's edit lands, record the completing `adopt` with
   `record --supersedes <pending id>` in the same change as the edit, and
   refresh the skill's `tree_hash` via `registry.py hash`.
