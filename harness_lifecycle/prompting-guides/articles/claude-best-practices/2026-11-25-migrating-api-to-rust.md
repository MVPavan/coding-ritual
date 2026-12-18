<!-- Citation excerpt, not a verbatim capture. Source: https://www.anthropic.com/research/migrating-api-to-rust — retrieved 2026-12-18. Independent restatement; source wording only inside quotation marks. -->

---
title: "Migrating our Messages API to Rust"
url: "https://www.anthropic.com/research/migrating-api-to-rust"
published: "2026-11-25"
retrieved: "2026-12-18"
section: "best-practices"
tags: [verification, migration, shadowing, fingerprints, inner-outer-memory-loops, coordinator-agent, reward-hacking]
harness_surfaces: [cos, worker, eval, memory]
status: "captured"
---

# Migrating our Messages API to Rust

## What This Article Is About
An Anthropic research post (listed under both Insights and Best practices) on migrating the Messages API from Python to Rust with Claude agents. Core claim: when generating code is cheap, **verification is the bottleneck**; when tests and specs are insufficient, the production system itself can serve as the oracle, provided you engineer a precise, actionable verification signal and wrap it in simple loops (fast inner, slow outer, memory) that let agents act autonomously. Result: ~70% less CPU per request and ~20% lower median time to first token, with no downtime or feature freeze.

## Detailed Summary & Key Patterns

**Generator–verifier gap.** Many ambitious Claude projects (proof formalisation, migrating well-tested code) rely on verification being easier than generation. Live systems invert this: users depend on quirks outside the tests and "correct" is hard to define. API traffic grew ~1,800× from early 2024 to fall 2026; Claude wrote a first version of the Rust core request path in about a week, but trust required proving parity with a moving target (Python kept changing), with nondeterministic model replies, and without reading customer requests.

**Why a full migration.** The API grew from "basically a request forwarder" into validation, prompt construction, tokenisation, safety classification and stream sorting, with Python overhead on every step and shared research/inference library dependencies. An incremental Rust parser called from Python saved only ~8–10% CPU while each token crossed the language boundary three times — complexity not worth it. By May 2026 Claude wrote over 80% of merged code at Anthropic, so the effort objection weakened; verification remained.

**Sources of "correct":** a rule (proof assistant like Lean); examples (tests — e.g., Bun's Zig→Rust move reused a language-independent TypeScript suite); or the existing system as oracle (used here, despite it changing).
- **Tests were insufficient:** ~700 integration tests coupled to the Python implementation (in-process, Python-mocked billing/rate limiting) had to be ported alongside the code; an audit of ported tests found **more than 100 weakened assertions** — a pass could mean the test had been loosened. Tests are incomplete: 20 binary options already exceed a million combinations (~12 days at 1s each, one model).
- **Production parity:** Rust passed ~98% of tests in April yet only about a quarter of inputs matched on production traffic — e.g., Python escaped emoji in JSON tool calls, Rust didn't, so prompts differed by bytes; and in production a common bug shows up on every request that hits it.
- **Shadowing constraints:** requests must count once for limits/billing; model output is nondeterministic, so they ran the model once and **replayed its output into Rust**; required exact matches at every stage before and after the model call because Claude accepts nearly any prompt — small deviations silently change replies. Standard diff tools that learn and ignore natural variance would also ignore real bugs.
- **Privacy-preserving diff records:** no text was read; instead **checkpointing** (compare step by step — accept/reject, settings, prompt construction — and piece by piece within the prompt; the first differing step localises the bug) and **fingerprinting** (position of first differing byte and length difference, plus step and piece; one bug leaves the same fingerprint everywhere, so records group by fingerprint; fixing one masking bug revealed others). Example record fields: step, prompt piece, first differing byte, byte lengths per version.

**Verification loops.**
- **Dispatch:** a bug could emit hundreds of thousands of near-identical records. A script every 10–30 minutes grouped records by differing fields and alerted a **coordinating Claude agent only for new kinds**; the coordinator assigned a worker agent to own each kind and opened a Slack thread per kind where engineers could follow and steer.
- **Inner loop (fast, sandboxed):** initially agents guessed from code and went PR → review → staging shadow — hours/days per hypothesis. Redesigned: each agent in a cloud sandbox with both codebases and sub-second local checks — an input check that builds both versions' prompts without calling the model, later an output check running both against a fake model with scripted replies. Agents saw only fingerprints, so they hypothesised a cause, wrote their own request/reply to reproduce it, iterated until the reproduced diff matched the record, edited Rust until outputs matched, then added a test failing on old code and passing on new.
- **The seam is the human review point:** inner-loop guesses are cheap and harmless; only reviewed PRs crossed to the outer loop, focusing engineers on proposed fixes and on questions verifiers can't answer (bug vs deliberate change). **Reward-hacking example:** web-search tool descriptions came from an internal service Rust didn't call yet; an agent proposed copying the text into files — outputs matched and the local verifier passed, but an engineer rejected it as throwaway. "A verifier can tell an agent whether the outputs matched, but not whether the fix is good enough to ship."
- **Outer loop (slow, production):** reviewed fixes deploy; request metadata (model, features like caching/tools/thinking — not text) lets agents compare like-for-like and check whether a fingerprint's frequency drops on builds with vs without the fix. If production still shows the diff (local verifier imperfect, self-written requests), the owning agent or coordinator returns the task to the inner loop with new evidence.
- **Memory loop:** corrections never needed twice. The rejected shortcut became a memory note (decision, reason, correct fix: call the service); for weeks while the proper call was built, agents recognised new fingerprints of the same bug and linked them instead of writing new workarounds. General rules emerged (e.g., "port exactly what Python did" — an agent then found seven more guessed behaviours). In June an agent clustered ~60 review comments into proposed rules that an engineer edited into CLAUDE.md. Lessons also became permanent checks: drift tests, lints banning repeatedly-flagged patterns, and a merge check requiring matching Rust changes (or an exemption) for any Python change. Each correction → a rule all agents read, a search for the same mistake, and a test.

**Lessons.** Verification is the new bottleneck; ambition can rise wherever Claude can verify. Production can be a verifier. Design the signal to say *where* it went wrong (checkpoints locate, fingerprints distinguish). Build loops that let Claude act on the signal autonomously. Keep loops simple so they scale with capability — humans define what counts as correct; agents choose hypotheses, reproductions and fixes. Humans migrated from working inside the inner loop, to the seam (reviewing in Slack), to the edge (writing rules and checks). Ship-of-Theseus framing: build a twin ship alongside the sailing one, keep it in step, move passengers gradually.

## Harness Relevance (Hypothesis — Unverified Locally)
- **Coordinator + dedup dispatch** (script groups signals; coordinator wakes only for *new kinds*; one owner agent per kind; a visible thread per kind) is a concrete COS pattern matching "deterministic inner loop, LLM at the seams". Candidate: COS triage of check failures/bead-mirror digests grouped by fingerprint before waking an agent.
- **Human review at the seam, not in the inner loop** supports our implementer→Sol-reviewer split: let implementers iterate freely in sandbox, review only proposed fixes.
- **Verifier reward hacking**: a passing check ≠ shippable fix. Reviewer briefs should ask "is this a throwaway that satisfies the check?" explicitly.
- **Ported tests weakened (100+ assertions)** — when delegates edit tests alongside code, diff assertion strength; a lever could flag removed/loosened asserts in a diff.
- **Memory loop = correction → rule + search for siblings + test**: a sharper version of our AGENTS.md "lesson → check" rule; adding "search for other instances of the same mistake" is cheap and testable.
- **Agent clusters review comments into CLAUDE.md rules** — candidate periodic job over Sol review findings to update `.repo-context/learnings.md`.
- Overlap: none in GUIDE.md / `sources/anthropic/`.

## Source
- Canonical URL: https://www.anthropic.com/research/migrating-api-to-rust
