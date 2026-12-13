# Evaluating a candidate capability

Run the `harness-evaluate` skill. Read the whole capability — from its pinned
`reference_harnesses/` folder or from a primary source fetched read-only into
`scratchpad/` with recorded commit/tree SHA and SHA-256 — including its
references and scripts, and compare against our nearest skill (`placing.md`
step 4), its ADLC coordinate and our trait vocabulary (`traits/ours.yaml`,
`registry.py overlap`). Judge:

- behaviour gain over what we have;
- overlap with our skills, and which one would own it;
- dependencies it brings (tools, other skills, a tracker);
- context cost: how much it loads, and when (model-invocable vs slash-only);
- maintenance: how often upstream changes it.

Outcomes: `adopt` (taken whole), `adopt-merged` (parts into one of ours, with
the adaptation), `reject` (not taken, on merit), `defer` (not now, with what
would bring it back), `out-of-scope` (not our kind of work).
An upstream skill's adoption is ruled trait by trait and recorded pending
before the build; a whole capability's `adopt` or `adopt-merged` is one event,
recorded once the adopted state exists. Both branches are in `../skill-curation.md` §2.
