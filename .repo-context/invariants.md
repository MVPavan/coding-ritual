# Repository Contracts

Read the contracts affected by the change. Authority and Git safety live in
`AGENTS.md`; checks live in `.repo-context/verification.md`.

- **Valid manifests:** plugin and marketplace manifests must parse as JSON.
- **Shared skill catalog:** generated routing and `agents/openai.yaml` invocation
  policies match canonical skills; slash and shared-context references resolve.
  Check: `uv run python .claude/scripts/skill-catalog.py --check`.
