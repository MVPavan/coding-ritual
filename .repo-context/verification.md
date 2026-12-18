# Verification

Choose checks by what changed, from the table below. A file belongs to the
component it exercises, not to its directory.

This repository has no CI; these checks are its local gate.

## Claim → evidence

| Claim | Evidence | Not enough |
|---|---|---|
| Tests pass | The named command exits 0 and the expected tests ran | An earlier run; no tests collected |
| Bug fixed | The command that showed the original failure now passes | "The code changed" |
| Feature works | Driven end to end the way a user reaches it | Unit tests green |
| Agent completed | `git diff <base>..HEAD` and `git status` show the claimed change | The agent's report |
| Requirements met | Checked item by item against the brief | Tests passing |

When an end-to-end check is out of reach, report `PARTIAL`: Verified / Needs
human check / Why.

## Checks by changed material

| Changed material | Check |
|---|---|
| All changes | `git diff --check`; inspect diff/status and preserve unrelated work |
| Documentation | Validate changed paths and links; distinguish historical evidence from active guidance |
| Shell | `bash -n <file>`; `shellcheck <file>` when available |
| JSON | `python3 -m json.tool <file> >/dev/null` |
| Python hooks/scripts | `python3 -m py_compile <file>`; scoped lint/type checks from `.repo-context/coding-style.md` |
| Curation code (`curation/`), skill scripts, or their tests (`tests/curation/`, and the `tests/checks/` files that exercise a skill script or a hook, including `.agents/hooks*`) | `uv run pytest -q tests/curation tests/checks` |
| Beads → GitHub mirror: `.claude/hooks/bead-mirror.py` or `tests/mirror/` | `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider tests/mirror` (needs the real `bd`; the fake `gh` is put on `PATH`, so no test reaches GitHub) |
| COS contracts, adapters, and Phase 0 probes (`cos/`, `tests/cos/`) | `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider tests/cos`, `.venv/bin/ruff check tests/cos`, and `.venv/bin/mypy --strict tests/cos` (include `cos` when present) |
| Registry data, or a file it hashes (a skill, playbook or principle, `AGENTS.md`, a `.repo-context/` file with a `doc:` entry) | `uv run python harness_lifecycle/registry/registry.py check`; when it reports a generated view stale, run `build` first |
| Beads | `bd ready` or `bd list` succeeds; keep `.beads/issues.jsonl` current per the `beads` skill (`references/usage.md` §15) |
| Skills | `uv run python .claude/scripts/skill-catalog.py --check` validates catalog, pointers and invocation metadata; `--write` regenerates them |
| The Codex view: `.codex/`, a hook that `.codex/hooks/` shares, or the skill links | `uv run python .claude/scripts/sync-codex.py --check`; `--write` repairs drift |

**Dangerous-commands hook.** After changing
`.claude/hooks/block-dangerous-commands.sh`, prove it still blocks, not just
parses: pipe a known-dangerous payload through it, e.g.
`echo '{"tool_input":{"command":"git push --force"}}' | bash .claude/hooks/block-dangerous-commands.sh`,
and confirm exit code 2 with a BLOCKED message on stderr.
The Antigravity adapter must block it too: pipe
`printf '%s' '{"toolCall":{"name":"run_command","args":{"CommandLine":"git push --force"}}}' | python3 .agents/hooks/ag-hook.py block-dangerous-commands`
and confirm exit code 0 with `"decision": "deny"` on stdout.

## Plugin checks

These paths require the initialized `mvp-harness/` submodule. Read the relevant
plugin README for its current environment and prerequisites before running:

- `mvp-harness/plugins/mvp-plugin/test/run-tests.sh` — Docker-based from-zero install test
  for the installer (`from-zero.sh`).
- `mvp-harness/plugins/code-intel/test/run-tests.sh` — code-intel plugin tests.

Run the affected plugin's harness. If unavailable, report it as unverified.
Distribution compatibility, including the outstanding context-path migration,
is tracked in `docs/usage/mvp-plugin.md`.
