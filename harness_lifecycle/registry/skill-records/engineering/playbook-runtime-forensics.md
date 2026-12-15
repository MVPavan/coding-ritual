---
skill: playbook-runtime-forensics
domain: engineering
stage: Building
substage: Diagnosis
secondary: []
family:
aliases: []
status: active
---
# playbook-runtime-forensics

a process running now (spinning, leaking, stuck) to diagnose from a live capture, with no fix wanted; an artifact captured earlier is trace-forensics.

**Boundary:** Explains a process running now (spinning, leaking, stuck) from a live capture, with no fix wanted; an artifact captured earlier is trace-forensics, and a fix with proof is bug-fix or perf-issue.

<!-- registry:generated traits -->
- `live-diagnosis-gate`: Capture from the live process rather than theorise from source and fix nothing, within the capture boundary of the skill's diagnosis branch, with a restart the last resort.
- `live-forensics-closeout`: On every exit of a live diagnosis, leave the process as found, remove instrumentation by its tag and name the artifacts kept.
<!-- /registry:generated traits -->

<!-- registry:generated lineage -->
- **cursor_plugins:playbook:pstack/skills/poteto-mode/playbooks/runtime-forensics** `pstack/skills/poteto-mode/playbooks/runtime-forensics.md` @ 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe
  - merged from: reference_harnesses/cursor_plugins/pstack/skills/poteto-mode/playbooks/runtime-forensics.md
  - modified: Capture is the diagnosis-only branch of performance-optimization, which names no cause, and the cause is one whole call to systematic-debugging (MS3, MS4).
  - modified: Proof on a live process means captures or probes that tell hypotheses apart, or instrumentation in a restarted copy with authority.
  - modified: Restart, kill and attach need authority (live-diagnosis-gate), and a closeout on every exit leaves the process as found.
  - dropped: CDP and browser capture; a stopped reply names that surface as unavailable. revisit_when: we adopt a browser control surface.
  - dropped: The hotfix in place, which changes production code.
  - dropped: The throughput checkpoint line, which says nothing for a read-only run.
<!-- /registry:generated lineage -->

<!-- registry:generated history -->
- `2026-12-11` **update** (2026-12-11-adlc-placement:018): Placed as playbook-runtime-forensics at engineering · Building · Diagnosis (ADLC change 1): its outcome is the cause of a live process's symptom, explained fro…
- `2026-12-08` **update** (2026-12-08-playbook-metadata:015): Owner ruling 2026-12-08 (bead cr-r2pa.3.25): the playbook's metadata (trigger, traits, steps, with its comments) moved unchanged from the file's leading block …
- `2026-11-02` **update** (2026-11-02-batch-2:169): Final critic F4: the capture boundary moved to performance-optimization's diagnosis branch, where every entry reaches it, and this gate refers to it (P6). The …
- `2026-11-02` **update** (2026-11-02-batch-2:166): Owner decision 2026-11-02 on live-diagnosis-gate: a request naming a process, or one the user plainly means, grants read-only sampling; anything injecting code…
- `2026-11-02` **adopt-merged** (2026-11-02-batch-2:162): Map 2.2, plan 5.2, MS3 and MS4: our order for a diagnosis from a live process; the capture and the cause stay with their skills.
- `2026-11-02` **add** (2026-11-02-batch-2:161): New playbook, plan 5.2. Steps: (1) performance-optimization's diagnosis-only branch for a caller's live capture, evidence only, with delegation when parsing wo…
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
