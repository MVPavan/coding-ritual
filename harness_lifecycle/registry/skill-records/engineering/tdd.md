---
skill: tdd
domain: engineering
stage: Building
substage: Implementation
secondary: [Specification]
family: tdd
aliases: []
status: active
---
# tdd

Use to prove a fix with a test that fails first, to pin existing behaviour before changing it, or to design substantive tests; a playbook step that calls it names the mode, and that call stands. A rename or a typo needs only a focused check.

**Boundary:** Runs the test-first cycle for risky behaviour changes, regression proof and characterization; ordering multi-step work and commits into checked units is principle-sequence-verifiable-units.

<!-- registry:generated traits -->
- `mode-selection`: Choose test-first, characterization, or test-quality-only by the task rather than defaulting to one workflow.
- `seam-selection`: Choose the test boundary that exercises the real contract without reaching inside. (The smallest such boundary.)
- `plan-seams-no-approval`: Take test seams from the plan without separate approval, surfacing a missing seam only when it materially changes scope or the obtainable evidence.
- `red-green`: Make one test fail before implementing the change that makes it pass. (Confirms the intended failure, not a setup error, then implements the owning fix and reruns the proving check.)
- `refactor-after-green`: Refactor after each passing test, preserving behaviour and rerunning the affected checks.
- `mock-boundaries`: Use test doubles only at boundaries, never in place of the behaviour under test. (Fakes and partial mocks are valid at any boundary that preserves the contract.)
- `proof-discipline`: Keep enough before-and-after evidence to distinguish a demonstrated fix from an inference and never destroy edits to recreate RED.
- `meaningful-behaviour-assertion`: Assert meaningful results, state or boundary interactions at a stable boundary rather than internal call choreography.
- `independent-expectation`: Derive expected values from an independent source such as a spec, worked example or trusted fixture, never computing both sides with the implementation under test.
- `no-implementation-coupling`: Avoid tests coupled to the implementation's internal structure, so they survive behaviour-preserving refactors. (Asserts exact source text only when that text is the contract.)
- `deterministic-state`: Prefer deterministic inputs and isolated state, controlling time, randomness and shared state that cause nondeterminism.
- `break-naming-validation`: Before accepting substantive tests, name the specific wrong branch, missing validation or side effect they catch, confirming by a safe mutation trial rather than mental inspection when worth its cost.
- `per-seam-note`: Give each proposed seam a one-line note on what it catches and what it misses.
- `one-test-per-cycle`: Alternate one test and its implementation at a time instead of writing all tests before any implementation.
- `behaviour-test-names`: Name each test for the behaviour that exists, not how it is achieved.
- `prove-the-red`: When forcing the red by mutating code or a fixture, diff against a pristine copy to prove the mutation landed before trusting it.
- `covered-test-removal`: Remove an old test only when its behaviour is covered elsewhere or deliberately retired, inspecting a changed test rather than deleting it automatically.
- `optional-regression-test-skip`: Skip only an optional regression test whose cost outweighs its risk, keeping required proof and project gates and reporting any proof that could not be obtained.
- `closest-existing-test-kind`: Prefer the kind of test already used for that codepath.
- `failure-for-the-right-reason`: Run a new test before fixing and, if it passes or fails for another reason, correct the test or reproduction first.
- `closest-executable-fallback`: When a failing test is impractical, substitute a targeted script, reproduction command, browser automation, snapshot diff, log assertion or narrow integration check.
- `no-test-over-bad-test`: Prefer adding nothing to a test that mostly exercises mocks, encodes internals, depends on timing or global state, needs costly infrastructure for a minor fix, or would be discarded right after.
- `no-tests-bent-or-weakened`: Do not change tests to agree with wrong behaviour, and keep existing assertions as strong unless expected behaviour truly changed for a clear reason.
- `focused-regression-test`: Write the smallest test focused on this bug, without broad fixture changes or added unrelated coverage.
- `flaky-test-names-its-signal`: For a flaky bug, remove nondeterminism from the test as far as possible and document which signal it pins.
- `focused-first-then-siblings`: When a bug reveals a wider failure class, land the focused regression first and only then consider related coverage.
- `before-after-proof-report`: Name the check that failed before the fix with its failure, and the passing run after the fix with any nearby validation.
- `missing-red-explained`: If a failure before the fix could not be shown, say why and describe the substitute check.
<!-- /registry:generated traits -->

<!-- registry:generated lineage -->
- **superpowers:skill:skills/test-driven-development** `reference_harnesses/superpowers/skills/test-driven-development/SKILL.md` @ 44c9b2d
  - merged from: test-driven-development (agent-skills)
  - merged from: tdd (mattpocock)
  - modified: absorb agent-skills' test-stack discovery, Prove-It rule and test-size model
  - modified: absorb mattpocock's pre-agreed seams and mockability guidance
  - modified: add a characterization-test allowance for legacy code — this matches the repo's own testing rule
- **agent-skills:skill:skills/test-driven-development** `skills/test-driven-development/SKILL.md`
- **superpowers:skill:skills/test-driven-development** `skills/test-driven-development/SKILL.md`
  - merged from: test-driven-development (agent-skills)
  - merged from: tdd (mattpocock)
  - modified: absorb agent-skills' test-stack discovery, Prove-It rule and test-size model
  - modified: absorb mattpocock's pre-agreed seams and mockability guidance
  - modified: add a characterization-test allowance for legacy code — this matches the repo's own testing rule
- **mattpocock_skills:skill:skills/engineering/tdd#meaningful-behaviour-assertion** `skills/engineering/tdd/SKILL.md` @ 5beb35b040e3de97e54fa9e386d7e42d15c295c2
- **mattpocock_skills:skill:skills/engineering/tdd#no-implementation-coupling** `skills/engineering/tdd/SKILL.md` @ 5beb35b040e3de97e54fa9e386d7e42d15c295c2
- **mattpocock_skills:skill:skills/engineering/tdd#independent-expectation** `skills/engineering/tdd/SKILL.md` @ 5beb35b040e3de97e54fa9e386d7e42d15c295c2
- **mattpocock_skills:skill:skills/engineering/tdd#red-green** `skills/engineering/tdd/SKILL.md` @ 5beb35b040e3de97e54fa9e386d7e42d15c295c2
- **mattpocock_skills:skill:skills/engineering/tdd#system-boundary-mocks-only** `skills/engineering/tdd/SKILL.md` @ 5beb35b040e3de97e54fa9e386d7e42d15c295c2
- **mattpocock_skills:skill:skills/engineering/diagnosing-bugs#seam-selection** `skills/engineering/diagnosing-bugs/SKILL.md` @ 5beb35b040e3de97e54fa9e386d7e42d15c295c2
- **mattpocock_skills:skill:skills/engineering/implement-spec#red-green** `skills/engineering/implement-spec/SKILL.md` @ 5beb35b040e3de97e54fa9e386d7e42d15c295c2
- **cursor_plugins:skill:pstack/skills/principle-test-behavior-not-implementation#meaningful-behaviour-assertion** `pstack/skills/principle-test-behavior-not-implementation/SKILL.md` @ 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe
- **cursor_plugins:skill:pstack/skills/principle-test-behavior-not-implementation#independent-expectation** `pstack/skills/principle-test-behavior-not-implementation/SKILL.md` @ 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe
- **mattpocock_skills:skill:skills/engineering/tdd#per-seam-note** `skills/engineering/tdd/SKILL.md` @ 5beb35b040e3de97e54fa9e386d7e42d15c295c2
- **mattpocock_skills:skill:skills/engineering/tdd#one-test-per-cycle** `skills/engineering/tdd/SKILL.md` @ 5beb35b040e3de97e54fa9e386d7e42d15c295c2
- **mattpocock_skills:skill:skills/engineering/tdd#behaviour-test-names** `skills/engineering/tdd/SKILL.md` @ 5beb35b040e3de97e54fa9e386d7e42d15c295c2
- **mattpocock_skills:skill:skills/engineering/diagnosing-bugs#prove-the-red** `skills/engineering/diagnosing-bugs/SKILL.md` @ 5beb35b040e3de97e54fa9e386d7e42d15c295c2
- **cursor_plugins:skill:pstack/skills/tdd#red-green** `pstack/skills/tdd/SKILL.md` @ 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe
- **cursor_plugins:skill:pstack/skills/tdd#no-implementation-coupling** `pstack/skills/tdd/SKILL.md` @ 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe
- **cursor_plugins:skill:pstack/skills/tdd#test-skipped-when-impractical** `pstack/skills/tdd/SKILL.md` @ 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe
- **cursor_plugins:skill:pstack/skills/tdd#closest-existing-test-kind** `pstack/skills/tdd/SKILL.md` @ 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe
- **cursor_plugins:skill:pstack/skills/tdd#failure-for-the-right-reason** `pstack/skills/tdd/SKILL.md` @ 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe
- **cursor_plugins:skill:pstack/skills/tdd#closest-executable-fallback** `pstack/skills/tdd/SKILL.md` @ 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe
- **cursor_plugins:skill:pstack/skills/tdd#no-test-over-bad-test** `pstack/skills/tdd/SKILL.md` @ 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe
- **cursor_plugins:skill:pstack/skills/tdd#no-tests-bent-or-weakened** `pstack/skills/tdd/SKILL.md` @ 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe
- **cursor_plugins:skill:pstack/skills/tdd#focused-regression-test** `pstack/skills/tdd/SKILL.md` @ 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe
- **cursor_plugins:skill:pstack/skills/tdd#flaky-test-names-its-signal** `pstack/skills/tdd/SKILL.md` @ 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe
- **cursor_plugins:skill:pstack/skills/tdd#focused-first-then-siblings** `pstack/skills/tdd/SKILL.md` @ 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe
- **cursor_plugins:skill:pstack/skills/tdd#before-after-proof-report** `pstack/skills/tdd/SKILL.md` @ 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe
- **cursor_plugins:skill:pstack/skills/tdd#missing-red-explained** `pstack/skills/tdd/SKILL.md` @ 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe
<!-- /registry:generated lineage -->

<!-- registry:generated history -->
- `2026-11-27` **update** (2026-11-27-prose-pass:064): Prose revision pass (bead cr-r2pa.3.4; owner ruling 2026-11-27 approving the ruling sheet as recommended). Wording, exits, conditions and routing lines revised…
- `2026-11-18` **reject** (2026-11-18-deferred-design:029): Owner ruling 2026-11-18 (conversation), deferred review, bead cr-r2pa.3.3, accepting the report's reject recommendation. Ours already prefers real components w…
- `2026-11-18` **reject** (2026-11-18-deferred-design:028): Owner ruling 2026-11-18 (conversation), deferred review, bead cr-r2pa.3.3, accepting the report's reject recommendation. Ours asks each test to name a plausibl…
- `2026-11-18` **reject** (2026-11-18-deferred-design:027): Owner ruling 2026-11-18 (conversation), deferred review, bead cr-r2pa.3.3, accepting the report's reject recommendation. ROUTED: AGENTS.md routes domain termin…
- `2026-11-18` **reject** (2026-11-18-deferred-design:026): Owner ruling 2026-11-18 (conversation), deferred review, bead cr-r2pa.3.3, accepting the report's reject recommendation. ROUTED: AGENTS.md routes domain termin…
- `2026-11-18` **reject** (2026-11-18-deferred-design:025): Owner ruling 2026-11-18 (conversation), deferred review, bead cr-r2pa.3.3, accepting the report's reject recommendation. Ours reads its test reference when des…
- `2026-11-18` **reject** (2026-11-18-deferred-design:024): Owner ruling 2026-11-18 (conversation), deferred review, bead cr-r2pa.3.3, rejecting a trait the report had deferred. Ours shapes an interface by what its call…
- `2026-11-18` **reject** (2026-11-18-deferred-design:023): Owner ruling 2026-11-18 (conversation), deferred review, bead cr-r2pa.3.3, accepting the report's reject recommendation. Opposite stance: ours refactors inside…
- `2026-11-18` **reject** (2026-11-18-deferred-design:022): Owner ruling 2026-11-18 (conversation), deferred review, bead cr-r2pa.3.3, accepting the report's reject recommendation. Opposite stance: ours takes test seams…
- `2026-11-18` **reject** (2026-11-18-deferred-design:021): Owner ruling 2026-11-18 (conversation), deferred review, bead cr-r2pa.3.3, accepting the report's reject recommendation. Opposite stance: ours prefers a stable…
- `2026-11-12` **adopt** (2026-11-12-batch-p1-existing:057): Completes pending 2026-11-06-batch-p1:223: missing-red-explained is written at .claude/skills/tdd/SKILL.md:53-55, in its ruled words (plan 59).
- `2026-11-12` **adopt** (2026-11-12-batch-p1-existing:056): Completes pending 2026-11-06-batch-p1:222: before-after-proof-report is written at .claude/skills/tdd/SKILL.md:74-75, in its ruled words (plan 59).
- `2026-11-12` **adopt** (2026-11-12-batch-p1-existing:055): Completes pending 2026-11-06-batch-p1:221: focused-first-then-siblings is written at .claude/skills/tdd/SKILL.md:42-44, in its ruled words (plan 59).
- `2026-11-12` **adopt** (2026-11-12-batch-p1-existing:054): Completes pending 2026-11-06-batch-p1:220: flaky-test-names-its-signal is written at .claude/skills/tdd/SKILL.md:66-67, in its ruled words (plan 59).
- `2026-11-12` **adopt** (2026-11-12-batch-p1-existing:053): Completes pending 2026-11-06-batch-p1:219: focused-regression-test is written at .claude/skills/tdd/SKILL.md:41-42, in its ruled words (plan 59).
- `2026-11-12` **adopt** (2026-11-12-batch-p1-existing:052): Completes pending 2026-11-06-batch-p1:218: no-tests-bent-or-weakened was already written at .claude/skills/tdd/references/writing-good-tests.md:32-35, as the r…
- `2026-11-12` **adopt** (2026-11-12-batch-p1-existing:051): Completes pending 2026-11-06-batch-p1:217: no-test-over-bad-test is written at .claude/skills/tdd/references/writing-good-tests.md:14-16, in its ruled words (p…
- `2026-11-12` **adopt** (2026-11-12-batch-p1-existing:050): Completes pending 2026-11-06-batch-p1:216: closest-executable-fallback is written at .claude/skills/tdd/SKILL.md:46-48, in its ruled words (plan 59).
- `2026-11-12` **adopt** (2026-11-12-batch-p1-existing:049): Completes pending 2026-11-06-batch-p1:214: failure-for-the-right-reason was already written at .claude/skills/tdd/SKILL.md:33-34, as the ruling said; no words …
- `2026-11-12` **adopt** (2026-11-12-batch-p1-existing:048): Completes pending 2026-11-06-batch-p1:212: closest-existing-test-kind is written at .claude/skills/tdd/SKILL.md:20-21, in its ruled words (plan 59).
- `2026-11-12` **adopt** (2026-11-12-batch-p1-existing:047): Completes pending 2026-11-06-batch-p1:210: optional-regression-test-skip is written at .claude/skills/tdd/SKILL.md:48-53, in its ruled words (plan 59).
- `2026-11-12` **update** (2026-11-12-batch-p1-existing:046): Bead cr-r2pa.2.18, plan 59 slice 1: delivers 11 pending adopts of round 2026-11-06-batch-p1 (:210, :212, :214, :216, :217, :218, :219, :220, :221, :222, :223) …
- `2026-11-12` **update** (2026-11-12-overlap-owners:001): Overlap audit #1 (test retention): tdd's writing-good-tests.md now owns the rule, keep a test that catches a distinct failure and remove one only when its beha…
- `2026-11-06` **rename** (2026-11-06-renames:001): Owner ruling D of 2026-11-05 (scratchpad/mvp-stack/13/owner-rulings-2026-11-05.md), plan 14a U1. The skill test-driven-development is renamed tdd; its body is …
- `2026-11-06` **adopt-merged** (2026-11-06-batch-p1:224): Checkpoint at 4dd1d05 for the owner's trait rulings: 13 adopt, 2 reject.
- `2026-11-06` **adopt** (2026-11-06-batch-p1:223) *(superseded)*: Owner ruling 2026-11-06: Prevents: A demonstrated fix and an assumed one reported in the same words. Lands in test-driven-development, SKILL.md, Test-first. Up…
- `2026-11-06` **adopt** (2026-11-06-batch-p1:222) *(superseded)*: Owner ruling 2026-11-06: Prevents: A report saying only that the tests pass, with no sign the test ever failed. Lands in test-driven-development, SKILL.md, Tes…
- `2026-11-06` **adopt** (2026-11-06-batch-p1:221) *(superseded)*: Owner ruling 2026-11-06: Prevents: A regression fix held up while wider coverage gets written around it. Lands in test-driven-development, SKILL.md, Test-first…
- `2026-11-06` **adopt** (2026-11-06-batch-p1:220) *(superseded)*: Owner ruling 2026-11-06: Prevents: A flaky-bug test nobody can later tell is still checking the real signal. Lands in test-driven-development, SKILL.md, Test q…
- `2026-11-06` **adopt** (2026-11-06-batch-p1:219) *(superseded)*: Owner ruling 2026-11-06: Prevents: A bug fix whose diff is mostly fixture changes and unrelated coverage. Lands in test-driven-development, SKILL.md, Test-firs…
- `2026-11-06` **adopt** (2026-11-06-batch-p1:218) *(superseded)*: Owner ruling 2026-11-06: Prevents: A green run bought by loosening the test that caught the bug. Lands in test-driven-development, references/writing-good-test…
- `2026-11-06` **adopt** (2026-11-06-batch-p1:217) *(superseded)*: Owner ruling 2026-11-06: Prevents: A low-value test kept because some test felt better than none. Lands in test-driven-development, references/writing-good-tes…
- `2026-11-06` **adopt** (2026-11-06-batch-p1:216) *(superseded)*: Owner ruling 2026-11-06: Prevents: No executable check at all, because a proper test was not practical. Lands in test-driven-development, SKILL.md, Test-first.…
- `2026-11-06` **adopt** (2026-11-06-batch-p1:214) *(superseded)*: Owner ruling 2026-11-06: Prevents: A test accepted as red when it failed on an import or setup error. Lands in test-driven-development, SKILL.md, Test-first. T…
- `2026-11-06` **adopt** (2026-11-06-batch-p1:213): Owner ruling 2026-11-06: The skill warns against tests whose expectations repeat the implementation.
- `2026-11-06` **adopt** (2026-11-06-batch-p1:212) *(superseded)*: Owner ruling 2026-11-06: Prevents: A new style of test arriving in a codepath that already has a working one. Lands in test-driven-development, SKILL.md, the s…
- `2026-11-06` **adopt** (2026-11-06-batch-p1:210) *(superseded)*: Owner ruling 2026-11-06: Prevents: A brittle test built only to satisfy the workflow, which then blocks later changes. Lands in test-driven-development, SKILL.…
- `2026-11-06` **adopt** (2026-11-06-batch-p1:209): Owner ruling 2026-11-06: Test-first writes the test, runs it to see the intended failure, makes the fix and reruns the proving check.
- `2026-11-01` **adopt** (2026-11-01-batch-1:202): Completes pending 2026-11-01-pocock-retarget:006: prove-the-red is written at .claude/skills/test-driven-development/SKILL.md:34-35, read against its definitio…
- `2026-11-01` **adopt** (2026-11-01-batch-1:201): Completes pending 2026-10-30-mattpocock_skills-5beb35b:214: behaviour-test-names is written at .claude/skills/test-driven-development/references/writing-good-t…
- `2026-11-01` **adopt** (2026-11-01-batch-1:200): Completes pending 2026-10-30-mattpocock_skills-5beb35b:203: one-test-per-cycle is written at .claude/skills/test-driven-development/SKILL.md:29-31, read agains…
- `2026-11-01` **adopt** (2026-11-01-batch-1:199): Completes pending 2026-10-30-mattpocock_skills-5beb35b:201: per-seam-note is written at .claude/skills/test-driven-development/SKILL.md:25, read against its de…
- `2026-11-01` **update** (2026-11-01-batch-1:197): Delivers four ruled traits with their sealed rewordings: a per-seam note, one behaviour per cycle, the pristine-copy diff guard on a forced red, and test names…
- `2026-11-01` **adopt** (2026-11-01-pocock-retarget:006) *(superseded)*: Owner ruling 2026-11-01: the regression check left the diagnosis; confirming the red is test-driven-development's technique (S3, B3).
- `2026-11-01` **adopt** (2026-11-01-cursor_plugins-pstack-principles:128): Checkpoint at 4dd1d05 for the owner's trait rulings: 8 adopt.
- `2026-11-01` **adopt** (2026-11-01-cursor_plugins-pstack-principles:122): Lands as covered. Ours derives expected values from requirements, never from the code under test.
- `2026-11-01` **adopt** (2026-11-01-cursor_plugins-pstack-principles:120): Lands as covered. writing-good-tests asserts results, state or boundary interactions, not choreography.
- `2026-10-30` **adopt-merged** (2026-10-30-mattpocock_skills-5beb35b:569): Checkpoint at 5beb35b for the owner's trait rulings: 10 adopt, 9 defer.
- `2026-10-30` **adopt** (2026-10-30-mattpocock_skills-5beb35b:282): POINTER: execution SKILL.md:40-41 sends each task to test-first or characterization (test-driven-development's modes) when risk calls for it, rather than alway…
- `2026-10-30` **adopt** (2026-10-30-mattpocock_skills-5beb35b:239): HELD: test-driven-development (.claude/skills/test-driven-development/SKILL.md:20-24): Choosing the test boundary is test-driven-development's rule (SKILL.md:2…
- `2026-10-30` **defer** (2026-10-30-mattpocock_skills-5beb35b:215) *(superseded)*: Owner deferred the report's reject recommendation, to review the set later: Ours already decides real-versus-double by cost and contract for every boundary (wr…
- `2026-10-30` **adopt** (2026-10-30-mattpocock_skills-5beb35b:214) *(superseded)*: Ours says nothing about test names; behaviour names make a failure readable without the source, and one line in the test reference carries it.
- `2026-10-30` **defer** (2026-10-30-mattpocock_skills-5beb35b:213) *(superseded)*: Owner deferred the report's reject recommendation, to review the set later: A fixed one-assertion rule constrains a context-dependent choice (S-08) and conflic…
- `2026-10-30` **defer** (2026-10-30-mattpocock_skills-5beb35b:211) *(superseded)*: Owner deferred the report's reject recommendation, to review the set later: ROUTED: AGENTS.md:93-94 routes domain terminology and ADRs, and AGENTS.md:26 surfac…
- `2026-10-30` **defer** (2026-10-30-mattpocock_skills-5beb35b:210) *(superseded)*: Owner deferred the report's reject recommendation, to review the set later: ROUTED: AGENTS.md:93-94 routes domain terminology and ADRs, and AGENTS.md:26 surfac…
- `2026-10-30` **defer** (2026-10-30-mattpocock_skills-5beb35b:209) *(superseded)*: Owner deferred the report's reject recommendation, to review the set later: Ours reads its test reference only when designing or changing substantive tests (SK…
- `2026-10-30` **adopt** (2026-10-30-mattpocock_skills-5beb35b:206): Same mechanism, looser and deliberate: doubles stay at boundaries and never replace the behaviour under test (SKILL.md:48-50; writing-good-tests.md:10-12).
- `2026-10-30` **defer** (2026-10-30-mattpocock_skills-5beb35b:205) *(superseded)*: Owner deferred the report's reject recommendation, to review the set later: Opposite stance: ours refactors inside each cycle while preserving behaviour (SKILL…
- `2026-10-30` **adopt** (2026-10-30-mattpocock_skills-5beb35b:204): Ours confirms the intended failure before the fix, then implements the owning fix and reruns the check.
- `2026-10-30` **adopt** (2026-10-30-mattpocock_skills-5beb35b:203) *(superseded)*: Ours runs the loop per selected behaviour (SKILL.md:28) but never forbids writing tests in bulk first; the difference is not stated as deliberate, so one claus…
- `2026-10-30` **adopt** (2026-10-30-mattpocock_skills-5beb35b:202): Ours derives expected values from the spec, a worked example or a trusted fixture, never from the implementation.
- `2026-10-30` **adopt** (2026-10-30-mattpocock_skills-5beb35b:201) *(superseded)*: Ours picks seams (SKILL.md:20-24) but never records what each one catches and misses; one line per seam makes the coverage gap visible to a reviewer at little …
- `2026-10-30` **defer** (2026-10-30-mattpocock_skills-5beb35b:200) *(superseded)*: Owner deferred the report's reject recommendation, to review the set later: Opposite stance: ours deliberately takes seams from the plan without separate appro…
- `2026-10-30` **defer** (2026-10-30-mattpocock_skills-5beb35b:199) *(superseded)*: Owner deferred the report's reject recommendation, to review the set later: Opposite stance: ours lets internal algorithm tests earn their place, the same stan…
- `2026-10-30` **adopt** (2026-10-30-mattpocock_skills-5beb35b:198): Ours avoids tests that mirror implementation and keeps internal tests only where they prove behaviour.
- `2026-10-30` **adopt** (2026-10-30-mattpocock_skills-5beb35b:197): Ours asserts meaningful results, state or boundary interactions and treats internal call choreography as not the contract.
- `2026-08-12` **adopt-merged** (2026-10-14-migration:112): Adopted-merged into the rewritten TDD skill (comparison: execution-disciplines/): writing-good-tests content — name-the-break gate, mirror-assertion/change-det…
- `2026-08-12` **adopt** (2026-10-14-migration:102): Adopted-merged (comparison: execution-disciplines/): seams as pre-agreed public test boundaries — adapted from a live human gate to the plan's new 'Test seams:…
- `2026-08-12` **adopt** (2026-10-14-migration:100): Superseding correction of the 2026-07-15 entry, whose 'covered by the local loop' claim was wrong about everything except the loop (comparison: execution-disci…
- `2026-08-11` **adopt-merged** (2026-10-14-migration:050) *(superseded)*: The only discipline gate whose violation is recoverable only by deleting the code, with a mandatory watched-RED step. Chosen as merge base for enforcement stre…
<!-- /registry:generated history -->

<!-- registry:generated reviews -->
- [2026-11-04-upstream-cursor_plugins-4dd1d05-batch-p1.md](../../reviews/2026-11-04-upstream-cursor_plugins-4dd1d05-batch-p1.md)
<!-- /registry:generated reviews -->

<!-- registry:generated sources -->
- `before-after-proof-report`:
  - `cursor_plugins:skill:pstack/skills/tdd#before-after-proof-report` (adopted at 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe)
- `behaviour-test-names`:
  - `mattpocock_skills:skill:skills/engineering/tdd#behaviour-test-names` (adopted at 5beb35b040e3de97e54fa9e386d7e42d15c295c2)
- `closest-executable-fallback`:
  - `cursor_plugins:skill:pstack/skills/tdd#closest-executable-fallback` (adopted at 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe)
- `closest-existing-test-kind`:
  - `cursor_plugins:skill:pstack/skills/tdd#closest-existing-test-kind` (adopted at 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe)
- `failure-for-the-right-reason`:
  - `cursor_plugins:skill:pstack/skills/tdd#failure-for-the-right-reason` (adopted at 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe)
- `flaky-test-names-its-signal`:
  - `cursor_plugins:skill:pstack/skills/tdd#flaky-test-names-its-signal` (adopted at 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe)
- `focused-first-then-siblings`:
  - `cursor_plugins:skill:pstack/skills/tdd#focused-first-then-siblings` (adopted at 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe)
- `focused-regression-test`:
  - `cursor_plugins:skill:pstack/skills/tdd#focused-regression-test` (adopted at 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe)
- `independent-expectation`:
  - `cursor_plugins:skill:pstack/skills/principle-test-behavior-not-implementation#independent-expectation` (adopted at 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe)
  - `mattpocock_skills:skill:skills/engineering/tdd#independent-expectation` (adopted at 5beb35b040e3de97e54fa9e386d7e42d15c295c2)
- `meaningful-behaviour-assertion`:
  - `cursor_plugins:skill:pstack/skills/principle-test-behavior-not-implementation#meaningful-behaviour-assertion` (adopted at 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe)
  - `mattpocock_skills:skill:skills/engineering/tdd#meaningful-behaviour-assertion` (adopted at 5beb35b040e3de97e54fa9e386d7e42d15c295c2)
- `missing-red-explained`:
  - `cursor_plugins:skill:pstack/skills/tdd#missing-red-explained` (adopted at 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe)
- `mock-boundaries`:
  - `mattpocock_skills:skill:skills/engineering/tdd#system-boundary-mocks-only` (adopted at 5beb35b040e3de97e54fa9e386d7e42d15c295c2)
- `no-implementation-coupling`:
  - `cursor_plugins:skill:pstack/skills/tdd#no-implementation-coupling` (adopted at 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe)
  - `mattpocock_skills:skill:skills/engineering/tdd#no-implementation-coupling` (adopted at 5beb35b040e3de97e54fa9e386d7e42d15c295c2)
- `no-test-over-bad-test`:
  - `cursor_plugins:skill:pstack/skills/tdd#no-test-over-bad-test` (adopted at 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe)
- `no-tests-bent-or-weakened`:
  - `cursor_plugins:skill:pstack/skills/tdd#no-tests-bent-or-weakened` (adopted at 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe)
- `one-test-per-cycle`:
  - `mattpocock_skills:skill:skills/engineering/tdd#one-test-per-cycle` (adopted at 5beb35b040e3de97e54fa9e386d7e42d15c295c2)
- `optional-regression-test-skip`:
  - `cursor_plugins:skill:pstack/skills/tdd#test-skipped-when-impractical` (adopted at 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe)
- `per-seam-note`:
  - `mattpocock_skills:skill:skills/engineering/tdd#per-seam-note` (adopted at 5beb35b040e3de97e54fa9e386d7e42d15c295c2)
- `prove-the-red`:
  - `mattpocock_skills:skill:skills/engineering/diagnosing-bugs#prove-the-red` (adopted at 5beb35b040e3de97e54fa9e386d7e42d15c295c2)
- `red-green`:
  - `cursor_plugins:skill:pstack/skills/tdd#red-green` (adopted at 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe)
  - `mattpocock_skills:skill:skills/engineering/implement-spec#red-green` (adopted at 5beb35b040e3de97e54fa9e386d7e42d15c295c2)
  - `mattpocock_skills:skill:skills/engineering/tdd#red-green` (adopted at 5beb35b040e3de97e54fa9e386d7e42d15c295c2)
- `seam-selection`:
  - `mattpocock_skills:skill:skills/engineering/diagnosing-bugs#seam-selection` (adopted at 5beb35b040e3de97e54fa9e386d7e42d15c295c2)
<!-- /registry:generated sources -->

<!-- registry:generated declined -->
- `mattpocock_skills:skill:skills/engineering/tdd#domain-vocabulary` (reject): Owner ruling 2026-11-18 (conversation), deferred review, bead cr-r2pa.3.3, accepting the report's reject recommendation. ROUTED: AGENTS.md routes domain termin…
- `mattpocock_skills:skill:skills/engineering/tdd#one-assertion-per-test` (reject): Owner ruling 2026-11-18 (conversation), deferred review, bead cr-r2pa.3.3, accepting the report's reject recommendation. Ours asks each test to name a plausibl…
- `mattpocock_skills:skill:skills/engineering/tdd#public-only-seams` (reject): Owner ruling 2026-11-18 (conversation), deferred review, bead cr-r2pa.3.3, accepting the report's reject recommendation. Opposite stance: ours prefers a stable…
- `mattpocock_skills:skill:skills/engineering/tdd#refactor-outside-loop` (reject): Owner ruling 2026-11-18 (conversation), deferred review, bead cr-r2pa.3.3, accepting the report's reject recommendation. Opposite stance: ours refactors inside…
- `mattpocock_skills:skill:skills/engineering/tdd#respect-area-adrs` (reject): Owner ruling 2026-11-18 (conversation), deferred review, bead cr-r2pa.3.3, accepting the report's reject recommendation. ROUTED: AGENTS.md routes domain termin…
- `mattpocock_skills:skill:skills/engineering/tdd#rules-during-cycle` (reject): Owner ruling 2026-11-18 (conversation), deferred review, bead cr-r2pa.3.3, accepting the report's reject recommendation. Ours reads its test reference when des…
- `mattpocock_skills:skill:skills/engineering/tdd#sdk-interfaces` (reject): Owner ruling 2026-11-18 (conversation), deferred review, bead cr-r2pa.3.3, rejecting a trait the report had deferred. Ours shapes an interface by what its call…
- `mattpocock_skills:skill:skills/engineering/tdd#seam-preconfirmation` (reject): Owner ruling 2026-11-18 (conversation), deferred review, bead cr-r2pa.3.3, accepting the report's reject recommendation. Opposite stance: ours takes test seams…
- `mattpocock_skills:skill:skills/engineering/tdd#test-database-over-mock` (reject): Owner ruling 2026-11-18 (conversation), deferred review, bead cr-r2pa.3.3, accepting the report's reject recommendation. Ours already prefers real components w…
<!-- /registry:generated declined -->
