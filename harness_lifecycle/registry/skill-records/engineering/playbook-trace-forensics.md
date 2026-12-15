---
skill: playbook-trace-forensics
domain: engineering
stage: Building
substage: Diagnosis
secondary: []
family:
aliases: []
status: active
---
# playbook-trace-forensics

an artifact captured earlier (trace, profile, heap dump, core) to explain, with no fix wanted and nothing new to measure.

**Boundary:** Explains an artifact captured earlier (trace, profile, heap dump, core) with nothing new to measure and no fix wanted; a process running now is runtime-forensics, and a fix is bug-fix or perf-issue.

<!-- registry:generated traits -->
- `fixed-artifact-gate`: Treat a captured artifact as a fixed dataset: query it, leave it unchanged, and never re-run the scenario to get a different one.
- `no-fix-handback`: Change no code and add no instrumentation while explaining a captured artifact, and hand back the diagnosis with any follow-up named as a new request.
- `artifact-format-load`: Identify a captured artifact's format and open it with a tool made for that format.
- `queryable-dump-first`: Before reading a captured artifact, dump it to a form that can be queried, one row per sample, frame or node, kept apart from the artifact.
- `narrow-by-artifact-shape`: Narrow a capture by the query its shape calls for: the hot path through the call tree, the retainer chain to a root, or the stuck thread and its wait.
- `source-attribution-or-gap`: Map a finding to a file, symbol and line through the artifact's own symbols, or state that the artifact does not carry them; an unmapped frame is not a diagnosis.
- `paired-capture-confirmation`: Confirm a finding by diffing a before and an after capture, and without a pair label it the strongest hypothesis the artifact supports.
- `forensics-closeout`: On every exit of an artifact reading, leave the artifact unchanged, name the derived files kept and delete the rest.
<!-- /registry:generated traits -->

<!-- registry:generated lineage -->
- **cursor_plugins:playbook:pstack/skills/poteto-mode/playbooks/trace-forensics** `pstack/skills/poteto-mode/playbooks/trace-forensics.md` @ 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe
  - merged from: reference_harnesses/cursor_plugins/pstack/skills/poteto-mode/playbooks/trace-forensics.md
  - modified: The queryable form is named as Python's standard sqlite3, so nothing new is installed.
  - modified: No instrumentation and no code change: an explicit gate, where the source leaves it implied.
  - modified: A hand-off is named as the next request and goes back through the router; the run never starts it (B11, map 3.1).
  - modified: A closeout runs on every exit, and the reply has a stopped form.
  - dropped: DevTools-specific parsers.
  - dropped: The per-role subagent model line; delegation follows the local rule.
  - dropped: The throughput checkpoint line.
  - dropped: A fix when asked: a request that wants one starts with the router.
<!-- /registry:generated lineage -->

<!-- registry:generated history -->
- `2026-12-11` **update** (2026-12-11-adlc-placement:022): Placed as playbook-trace-forensics at engineering · Building · Diagnosis (ADLC change 1): its outcome is the cause explained from an artifact captured earlier,…
- `2026-12-08` **update** (2026-12-08-playbook-metadata:019): Owner ruling 2026-12-08 (bead cr-r2pa.3.25): the playbook's metadata (trigger, traits, steps, with its comments) moved unchanged from the file's leading block …
- `2026-11-27` **update** (2026-11-27-prose-pass:018): Prose revision pass (bead cr-r2pa.3.4; owner ruling 2026-11-27 approving the ruling sheet as recommended). Wording, exits, conditions and routing lines revised…
- `2026-11-01` **adopt-merged** (2026-11-01-batch-0:002): Map 2.3 and owner ruling 2026-11-01: our order for an artifact captured earlier, with no skill work; batch 0 builds it.
- `2026-11-01` **add** (2026-11-01-batch-0:001): New playbook, map 2.3. Steps: (1) identify the format and load it, through delegation when parsing would flood the context; (2) dump to a queryable form before…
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
