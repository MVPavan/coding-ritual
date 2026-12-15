---
skill: research
domain: core
stage: Discovery
substage: Research
secondary: []
family: source-research
aliases: []
status: active
---
# research

Use to answer a question from outside sources gathered, weighed and cited, reporting what the evidence favours without deciding. Skip a single factual lookup, which needs no run; a decision with open questions is settle-open-questions, which calls this; why this project chose something, from its own record, is why; a durable study of an external codebase is /codebase-research, which the person starts.

**Boundary:** Gathers, weighs and cites outside evidence and reports what it favours and how strongly, without deciding; a single factual lookup needs no run, a decision with open questions is settle-open-questions (which calls research), why this project chose something is why, and a durable report on an external codebase is codebase-research.

<!-- registry:generated traits -->
- `decision-framing`: State the decision, scope, constraints and material unknowns, and choose sources by what would change the answer.
- `primary-source-preference`: Prefer primary sources such as official docs, source code and specs over secondary write-ups. (Current primary sources for changing facts and technical behaviour.)
- `source-version-dating`: Record the versions and dates of the sources behind changing facts.
- `vendor-claim-testing`: Test vendor claims with independent observation, distinguishing reported experience from proof.
- `source-weighting`: Weight each source by how well its type supports the claim's domain, discounting weak-alone signals and documented red flags.
- `evidence-separation`: Compare alternatives and counterevidence while separating verified fact, inference, uncertainty and conflicts with recorded decisions.
- `disconfirming-red-team`: Surface the strongest case against the conclusion and name what would reverse the recommendation.
- `structured-synthesis`: For a complex question, organize evidence with a claim table and a pattern scan that turns facts into decision-relevant implications.
- `evidence-lenses`: Apply one to three evidence frameworks (maturity, failure modes, source confidence) to weigh what the sources show, not to pick an option.
- `evidence-without-verdict`: Say what the evidence favours and how strongly, and leave the decision to the caller.
- `cited-artifact`: Bind citations to the claims they support in the research output.
- `scaled-report`: Answer at the requested scale, saving a durable report only when requested or useful for an authorized handoff.
- `area-topic-filing`: Without a path from the caller, file the output under one root by the work's area and topic, reusing an existing folder before creating one, two levels at most, and never replacing an earlier run's file without authority to revise it.
- `decision-sufficient-stop`: Stop investigating when remaining uncertainty no longer changes the decision, or when a named access or budget limit is reached.
- `sizeable-delegation`: Delegate only a sizeable, independent part of the investigation.
<!-- /registry:generated traits -->

<!-- registry:generated lineage -->
- **agent-skills:skill:skills/source-driven-development** `skills/source-driven-development/SKILL.md` @ 7676817
- **mattpocock_skills:skill:skills/engineering/research#background-agent** `skills/engineering/research/SKILL.md` @ 5beb35b040e3de97e54fa9e386d7e42d15c295c2
- **mattpocock_skills:skill:skills/engineering/research#cited-artifact** `skills/engineering/research/SKILL.md` @ 5beb35b040e3de97e54fa9e386d7e42d15c295c2
- **mattpocock_skills:skill:skills/engineering/research#findings-file** `skills/engineering/research/SKILL.md` @ 5beb35b040e3de97e54fa9e386d7e42d15c295c2
- **mattpocock_skills:skill:skills/engineering/research#primary-source-only-research** `skills/engineering/research/SKILL.md` @ 5beb35b040e3de97e54fa9e386d7e42d15c295c2
<!-- /registry:generated lineage -->

<!-- registry:generated history -->
- `2026-12-07` **update** (2026-12-07-review-fixes:002): Defect fixes from an independent harness review (bead cr-r2pa.3.19; owner approval 2026-12-07, 'Go ahead'); coordinator-verified. Run-id line names both branch…
- `2026-11-27` **update** (2026-11-27-prose-pass:056): Prose revision pass (bead cr-r2pa.3.4; owner ruling 2026-11-27 approving the ruling sheet as recommended). Wording, exits, conditions and routing lines revised…
- `2026-11-17` **reject** (2026-11-17-deferred-discovery:035): Owner ruling 2026-11-17 (conversation), deferred review, bead cr-r2pa.3.3, accepting the report's reject recommendation. Ours scales effort to what the caller …
- `2026-11-17` **update** (2026-11-17-settle-open-questions:006): Owner ruling of 2026-11-17 (conversation), bead cr-r2pa.4. Its description names settle-open-questions as the caller for a decision with open questions.
- `2026-11-11` **update** (2026-11-11-discovery:017): Owner ruling L1 of 2026-11-10 (scratchpad/mvp-stack/13/owner-rulings-2026-11-05.md), plan 20 D4 (sections 4.4, 4.6, 5, 6): research becomes the evidence leaf. …
- `2026-11-11` **update** (2026-11-11-discovery:015): Owner ruling L1 of 2026-11-10 (scratchpad/mvp-stack/13/owner-rulings-2026-11-05.md), plan 20 D3 (section 4.6): the judgment frameworks (Decision Matrix, Build …
- `2026-11-10` **update** (2026-11-10-renames-splits:130): Owner rulings C of 2026-11-05, I1 and I4 of 2026-11-06 and K of 2026-11-10 (scratchpad/mvp-stack/13/owner-rulings-2026-11-05.md), plan 14a U6. Description boun…
- `2026-11-09` **adopt-merged** (2026-11-09-pocock-4ae2317:166): Checkpoint at 4ae2317 for the owner's trait rulings: 1 adopt.
- `2026-10-30` **adopt-merged** (2026-10-30-mattpocock_skills-5beb35b:575) *(superseded)*: Checkpoint at 5beb35b for the owner's trait rulings: 4 adopt, 1 defer.
- `2026-10-30` **defer** (2026-10-30-mattpocock_skills-5beb35b:332) *(superseded)*: Owner deferred the report's reject recommendation, to review the set later: Ours deliberately requires primary sources for high-stakes and changing claims only…
- `2026-10-30` **adopt** (2026-10-30-mattpocock_skills-5beb35b:331): Same mechanism, looser and deliberate: secondary evidence is weak alone but useful for practice (source-selection.md:19-20).
- `2026-10-30` **adopt** (2026-10-30-mattpocock_skills-5beb35b:330): Same mechanism, looser and deliberate (SKILL.md:21-23): a single fact needs no file (SKILL.md:9-10).
- `2026-10-30` **adopt** (2026-10-30-mattpocock_skills-5beb35b:329): Ours binds citations to the claims they support.
- `2026-10-30` **adopt** (2026-10-30-mattpocock_skills-5beb35b:328): Same mechanism, looser and deliberate (SKILL.md:27), following AGENTS.md:42-43 and C-14.
- `2026-08-14` **adopt** (2026-10-14-migration:137): Unified into skill:skills/research: deep-research's full protocol as the body with this skill's durable cited Markdown artifact contract (docs/research/), per-…
- `2026-08-14` **adopt** (2026-10-14-migration:131): Round 2 supersede: conflict A/B stop, rationalization rows, and claim-bound citation formatting absorbed into skill:skills/research. Upstream drift answered: t…
- `2026-08-11` **adopt** (2026-10-14-migration:080) *(superseded)*: The only background-delegated primary-source investigation producing a durable cited artifact. Distinct from source-driven-development, which grounds decisions…
<!-- /registry:generated history -->

<!-- registry:generated reviews -->
- [2026-11-06-upstream-mattpocock_skills-4ae2317.md](../../reviews/2026-11-06-upstream-mattpocock_skills-4ae2317.md)
- [skill-comparisons/research-workflow](../../../archive/skill-comparisons/research-workflow/)
<!-- /registry:generated reviews -->

<!-- registry:generated sources -->
- `cited-artifact`:
  - `mattpocock_skills:skill:skills/engineering/research#cited-artifact` (adopted at 5beb35b040e3de97e54fa9e386d7e42d15c295c2)
- `primary-source-preference`:
  - `mattpocock_skills:skill:skills/engineering/research#primary-source-only-research` (adopted at 5beb35b040e3de97e54fa9e386d7e42d15c295c2)
- `scaled-report`:
  - `mattpocock_skills:skill:skills/engineering/research#findings-file` (adopted at 5beb35b040e3de97e54fa9e386d7e42d15c295c2)
- `sizeable-delegation`:
  - `mattpocock_skills:skill:skills/engineering/research#background-agent` (adopted at 5beb35b040e3de97e54fa9e386d7e42d15c295c2)
<!-- /registry:generated sources -->

<!-- registry:generated declined -->
- `mattpocock_skills:skill:skills/engineering/research#claim-source-tracing` (reject): Owner ruling 2026-11-17 (conversation), deferred review, bead cr-r2pa.3.3, accepting the report's reject recommendation. Ours scales effort to what the caller …
<!-- /registry:generated declined -->
