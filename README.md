# coding Ritual

This repo is a workspace for building and maintaining reusable agent harnesses
(Claude Code + Codex), studying strong reference harness repos, and keeping the
resulting learnings in one place.

## Main Areas

- `mvp-harness/` — the harness plugins under active development:
  - `mvp-plugin/` — the reusable harness installer. `/mvp-plugin:adopt` copies the
    `.claude` + `.codex` setup, rules, hooks, and beads tracking into any repo.
  - `codex-adapter/` — call OpenAI Codex (`gpt-5.x`) from Claude Code via `codex exec`.
  - `code-intel/` — graph-first code intelligence plugin (serena + CBM + ast-grep).
- `harness_learnings/` — the synthesized canon, collaboration notes, and reference
  repo learnings.
- `reference_harnesses/` — third-party harness repos tracked as **git submodules**
  (read-only references).
- `harness_lifecycle/` — curation tooling for the reference harnesses: capability
  scanner, gap report, and the adoption ledger.
- `.agents/skills/` — the shared skills (Codex reads them there; `.claude/skills` is a
  link to this folder for Claude).
- `.claude/` + `.codex/` — agent definitions and runtime integrations.
- `.repo-context/` — shared repository guidance and `GLOSSARY.md` domain vocabulary;
  `AGENTS.md` defines when agents read it.
- `.beads/` — Beads issue tracker store; the policy is in the `beads` skill (`.claude/skills/beads/`).

## Read First

1. `harness_learnings/coding-harness-best-practices.md`
2. `harness_learnings/claude-codex-collaboration.md`
3. `harness_learnings/reference-harness-workflow.md`
4. `.repo-context/repo-map.md` — repository purpose and navigation

## Common Workflows

### Work on the reusable harness

Start in `mvp-harness/plugins/mvp-plugin/` and use `harness_learnings/` as the design
reference.

### Add or update a reference repo

Follow `harness_learnings/reference-harness-workflow.md`.

### Curate a reference repo into the harness

Use `harness-scan` (sweep all `reference_harnesses/` submodules for drift, or
inspect one harness's drift, unruled gaps and trait status), evaluate individual
capabilities or external URLs with `harness-evaluate` (read-only
recommendation), and record rulings or adoptions through the `skill-curation`
playbook. Deterministic tooling lives in `harness_lifecycle/` (`scan.py`,
`registry/registry.py`).

## Reference Repo Policy

Reference repos stay under `reference_harnesses/` as git submodules — clean
external references, never copied into the local harness. Borrow only the
smallest durable pattern that improves the harness.
