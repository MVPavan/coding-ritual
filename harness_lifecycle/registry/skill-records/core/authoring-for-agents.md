---
skill: authoring-for-agents
domain: core
stage: Improvement
substage: Codification
secondary: []
family: agent-doc-authoring
aliases: []
status: active
---
# authoring-for-agents

Use when writing or changing the text of agent instructions (AGENTS.md, a skill, playbook or principle, or its description). Skip spelling or formatting fixes unless the project's routing sends them here; adding, placing, merging or retiring a unit where a project has a curation playbook follows that playbook, and prose a person reads is unslop.

**Boundary:** Writes or changes our own agent instructions and their triggers; judging upstream capabilities is the harness-* skills, and porting assets to Codex is migrate-claude-to-codex.

<!-- registry:generated traits -->
- `surface-choice`: Choose the right owner for an instruction — policy file, project document with a pointer, skill, manual alias, conditional reference, or an existing hook or check — and search for an existing owner first.
- `activation-boundary`: Put the activation boundary first — positive cases and the nearest misleading case to skip — and let a description select rather than duplicate the workflow.
- `inline-vs-disclose`: Inline what every branch needs and disclose branch-specific material behind a conditional pointer. (An unconditional read saves no context.)
- `outputs-and-authority`: State outputs, material invariants, authority boundaries and stop conditions explicitly.
- `one-effective-instruction`: Prefer one effective instruction over repeated prohibitions or ritual steps, treating wording techniques as hypotheses rather than laws.
- `context-pointers`: Write a pointer that names the material and the condition for reaching it, front-loading the trigger. (Also distinguishes the nearest competing workflow.)
- `two-loads`: Weigh always-loaded context cost on the agent against cognitive load on the human. (Judges savings by the full read path rather than entrypoint length.)
- `completion-criteria-clarity`: End each step on an observable, checkable done-or-not-done criterion that resists premature completion.
- `precision-and-discretion`: Match prescription to fragility: exact recipes for deterministic operations, judgment for context-dependent choices.
- `single-source-of-truth`: Keep each meaning in one authoritative place so changing it is a one-place edit.
- `environment-as-cache`: Point to authoritative commands and lookups instead of copying volatile facts the agent can find itself.
- `decision-relevance-pruning`: Keep only content that changes the agent's decisions, such as conventions, non-obvious failure modes, required interfaces and invariants.
- `no-op-deletion`: Delete instructions the model already follows by default.
- `unsupported-claim-removal`: Remove unsupported claims and invented thresholds from instructions.
- `skill-packaging`: Keep one canonical directory per workflow with a SKILL.md, adding references only for substantial conditional material and scripts for reusable mechanical work.
- `invocation-mode`: Choose model-invoked or user-invoked activation, setting the disable-model-invocation flag for manual workflows.
- `invocation-sidecar-sync`: Pair the manual-invocation flag with the provider's implicit-invocation policy and regenerate the catalog and sidecars together after metadata edits.
- `compatibility-alias`: Keep a manual or legacy entrypoint as a thin pointer that delegates to the canonical owner, not as an independent workflow others auto-activate.
- `verification`: Inspect the diff for lost contracts, scale fresh-context and pressure trials to behavioural risk, and report unavailable behavioural checks as a limit instead of manufacturing evidence.
- `mechanical-vs-judgement`: Classify each finding as mechanical (a fixed syntactic pattern suiting a deterministic check) or judgement (cross-file consistency suiting a standards doc).
- `extend-existing-docs-first`: Prefer extending existing pointed-to documents before writing new ones.
- `check-pointer-not-restatement`: Once a check enforces a rule, replace the instruction that restated it with a pointer to the check.
- `judgement-lesson-failure-example`: When a recurring lesson needs judgement and cannot be checked, revise the instruction it implicates and add one example of the failure, rather than repeating or emphasising the rule.
- `build-check-over-rule`: Default to building a deterministic check over writing a prose rule for any mechanical finding. (Delivers sealed row 2026-10-30-mattpocock_skills-5beb35b:463: propose a new check before a prose rule and build it where authorized, where the definition defaults to building; T5.)
- `co-location`: Keep a concept's definition, rules and caveats under one heading so reading one part brings its neighbours.
- `completion-criteria-demand`: Phrase the criterion to demand thorough work, driving the legwork latent in its wording.
- `one-trigger-per-branch`: Give each trigger branch of a pointer one trigger, collapsing synonyms.
- `pointer-identity-trim`: Cut from a pointer any identity the target's own body already carries.
- `relevance-check`: Check every line still bears on the document's task, pruning stale or irrelevant ones. (Delivers sealed row 2026-10-30-mattpocock_skills-5beb35b:545: drops lines gone stale, where the definition checks every line; T5.)
- `sharpen-before-inline`: Fix a weakly reached must-have target by sharpening its pointer's wording first, inlining it only if that fails.
- `split-by-invocation`: Split off a model-invoked skill only when a distinct leading word should trigger it or another skill must reach it. (Delivers sealed row 2026-10-30-mattpocock_skills-5beb35b:539: a distinct trigger, where the definition says a distinct leading word; T5.)
- `fix-at-highest-level`: Try fixes for a repeated mistake in order of architecture, types, lint or CI, tests and finally docs, stopping at the highest level that works.
- `check-error-names-replacement`: Where wrong code can still compile, add a check whose message points at the specific file, type or function to use.
- `ratchet-on-common-patterns`: When a pattern is already widespread, fail only on changes that add more of it.
- `check-proved-on-real-mistake`: Show each new check failing against a mistake that actually occurred. (Delivers sealed row 2026-11-06-batch-p1:160: a real past mistake when one exists, otherwise a planted violation, saying which, where the definition requires a real one; T5.)
- `criterion-before-isolation`: Sharpen a vague completion criterion before considering hiding the later steps.
- `observed-rushing-context-isolation`: Hide post-completion steps only after sharpening the completion criterion has failed and rushing is observed, and only across a real context boundary such as a handoff or subagent.
<!-- /registry:generated traits -->

<!-- registry:generated lineage -->
- **superpowers:skill:skills/writing-skills** `reference_harnesses/superpowers/skills/writing-skills/SKILL.md` @ 44c9b2d
  - merged from: writing-for-agents
  - modified: absorb the information ladder, the two-loads model, pointer wording, the no-op test and negation scoping — the vocabulary for deciding what goes where
- **agent-skills:doc:docs/skill-anatomy.md**
- **superpowers:skill:skills/writing-skills** `skills/writing-skills/SKILL.md`
  - merged from: writing-for-agents
  - modified: absorb the information ladder, the two-loads model, pointer wording, the no-op test and negation scoping — the vocabulary for deciding what goes where
- **mattpocock_skills:skill:skills/productivity/writing-for-agents#context-pointers** `skills/productivity/writing-for-agents/SKILL.md` @ 5beb35b040e3de97e54fa9e386d7e42d15c295c2
- **mattpocock_skills:skill:skills/productivity/writing-for-agents#two-loads** `skills/productivity/writing-for-agents/SKILL.md` @ 5beb35b040e3de97e54fa9e386d7e42d15c295c2
- **mattpocock_skills:skill:skills/productivity/writing-for-agents#inline-vs-disclose** `skills/productivity/writing-for-agents/SKILL.md` @ 5beb35b040e3de97e54fa9e386d7e42d15c295c2
- **mattpocock_skills:skill:skills/productivity/writing-for-agents#completion-criteria-clarity** `skills/productivity/writing-for-agents/SKILL.md` @ 5beb35b040e3de97e54fa9e386d7e42d15c295c2
- **mattpocock_skills:skill:skills/productivity/writing-for-agents#single-source-of-truth** `skills/productivity/writing-for-agents/SKILL.md` @ 5beb35b040e3de97e54fa9e386d7e42d15c295c2
- **mattpocock_skills:skill:skills/productivity/writing-for-agents#environment-as-cache** `skills/productivity/writing-for-agents/SKILL.md` @ 5beb35b040e3de97e54fa9e386d7e42d15c295c2
- **mattpocock_skills:skill:skills/productivity/writing-for-agents#no-op-deletion** `skills/productivity/writing-for-agents/SKILL.md` @ 5beb35b040e3de97e54fa9e386d7e42d15c295c2
- **mattpocock_skills:skill:skills/productivity/writing-for-agents#invocation-mode** `skills/productivity/writing-for-agents/SKILL.md` @ 5beb35b040e3de97e54fa9e386d7e42d15c295c2
- **mattpocock_skills:skill:skills/productivity/writing-for-agents#model-facing-description** `skills/productivity/writing-for-agents/SKILL.md` @ 5beb35b040e3de97e54fa9e386d7e42d15c295c2
- **mattpocock_skills:skill:skills/productivity/writing-for-agents#human-facing-description** `skills/productivity/writing-for-agents/SKILL.md` @ 5beb35b040e3de97e54fa9e386d7e42d15c295c2 (pending cr-axdt.6.1)
- **mattpocock_skills:skill:skills/productivity/writing-for-agents#external-shared-reference** `skills/productivity/writing-for-agents/SKILL.md` @ 5beb35b040e3de97e54fa9e386d7e42d15c295c2
- **mattpocock_skills:skill:skills/productivity/writing-for-agents#empirical-instruction-default-check** `skills/productivity/writing-for-agents/SKILL.md` @ 5beb35b040e3de97e54fa9e386d7e42d15c295c2
- **mattpocock_skills:skill:skills/engineering/retro#mechanical-vs-judgement** `skills/engineering/retro/SKILL.md` @ 5beb35b040e3de97e54fa9e386d7e42d15c295c2
- **mattpocock_skills:skill:skills/engineering/retro#extend-existing-docs-first** `skills/engineering/retro/SKILL.md` @ 5beb35b040e3de97e54fa9e386d7e42d15c295c2
- **cursor_plugins:skill:pstack/skills/principle-encode-lessons-in-structure#judgement-lesson-example** `pstack/skills/principle-encode-lessons-in-structure/SKILL.md` @ 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe
- **cursor_plugins:skill:pstack/skills/principle-encode-lessons-in-structure#structural-fix-only** `pstack/skills/principle-encode-lessons-in-structure/SKILL.md` @ 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe
- **mattpocock_skills:skill:skills/engineering/retro#build-check-over-rule** `skills/engineering/retro/SKILL.md` @ 5beb35b040e3de97e54fa9e386d7e42d15c295c2
- **mattpocock_skills:skill:skills/productivity/writing-for-agents#co-location** `skills/productivity/writing-for-agents/SKILL.md` @ 5beb35b040e3de97e54fa9e386d7e42d15c295c2
- **mattpocock_skills:skill:skills/productivity/writing-for-agents#completion-criteria-demand** `skills/productivity/writing-for-agents/SKILL.md` @ 5beb35b040e3de97e54fa9e386d7e42d15c295c2
- **mattpocock_skills:skill:skills/productivity/writing-for-agents#one-trigger-per-branch** `skills/productivity/writing-for-agents/SKILL.md` @ 5beb35b040e3de97e54fa9e386d7e42d15c295c2
- **mattpocock_skills:skill:skills/productivity/writing-for-agents#pointer-identity-trim** `skills/productivity/writing-for-agents/SKILL.md` @ 5beb35b040e3de97e54fa9e386d7e42d15c295c2
- **mattpocock_skills:skill:skills/productivity/writing-for-agents#relevance-check** `skills/productivity/writing-for-agents/SKILL.md` @ 5beb35b040e3de97e54fa9e386d7e42d15c295c2
- **mattpocock_skills:skill:skills/productivity/writing-for-agents#sharpen-before-inline** `skills/productivity/writing-for-agents/SKILL.md` @ 5beb35b040e3de97e54fa9e386d7e42d15c295c2
- **mattpocock_skills:skill:skills/productivity/writing-for-agents#split-by-invocation** `skills/productivity/writing-for-agents/SKILL.md` @ 5beb35b040e3de97e54fa9e386d7e42d15c295c2
- **cursor_plugins:skill:pstack/skills/correct#build-check-over-rule** `pstack/skills/correct/SKILL.md` @ 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe
- **cursor_plugins:skill:pstack/skills/correct#structural-fix-only** `pstack/skills/correct/SKILL.md` @ 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe
- **cursor_plugins:skill:pstack/skills/correct#fix-at-highest-level** `pstack/skills/correct/SKILL.md` @ 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe
- **cursor_plugins:skill:pstack/skills/correct#check-error-names-replacement** `pstack/skills/correct/SKILL.md` @ 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe
- **cursor_plugins:skill:pstack/skills/correct#ratchet-on-common-patterns** `pstack/skills/correct/SKILL.md` @ 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe
- **cursor_plugins:skill:pstack/skills/correct#check-proved-on-real-mistake** `pstack/skills/correct/SKILL.md` @ 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe
- **mattpocock_skills:skill:skills/productivity/writing-for-agents#sequence-isolation** `skills/productivity/writing-for-agents/SKILL.md` @ 5beb35b040e3de97e54fa9e386d7e42d15c295c2
- **mattpocock_skills:skill:skills/productivity/writing-for-agents#criterion-before-isolation** `skills/productivity/writing-for-agents/SKILL.md` @ 5beb35b040e3de97e54fa9e386d7e42d15c295c2
- **mattpocock_skills:skill:skills/productivity/writing-for-agents#observed-rushing-context-isolation** `skills/productivity/writing-for-agents/SKILL.md` @ 5beb35b040e3de97e54fa9e386d7e42d15c295c2
<!-- /registry:generated lineage -->

<!-- registry:generated history -->
- `2026-11-27` **reject** (2026-11-27-prose-pass:080): Owner ruling B5 (b) 2026-11-27 (revision pass, bead cr-r2pa.3.4): no S5 carve-out for manual skills, which settles the deferral's revisit condition. The model …
- `2026-11-27` **update** (2026-11-27-prose-pass:021): Prose revision pass (bead cr-r2pa.3.4; owner ruling 2026-11-27 approving the ruling sheet as recommended). Wording, exits, conditions and routing lines revised…
- `2026-11-25` **update** (2026-11-25-repo-routes:004): Bead cr-e0a, unit U8 (owner rules on repo-owned units): Choose the surface gains four rows: a repository fact goes in a .repo-context overlay file; a repositor…
- `2026-11-20` **adopt** (2026-11-20-deferred-improvement:034): Owner ruling 2026-11-20 (conversation), deferred review, bead cr-r2pa.3.3. Adopted: only after an agent has been seen ending a step early because later steps a…
- `2026-11-20` **reject** (2026-11-20-deferred-improvement:033): Owner ruling 2026-11-20 (conversation), deferred review, bead cr-r2pa.3.3, accepting the report's reject recommendation. Ours lets familiar terms compress; hun…
- `2026-11-20` **adopt** (2026-11-20-deferred-improvement:032): Owner ruling 2026-11-20 (conversation), deferred review, bead cr-r2pa.3.3. Adopted: if an agent ends a step early because later steps are in view, first sharpe…
- `2026-11-20` **reject** (2026-11-20-deferred-improvement:031): Owner ruling 2026-11-20 (conversation), deferred review, bead cr-r2pa.3.3, accepting the report's reject recommendation. Discovery is already covered here: mvp…
- `2026-11-20` **reject** (2026-11-20-deferred-improvement:030): Owner ruling 2026-11-20 (conversation), deferred review, bead cr-r2pa.3.3, accepting the report's reject recommendation. Ours sends a convention needed for par…
- `2026-11-20` **reject** (2026-11-20-deferred-improvement:029): Owner ruling 2026-11-20 (conversation), deferred review, bead cr-r2pa.3.3, accepting the report's reject recommendation. Ours imposes no universal positive-fir…
- `2026-11-20` **reject** (2026-11-20-deferred-improvement:028): Owner ruling 2026-11-20 (conversation), deferred review, bead cr-r2pa.3.3, accepting the report's reject recommendation. Ours keeps the compression point (fami…
- `2026-11-20` **adopt** (2026-11-20-deferred-improvement:027): Owner ruling 2026-11-20 (conversation), deferred review, bead cr-r2pa.3.3. Adopted as the narrower variant observed-rushing-context-isolation: later steps are …
- `2026-11-20` **update** (2026-11-20-deferred-improvement:005): Owner ruling 2026-11-20 (conversation), deferred review, bead cr-r2pa.3.3. The writing principles gain one conditional remedy: if an agent ends a step early be…
- `2026-11-12` **adopt** (2026-11-12-batch-p1-existing:062): Completes pending 2026-11-06-batch-p1:160: check-proved-on-real-mistake is written at .claude/skills/authoring-for-agents/SKILL.md:29-30, in its ruled words (p…
- `2026-11-12` **adopt** (2026-11-12-batch-p1-existing:061): Completes pending 2026-11-06-batch-p1:154: ratchet-on-common-patterns is written at .claude/skills/authoring-for-agents/SKILL.md:28-29, in its ruled words (pla…
- `2026-11-12` **adopt** (2026-11-12-batch-p1-existing:060): Completes pending 2026-11-06-batch-p1:153: check-error-names-replacement is written at .claude/skills/authoring-for-agents/SKILL.md:27-28, in its ruled words (…
- `2026-11-12` **adopt** (2026-11-12-batch-p1-existing:059): Completes pending 2026-11-06-batch-p1:146: fix-at-highest-level is written at .claude/skills/authoring-for-agents/SKILL.md:25-27, in its ruled words (plan 59).
- `2026-11-12` **update** (2026-11-12-batch-p1-existing:058): Bead cr-r2pa.2.18, plan 59 slice 1: delivers 4 pending adopts of round 2026-11-06-batch-p1 (:146, :153, :154, :160) into authoring-for-agents, in their ruled w…
- `2026-11-06` **adopt-merged** (2026-11-06-batch-p1:170): Checkpoint at 4dd1d05 for the owner's trait rulings: 8 adopt, 8 defer, 12 reject.
- `2026-11-06` **adopt** (2026-11-06-batch-p1:168): Owner ruling 2026-11-06: Ours replaces the restating instruction with a pointer, so a reader learns the check exists (`2026-11-01-cursor_plugins-pstack-princip…
- `2026-11-06` **adopt** (2026-11-06-batch-p1:160) *(superseded)*: Owner ruling 2026-11-06: Prevents: A new check that passes because it could never fail, and so catches nothing. Lands in authoring-for-agents, SKILL.md, Choose…
- `2026-11-06` **adopt** (2026-11-06-batch-p1:157): Owner ruling 2026-11-06: The surface table proposes a hook, check or script before a prose rule.
- `2026-11-06` **adopt** (2026-11-06-batch-p1:154) *(superseded)*: Owner ruling 2026-11-06: Prevents: A useful check that never lands because the code already breaks it in many places. Lands in authoring-for-agents, SKILL.md, …
- `2026-11-06` **adopt** (2026-11-06-batch-p1:153) *(superseded)*: Owner ruling 2026-11-06: Prevents: A check an agent silences or works around because its error does not say what to do. Lands in authoring-for-agents, SKILL.md…
- `2026-11-06` **adopt** (2026-11-06-batch-p1:146) *(superseded)*: Owner ruling 2026-11-06: Prevents: A lint or a note added for a mistake that a type or a structural change would have made impossible. Lands in authoring-for-a…
- `2026-11-04` **defer** (2026-11-04-pocock-pass:040) *(superseded)*: Owner ruling 2026-11-04: cancels the pending adoption and defers it to the end-of-project revision pass (cr-r2pa.3.4), which owns description wording. The trai…
- `2026-11-04` **adopt** (2026-11-04-pocock-pass:008): Completes pending 2026-10-30-mattpocock_skills-5beb35b:539: split-by-invocation is written at .claude/skills/authoring-for-agents/SKILL.md:25-27, in the sealed…
- `2026-11-04` **adopt** (2026-11-04-pocock-pass:007): Completes pending 2026-10-30-mattpocock_skills-5beb35b:550: sharpen-before-inline is written at .claude/skills/authoring-for-agents/SKILL.md:56-58, in the seal…
- `2026-11-04` **adopt** (2026-11-04-pocock-pass:006): Completes pending 2026-10-30-mattpocock_skills-5beb35b:545: relevance-check is written at .claude/skills/authoring-for-agents/references/writing-principles.md:…
- `2026-11-04` **adopt** (2026-11-04-pocock-pass:005): Completes pending 2026-10-30-mattpocock_skills-5beb35b:552: pointer-identity-trim is written at .claude/skills/authoring-for-agents/SKILL.md:34-35, in the seal…
- `2026-11-04` **adopt** (2026-11-04-pocock-pass:004): Completes pending 2026-10-30-mattpocock_skills-5beb35b:551: one-trigger-per-branch is written at .claude/skills/authoring-for-agents/references/skill-anatomy.m…
- `2026-11-04` **adopt** (2026-11-04-pocock-pass:003): Completes pending 2026-10-30-mattpocock_skills-5beb35b:538: completion-criteria-demand is written at .claude/skills/authoring-for-agents/references/writing-pri…
- `2026-11-04` **adopt** (2026-11-04-pocock-pass:002): Completes pending 2026-10-30-mattpocock_skills-5beb35b:536: co-location is written at .claude/skills/authoring-for-agents/references/writing-principles.md:12-1…
- `2026-11-04` **adopt** (2026-11-04-pocock-pass:001): Completes pending 2026-10-30-mattpocock_skills-5beb35b:463: build-check-over-rule is written at .claude/skills/authoring-for-agents/SKILL.md:20, in the sealed …
- `2026-11-01` **adopt** (2026-11-01-cursor_plugins-pstack-principles:220): Completes pending 2026-11-01-cursor_plugins-pstack-principles:021: the principles build (cr-r2pa.1.2) delivered check-pointer-not-restatement in authoring-for-…
- `2026-11-01` **adopt** (2026-11-01-cursor_plugins-pstack-principles:219): Completes pending 2026-11-01-cursor_plugins-pstack-principles:020: the principles build (cr-r2pa.1.2) delivered judgement-lesson-failure-example in authoring-f…
- `2026-11-01` **adopt** (2026-11-01-cursor_plugins-pstack-principles:022): Checkpoint at 4dd1d05 for the owner's trait rulings: 3 adopt.
- `2026-11-01` **adopt** (2026-11-01-cursor_plugins-pstack-principles:021) *(superseded)*: Lands as a skill or playbook trait, into `check-pointer-not-restatement`. unit-kinds rule 2 already says prose only points to a check that decides the rule, bu…
- `2026-11-01` **adopt** (2026-11-01-cursor_plugins-pstack-principles:020) *(superseded)*: Lands as a skill or playbook trait, into `judgement-lesson-failure-example`. Ours prefers one effective instruction and revises the smallest instruction implic…
- `2026-10-30` **adopt** (2026-10-30-mattpocock_skills-5beb35b:588): Owner 2026-10-30 approved the list fix: ours:authoring-for-agents now lists the trait.
- `2026-10-30` **adopt** (2026-10-30-mattpocock_skills-5beb35b:587): Owner 2026-10-30 approved the list fix: ours:authoring-for-agents now lists the trait.
- `2026-10-30` **adopt-merged** (2026-10-30-mattpocock_skills-5beb35b:586): Checkpoint at 5beb35b for the owner's trait rulings: 19 adopt, 8 defer.
- `2026-10-30` **adopt-merged** (2026-10-30-mattpocock_skills-5beb35b:583): Checkpoint at 5beb35b for the owner's trait rulings: 3 adopt, 10 defer.
- `2026-10-30` **adopt** (2026-10-30-mattpocock_skills-5beb35b:559): Deliberate: ours already says a prose review cannot prove obedience (.claude/skills/authoring-for-agents/references/testing-docs.md:3-4) and sizes trials to ri…
- `2026-10-30` **adopt** (2026-10-30-mattpocock_skills-5beb35b:557): Deliberate: one surface rule covers every reader, the user-invoked case included.
- `2026-10-30` **adopt** (2026-10-30-mattpocock_skills-5beb35b:556) *(superseded)*: Ours writes every description as an activation boundary (.claude/skills/authoring-for-agents/references/skill-anatomy.md:9-12), though a manual skill's descrip…
- `2026-10-30` **adopt** (2026-10-30-mattpocock_skills-5beb35b:555): Deliberate: naming the nearest competing case keeps descriptions from competing (S-01).
- `2026-10-30` **defer** (2026-10-30-mattpocock_skills-5beb35b:554) *(superseded)*: Owner deferred the report's reject recommendation, to review the set later: Ours lets familiar terms compress (.claude/skills/authoring-for-agents/references/w…
- `2026-10-30` **adopt** (2026-10-30-mattpocock_skills-5beb35b:552) *(superseded)*: Ours stops a description duplicating the workflow but not restating the skill's identity; extending the same line closes it.
- `2026-10-30` **adopt** (2026-10-30-mattpocock_skills-5beb35b:551) *(superseded)*: Ours requires a concise description naming the activation boundary (.claude/skills/authoring-for-agents/references/skill-anatomy.md:9-12) but does not collapse…
- `2026-10-30` **adopt** (2026-10-30-mattpocock_skills-5beb35b:550) *(superseded)*: Ours revises the smallest implicated instruction (.claude/skills/authoring-for-agents/SKILL.md:49-50) but gives no order between rewording a pointer and inlini…
- `2026-10-30` **defer** (2026-10-30-mattpocock_skills-5beb35b:549) *(superseded)*: Owner deferred the report's reject recommendation, to review the set later: Ours's skill-router already lists every slash-only workflow from the generated cata…
- `2026-10-30` **defer** (2026-10-30-mattpocock_skills-5beb35b:548) *(superseded)*: Owner deferred the report's reject recommendation, to review the set later: Ours deliberately sends a convention needed for particular work to a project docume…
- `2026-10-30` **adopt** (2026-10-30-mattpocock_skills-5beb35b:547): Ours sets disable-model-invocation for manual workflows and aliases.
- `2026-10-30` **adopt** (2026-10-30-mattpocock_skills-5beb35b:546): Ours removes generic advice that adds no behaviour.
- `2026-10-30` **adopt** (2026-10-30-mattpocock_skills-5beb35b:545) *(superseded)*: Ours keeps decision-changing content but has no staleness pass; U-08 asks to remove instructions whose benefit no longer holds.
- `2026-10-30` **adopt** (2026-10-30-mattpocock_skills-5beb35b:544): Ours links authoritative commands and configuration instead of copying volatile facts.
- `2026-10-30` **adopt** (2026-10-30-mattpocock_skills-5beb35b:543): Ours avoids duplicate policy owners and searches for an existing owner before adding another.
- `2026-10-30` **defer** (2026-10-30-mattpocock_skills-5beb35b:542) *(superseded)*: Owner deferred the report's reject recommendation, to review the set later: Opposite stance: ours imposes no universal positive-first, prohibition-last-resort …
- `2026-10-30` **defer** (2026-10-30-mattpocock_skills-5beb35b:541) *(superseded)*: Owner deferred the report's reject recommendation, to review the set later: Ours keeps the compression point (familiar terms compress; coined labels need defin…
- `2026-10-30` **adopt** (2026-10-30-mattpocock_skills-5beb35b:539) *(superseded)*: Ours chooses the surface (.claude/skills/authoring-for-agents/SKILL.md:17-18) and the invocation mode (.claude/skills/authoring-for-agents/references/skill-ana…
- `2026-10-30` **adopt** (2026-10-30-mattpocock_skills-5beb35b:538) *(superseded)*: Ours makes criteria checkable (.claude/skills/authoring-for-agents/references/writing-principles.md:17) but not exhaustive; stating the coverage bar is what S-…
- `2026-10-30` **adopt** (2026-10-30-mattpocock_skills-5beb35b:537): Ours asks for observable conditions and checkable completion criteria.
- `2026-10-30` **adopt** (2026-10-30-mattpocock_skills-5beb35b:536) *(superseded)*: Ours avoids duplicate owners (.claude/skills/authoring-for-agents/references/writing-principles.md:11) but says nothing about one meaning scattered across a fi…
- `2026-10-30` **adopt** (2026-10-30-mattpocock_skills-5beb35b:535): Ours inlines the common contract and links branch-specific material at the branch.
- `2026-10-30` **adopt** (2026-10-30-mattpocock_skills-5beb35b:534): Ours weighs discovery context against the name a user must remember, judged by the full read path.
- `2026-10-30` **adopt** (2026-10-30-mattpocock_skills-5beb35b:533): Ours's pointer names the material and the condition for reading it, trigger first.
- `2026-10-30` **adopt** (2026-10-30-mattpocock_skills-5beb35b:472) *(superseded)*: Ours already says to search for an existing owner before adding another (.claude/skills/authoring-for-agents/SKILL.md:22); the adopt is pending only because au…
- `2026-10-30` **adopt** (2026-10-30-mattpocock_skills-5beb35b:463) *(superseded)*: Ours routes deterministic enforcement only to an existing hook or check (.claude/skills/authoring-for-agents/SKILL.md:20); proposing a new check before a prose…
- `2026-10-30` **adopt** (2026-10-30-mattpocock_skills-5beb35b:462) *(superseded)*: Ours's surface table already sends deterministic enforcement to a hook or check and conventions to a project document (.claude/skills/authoring-for-agents/SKIL…
- `2026-08-12` **adopt-merged** (2026-10-14-migration:114): Adopted as one third of authoring-for-agents: Match-the-Form-to-the-Failure table, description-never-summarizes-workflow rule, rationalization tables/red flags…
- `2026-08-12` **adopt** (2026-10-14-migration:108): Adopted as the writing-theory core of authoring-for-agents (references/writing-principles.md): context pointers, the two loads, information hierarchy/progressi…
- `2026-08-12` **adopt** (2026-10-14-migration:091): Adopted as the structural contract in authoring-for-agents references/skill-anatomy.md: layout, frontmatter rules, recommended body pattern, supporting-file th…
- `2026-08-11` **adopt-merged** (2026-10-14-migration:077) *(superseded)*: The only empirical method for proving a document actually changes behaviour. Chosen as base for that testing loop.
<!-- /registry:generated history -->

<!-- registry:generated reviews -->
- [2026-11-04-upstream-cursor_plugins-4dd1d05-batch-p1.md](../../reviews/2026-11-04-upstream-cursor_plugins-4dd1d05-batch-p1.md)
<!-- /registry:generated reviews -->

<!-- registry:generated sources -->
- `activation-boundary`:
  - `mattpocock_skills:skill:skills/productivity/writing-for-agents#model-facing-description` (adopted at 5beb35b040e3de97e54fa9e386d7e42d15c295c2)
- `build-check-over-rule`:
  - `cursor_plugins:skill:pstack/skills/correct#build-check-over-rule` (adopted at 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe)
  - `mattpocock_skills:skill:skills/engineering/retro#build-check-over-rule` (adopted at 5beb35b040e3de97e54fa9e386d7e42d15c295c2)
- `check-error-names-replacement`:
  - `cursor_plugins:skill:pstack/skills/correct#check-error-names-replacement` (adopted at 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe)
- `check-pointer-not-restatement`:
  - `cursor_plugins:skill:pstack/skills/correct#structural-fix-only` (adopted at 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe)
  - `cursor_plugins:skill:pstack/skills/principle-encode-lessons-in-structure#structural-fix-only` (adopted at 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe)
- `check-proved-on-real-mistake`:
  - `cursor_plugins:skill:pstack/skills/correct#check-proved-on-real-mistake` (adopted at 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe)
- `co-location`:
  - `mattpocock_skills:skill:skills/productivity/writing-for-agents#co-location` (adopted at 5beb35b040e3de97e54fa9e386d7e42d15c295c2)
- `completion-criteria-clarity`:
  - `mattpocock_skills:skill:skills/productivity/writing-for-agents#completion-criteria-clarity` (adopted at 5beb35b040e3de97e54fa9e386d7e42d15c295c2)
- `completion-criteria-demand`:
  - `mattpocock_skills:skill:skills/productivity/writing-for-agents#completion-criteria-demand` (adopted at 5beb35b040e3de97e54fa9e386d7e42d15c295c2)
- `context-pointers`:
  - `mattpocock_skills:skill:skills/productivity/writing-for-agents#context-pointers` (adopted at 5beb35b040e3de97e54fa9e386d7e42d15c295c2)
- `criterion-before-isolation`:
  - `mattpocock_skills:skill:skills/productivity/writing-for-agents#criterion-before-isolation` (adopted at 5beb35b040e3de97e54fa9e386d7e42d15c295c2)
- `environment-as-cache`:
  - `mattpocock_skills:skill:skills/productivity/writing-for-agents#environment-as-cache` (adopted at 5beb35b040e3de97e54fa9e386d7e42d15c295c2)
- `extend-existing-docs-first`:
  - `mattpocock_skills:skill:skills/engineering/retro#extend-existing-docs-first` (adopted at 5beb35b040e3de97e54fa9e386d7e42d15c295c2)
- `fix-at-highest-level`:
  - `cursor_plugins:skill:pstack/skills/correct#fix-at-highest-level` (adopted at 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe)
- `inline-vs-disclose`:
  - `mattpocock_skills:skill:skills/productivity/writing-for-agents#inline-vs-disclose` (adopted at 5beb35b040e3de97e54fa9e386d7e42d15c295c2)
- `invocation-mode`:
  - `mattpocock_skills:skill:skills/productivity/writing-for-agents#invocation-mode` (adopted at 5beb35b040e3de97e54fa9e386d7e42d15c295c2)
- `judgement-lesson-failure-example`:
  - `cursor_plugins:skill:pstack/skills/principle-encode-lessons-in-structure#judgement-lesson-example` (adopted at 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe)
- `mechanical-vs-judgement`:
  - `mattpocock_skills:skill:skills/engineering/retro#mechanical-vs-judgement` (adopted at 5beb35b040e3de97e54fa9e386d7e42d15c295c2)
- `no-op-deletion`:
  - `mattpocock_skills:skill:skills/productivity/writing-for-agents#no-op-deletion` (adopted at 5beb35b040e3de97e54fa9e386d7e42d15c295c2)
- `observed-rushing-context-isolation`:
  - `mattpocock_skills:skill:skills/productivity/writing-for-agents#observed-rushing-context-isolation` (adopted at 5beb35b040e3de97e54fa9e386d7e42d15c295c2)
  - `mattpocock_skills:skill:skills/productivity/writing-for-agents#sequence-isolation` (adopted at 5beb35b040e3de97e54fa9e386d7e42d15c295c2)
- `one-trigger-per-branch`:
  - `mattpocock_skills:skill:skills/productivity/writing-for-agents#one-trigger-per-branch` (adopted at 5beb35b040e3de97e54fa9e386d7e42d15c295c2)
- `pointer-identity-trim`:
  - `mattpocock_skills:skill:skills/productivity/writing-for-agents#pointer-identity-trim` (adopted at 5beb35b040e3de97e54fa9e386d7e42d15c295c2)
- `ratchet-on-common-patterns`:
  - `cursor_plugins:skill:pstack/skills/correct#ratchet-on-common-patterns` (adopted at 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe)
- `relevance-check`:
  - `mattpocock_skills:skill:skills/productivity/writing-for-agents#relevance-check` (adopted at 5beb35b040e3de97e54fa9e386d7e42d15c295c2)
- `sharpen-before-inline`:
  - `mattpocock_skills:skill:skills/productivity/writing-for-agents#sharpen-before-inline` (adopted at 5beb35b040e3de97e54fa9e386d7e42d15c295c2)
- `single-source-of-truth`:
  - `mattpocock_skills:skill:skills/productivity/writing-for-agents#single-source-of-truth` (adopted at 5beb35b040e3de97e54fa9e386d7e42d15c295c2)
- `split-by-invocation`:
  - `mattpocock_skills:skill:skills/productivity/writing-for-agents#split-by-invocation` (adopted at 5beb35b040e3de97e54fa9e386d7e42d15c295c2)
- `surface-choice`:
  - `mattpocock_skills:skill:skills/productivity/writing-for-agents#external-shared-reference` (adopted at 5beb35b040e3de97e54fa9e386d7e42d15c295c2)
- `two-loads`:
  - `mattpocock_skills:skill:skills/productivity/writing-for-agents#two-loads` (adopted at 5beb35b040e3de97e54fa9e386d7e42d15c295c2)
- `verification`:
  - `mattpocock_skills:skill:skills/productivity/writing-for-agents#empirical-instruction-default-check` (adopted at 5beb35b040e3de97e54fa9e386d7e42d15c295c2)
<!-- /registry:generated sources -->

<!-- registry:generated declined -->
- `mattpocock_skills:skill:skills/productivity/writing-for-agents#human-facing-description` (reject): Owner ruling B5 (b) 2026-11-27 (revision pass, bead cr-r2pa.3.4): no S5 carve-out for manual skills, which settles the deferral's revisit condition. The model …
- `mattpocock_skills:skill:skills/productivity/writing-for-agents#leading-words` (reject): Owner ruling 2026-11-20 (conversation), deferred review, bead cr-r2pa.3.3, accepting the report's reject recommendation. Ours keeps the compression point (fami…
- `mattpocock_skills:skill:skills/productivity/writing-for-agents#negation-avoidance` (reject): Owner ruling 2026-11-20 (conversation), deferred review, bead cr-r2pa.3.3, accepting the report's reject recommendation. Ours imposes no universal positive-fir…
- `mattpocock_skills:skill:skills/productivity/writing-for-agents#router-skills` (reject): Owner ruling 2026-11-20 (conversation), deferred review, bead cr-r2pa.3.3, accepting the report's reject recommendation. Discovery is already covered here: mvp…
- `mattpocock_skills:skill:skills/productivity/writing-for-agents#shared-reference-home` (reject): Owner ruling 2026-11-20 (conversation), deferred review, bead cr-r2pa.3.3, accepting the report's reject recommendation. Ours sends a convention needed for par…
- `mattpocock_skills:skill:skills/productivity/writing-for-agents#triad-collapse` (reject): Owner ruling 2026-11-20 (conversation), deferred review, bead cr-r2pa.3.3, accepting the report's reject recommendation. Ours lets familiar terms compress; hun…
<!-- /registry:generated declined -->
