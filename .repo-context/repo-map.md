# Repository Map

Coding Ritual builds reusable agent harnesses and curates reference patterns.
`AGENTS.md` owns policy; `.repo-context/docs-index.md` routes task-specific
reading.

| Area | Start here |
|---|---|
| Shared guidance and vocabulary | `.repo-context/` |
| Skills | `.agents/skills/` (the real skill tree; `.claude/skills` is a link to it); handoffs to other agents use the `delegation` skill's roles, not agent definitions |
| Runtime integrations | `.claude/` hooks/settings; `.codex/` configuration, agents and hooks; `.agents/` skills and Antigravity hooks |
| Curation code and tests | `curation/`, `tests/` |
| Specs and decisions | `docs/specs/`, `docs/adr/`, `docs/decisions/` |
| Interview outputs (`grilling`) | `docs/interviews/` |
| Codex remote-control notes | `scripts/` |
| Reference curation | `harness_lifecycle/`, `harness_learnings/` |
| Task state and lifecycle | `.beads/` (data, config, hooks); policy in the `beads` skill |
| Temporary artifacts | `scratchpad/` (gitignored) |

`docs/workstreams/` holds active roadmaps, plans, and execution evidence.
`mvp-harness/` is the distribution submodule; its plugins
live under `mvp-harness/plugins/`.
`reference_harnesses/` holds external reference submodules; written codebase research
reports live under `docs/research/codebases/`. Check initialization before using submodule paths. The `.repo-context/` installer
migration is a separate distribution change; see `docs/usage/mvp-plugin.md`.

Python dependencies live in `pyproject.toml`; Bash handles scripts and hooks.
Work for another agent or model is delegated through the `delegation` skill.
Tool availability and model settings come from the active runtime, not this map.
