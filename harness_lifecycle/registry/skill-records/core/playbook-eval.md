---
skill: playbook-eval
domain: core
stage: Improvement
substage: Evaluation
secondary: []
family:
aliases: []
status: active
---
# playbook-eval

an instruction or routing variant to try on fresh Claude Code sessions and judge from what they did, not a reference capability to weigh for adoption.

<!-- registry:generated traits -->
- `candidate-blinding`: Keep every name, path and prompt a candidate session can see free of any sign that it is being measured or that other candidates exist.
- `judge-blinding`: Show the judge outputs only under neutral labels, with no model name and no sign of which variant produced them.
- `judge-only-rubric`: Frame the variant and the behaviour that counts as success, and hold a rubric of three to six concrete criteria for the judge alone.
- `eval-spend-go-ahead`: State a trial's prompts, runs, model, turn limit and permission mode, and start paid runs only on the go-ahead for that spend, with bypassed permissions needing their own explicit approval.
- `sandbox-template-per-variant`: Build one secret-free repository template per variant with its baseline committed and the variant at its normal discovery location.
- `organic-prompt`: Give every candidate the same prompt, written as a user would type it, stating the goal and nothing of what is measured.
- `top-level-candidate-runs`: Run each candidate as a fresh top-level headless session in its own new copy of the template, never as a delegate, with one log per run ID.
- `candidate-run-boundary`: Run each candidate inside an enforced boundary that refuses to start without its tool: only its copy writable at one fixed path under an empty home, a chosen environment with authentication inherited rather than passed on a command line, no view of the host, other runs or the logs, a network of its own whose only way out is a host-side proxy that allows one API target and logs each decision, a syscall filter that refuses socket families the namespace does not isolate, and its diff taken over the files inside the same boundary, never through the copy's Git.
- `one-judge-one-scale`: Have one judge score every output, both sets of a comparison in one pass on one scale.
- `chain-from-tool-events`: Grade which units a candidate used from its own tool calls matched to their results, counting only successful skill invocations and reads tied to the exact file in the run's workspace, sending unprovable shell evidence to a person and reporting delegates' reads apart, never from its own claims.
- `read-every-output`: Read every candidate's output end to end and compare with the judge, reporting a disagreement as a biased judge or an ambiguous rubric.
- `eval-closeout`: On every exit of a trial, keep the logs, prompts, rubric and patterns, record the runs and their cost, and leave the variant's real home unchanged.
<!-- /registry:generated traits -->

<!-- registry:generated lineage -->
- **cursor_plugins:playbook:pstack/skills/poteto-mode/playbooks/eval** `pstack/skills/poteto-mode/playbooks/eval.md` @ 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe
  - merged from: reference_harnesses/cursor_plugins/pstack/skills/poteto-mode/playbooks/eval.md
  - merged from: scratchpad S8 runner and classifier (gitignored; promoted into eval/)
  - modified: Candidates are fresh top-level headless sessions in a copy of a template, not subagents (R8), so one model at a time rather than parallel models.
  - modified: Each candidate runs inside a required bwrap boundary, an enforced mechanism of our own: only its copy is writable at a fixed path under an empty home, the environment is an allow-list with authentication inherited, the host, other runs and the logs are out of reach, and the only network is a host-side proxy that allows the Anthropic API and logs each decision. Linux only until a candidate runs on another OS.
  - modified: The judge is one critic through delegation, from a different family by the roster.
  - modified: The chain check scores the candidate's own tool calls matched to their results from stream-JSON logs, with per-variant validated patterns, in place of workspace transcripts: a read must resolve to the exact file in the run's workspace, ambiguous shell evidence is unproven for a person to read, and delegates' reads are reported apart.
  - modified: A go-ahead for the spend, naming the permission mode, comes before any run; bypassPermissions needs its own explicit approval (AGENTS.md, Safety).
  - modified: The runner refuses a --path-prepend holding a revealing word; a prompt may name a test when the task is really about one.
  - dropped: Cross-family candidates and the arena skill's phases: they wait for a second vendor's runner and event stream (ruling 10).
  - dropped: Cursor agent-transcripts and per-family model lines.
<!-- /registry:generated lineage -->

<!-- registry:generated history -->
- `2026-12-11` **update** (2026-12-11-adlc-placement:008): Placed as playbook-eval at core · Improvement · Evaluation (ADLC change 1): its outcome is eval results on fresh sessions for an instruction or routing variant…
- `2026-12-08` **update** (2026-12-08-playbook-metadata:005): Owner ruling 2026-12-08 (bead cr-r2pa.3.25): the playbook's metadata (trigger, traits, steps, with its comments) moved unchanged from the file's leading block …
- `2026-11-27` **update** (2026-11-27-prose-pass:005): Prose revision pass (bead cr-r2pa.3.4; owner ruling 2026-11-27 approving the ruling sheet as recommended). Wording, exits, conditions and routing lines revised…
- `2026-11-20` **update** (2026-11-20-lifecycle-bug-fixes:004): Harness review defect in its reference script eval/classify.py: a matching shell write whose tool result was an error still counted as an edit. Edit credit now…
- `2026-11-02` **update** (2026-11-02-run-budget:002): A routing trial needs a dollar limit per session, which the runner could not set, so run.sh takes an optional --max-budget, passed to the session as --max-budg…
- `2026-11-02` **update** (2026-11-02-run-budget:001) *(superseded)*: A routing trial needs a dollar limit per session, which the runner could not set, so run.sh takes an optional --max-budget, passed to the session as --max-budg…
- `2026-11-02` **update** (2026-11-02-model-comparison:001): The owner asked for the same check at a named effort, which the runner could not set, so run.sh takes an optional --effort, passed to the session and proved by…
- `2026-11-02` **update** (2026-11-02-first-real-session:001): Three real sessions ran through the boundary on claude-haiku-5-5: sign-in, tools, the proxy and grading held, so the note that none had run goes. What they sho…
- `2026-11-01` **adopt-merged** (2026-11-01-batch-0:006): Map 2.12, rows 16 and 24, and ruling 10: live for Claude Code candidates only, promoting the S8 runner and a classifier that matches each tool call to its resu…
- `2026-11-01` **add** (2026-11-01-batch-0:005): New playbook, map 2.12, Claude Code candidates only (ruling 10). Steps: (1) frame, a judge-only rubric, and the go-ahead for the spend; (2) a sandbox template …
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
