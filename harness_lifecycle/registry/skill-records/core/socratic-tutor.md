---
skill: socratic-tutor
domain: core
stage: U
substage: Tutoring
secondary: []
family: learning-content
aliases: []
status: active
---
# socratic-tutor

Run a strict Socratic tutoring loop to mastery on a topic with diagnostic placement, a 0-5 subskill map, spaced review and a final mixed assessment. Use for /socratic-tutor; plain explanations, session walkthroughs or durable file-based courses are /teach.

**Boundary:** Strict question-led Socratic drill to mastery with diagnostic placement, a 0-5 subskill map, spaced-review downgrades and pasteable session state; plain explanations, session walkthroughs and file-based durable courses are teach.

<!-- registry:generated traits -->
- `retrieval-practice`: Have the learner retrieve answers from memory through exercises or questions.
- `socratic-intent-guard`: Confirm tutoring intent before starting when a request looks like a quick lookup, answering one-off questions directly without entering the tutoring loop.
- `subskill-decomposition`: Break a topic into 4-10 concrete subskills (fewer for a narrow topic, or a two-level tree picking the first branch for a broad topic) before starting instruction.
- `diagnostic-placement`: Run 3-5 probing questions spanning easy to hard before teaching anything to place the learner's starting level per subskill.
- `learner-focus-override`: Propose a starting subskill focus after placement and let the learner override where to begin.
- `five-level-mastery-scale`: Track each subskill on a 0-5 mastery scale from unaware to teachable edge-case mastery.
- `progress-map-rendering`: Render a text skill map with progress bars and computed overall percentage after every level change and whenever asked for progress.
- `one-question-and-stop`: Ask one question per turn and end the message immediately with no hints, example answers or lecture appended.
- `reasoning-question-selection`: Prefer questions requiring prediction, explanation, flaw spotting, new-case application or connecting ideas.
- `brief-non-derivable-explanations`: Give short explanations of a few sentences only to introduce genuinely new material the learner cannot derive, then return to questioning.
- `socratic-answer-holdback`: On a wrong answer, withhold the answer and ask a narrower question exposing the contradiction, explaining directly only after 2-3 genuine failed attempts.
- `immediate-angle-retest`: Immediately re-test an idea from a different angle after explaining it directly following failed attempts.
- `devils-advocate-probe`: Occasionally challenge a correct answer with one devil's advocate counter-question so the learner must defend sound reasoning under pressure.
- `practical-tool-exercises`: When workspace tools are available and relevant, set practical runnable exercises such as predicting code output or writing a small query.
- `verify-actual-exercise-output`: Check the learner's actual exercise output rather than relying on their description of it.
- `tutor-no-unasked-repo-edits`: Do not modify repository files during tutoring unless the learner explicitly asks.
- `multi-check-level-promotion`: Raise a subskill level only after demonstrated performance across two or more independent checks including at least one unprompted recall not immediately after being told.
- `probe-vague-answers`: Treat vague or partially correct answers as not yet right, probing until understanding is demonstrated without crediting unstated insight.
- `direct-non-flattering-feedback`: Give direct, specific corrective feedback without empty flattery.
- `level-five-edge-and-teachback`: Require both handling an edge case or adversarial question and explaining the concept clearly enough to teach it before awarding level 5.
- `unannounced-spaced-review`: Periodically interleave unannounced review questions on earlier subskills during a tutoring session.
- `failed-review-demotion`: Lower a subskill's level and revisit it whenever the learner fails a spaced review check.
- `target-level-completion-gate`: Keep tutoring open until every subskill reaches the requested target level (default 4/5, or 5/5 for full mastery).
- `final-mixed-assessment`: Run a gated final mixed assessment with at least one question per subskill and one integrative problem before completion, returning to the loop on a miss.
- `final-mastery-summary`: On passing the final assessment, present the final skill map and summarize the learner's weakest areas.
- `difficulty-steering-commands`: Support learner commands to adjust question difficulty up or down at any point in the session.
- `single-question-answer-escape`: Support a learner command that suspends Socratic holdback for the current question only.
- `pasteable-session-state`: Support save-state and resume commands that emit and restore a compact pasteable block holding topic, target level, focus, skill map, phase, outstanding promotion checks, misconceptions and ground covered without writing files.
<!-- /registry:generated traits -->

<!-- registry:generated lineage -->
No adopted lineage recorded.
<!-- /registry:generated lineage -->

<!-- registry:generated history -->
- `2026-12-13` **add** (2026-12-13-add-socratic-tutor:001): Owner ruling (2026-12-13): add separate slash-only (/socratic-tutor, disable-model-invocation: true) strict question-led Socratic tutoring skill adapted from j…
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
