# Adopter Failure Reproducers

Optional, human-reviewed failure reproducers returned from adopted repositories
and verified against candidate `mvp-plugin` releases (`cr-q8fv`).

Nothing is exported automatically from an adopted repository. An adopter runs
`doctor.sh --reproducer` locally, reviews and edits the printed YAML (filling in
the request, observed behavior, and expected outcome, and removing any
repo-specific names or secrets), and hands it back manually (for example in an
issue or PR on `coding-ritual`).

## Layout

One directory per reproducer, named by its ID:

```text
harness_lifecycle/reproducers/
├── README.md
├── run_reproducers.py
└── YYYY-MM-DD-<short-slug>/
    ├── reproducer.yaml
    └── check.sh              # required when kind == deterministic; executable
```

## Schema (`reproducer.yaml`)

| Field | Required | Values / rules |
|---|---|---|
| `id` | yes | Matches the folder name: `^[0-9]{4}-[0-9]{2}-[0-9]{2}-[a-z0-9][a-z0-9-]*$` |
| `status` | yes | `open` or `resolved` |
| `plugin_version` | yes | Non-empty string (e.g. `"2.0.0"` or `"2.0.0 (3c868fc0)"`) |
| `runtime` | yes | Non-empty string (e.g. `claude-code`, `codex`, `antigravity`, `installer`, `doctor`) |
| `kind` | yes | `deterministic` (runnable `check` script) or `behavioral` (agent-session verification) |
| `request` | yes | Non-empty string: command, skill invocation, or prompt that triggered the failure |
| `observed` | yes | Non-empty string: what actually happened |
| `expected` | yes | Non-empty string: expected artifact, exit code, or behavior |
| `check` | when `deterministic` | Relative path inside the reproducer folder (no `..`, no symlinks, regular executable file); `null`/omitted when `behavioral` |
| `resolved_in` | when `resolved` | Non-empty string naming the release/commit/PR or ledger event that resolved it; must be `null`/omitted when `open` |
| `environment` | optional | Mapping of non-empty string keys to scalar values (no paths or hostnames) |
| `doctor_summary` | optional | List of sanitized `FAIL  `, `WARN  `, or `INCOMPLETE  ` lines (`<REPO>`, `<HOME>`, `<REMOTE>`) |
| `issue` | optional | Non-empty GitHub issue reference (e.g. `"#33"`) |
| `bead` | optional | Non-empty Beads ID (e.g. `"cr-ewv9"`) |
| `notes` | optional | Non-empty sanitized context string |

Duplicate YAML mapping keys and non-string keys are rejected. Only `README.md`, `run_reproducers.py`, `__pycache__/`, and valid reproducer directories may live directly under `harness_lifecycle/reproducers/`; symlinks (including a linked root) and stray entries fail validation.

## Sanitization rules (enforced by `run_reproducers.py`)

Committed reproducers must pass static hygiene checks across both decoded YAML keys/values and the raw UTF-8 text of every file inside the reproducer folder (including YAML comments and companion `check.sh` scripts):

- No unedited `TODO:` placeholders in any field.
- No machine-local home paths (`/home/<user>`, `/Users/<user>`, `C:\Users\`).
- No private keys or token/credential prefixes (`sk-`, `ghp_`, `gho_`, `github_pat_`, `AKIA`).
- No symlinks anywhere inside a reproducer folder.

## Contract for `check.sh`

When `kind: deterministic`, `run_reproducers.py` executes:

```bash
bash <reproducer-dir>/<check> --plugin <candidate-plugin-dir>
```

inside a fresh mode-700 temp work directory with `HOME`, `TMPDIR`, `XDG_CONFIG_HOME`, `XDG_CACHE_HOME`, `XDG_DATA_HOME`, `XDG_STATE_HOME` (other inherited `XDG_*` variables cleared), and `GIT_CONFIG_NOSYSTEM=1` isolated and inherited `GIT_*` selectors cleared.

- Exit `0`: the candidate plugin passes this reproducer.
- Non-zero exit: the reproducer still fails (or regressed) on the candidate; the
  release gate fails.

## Release gate behavior

`acceptance.sh --workshop <dir>` runs:

```bash
python3 harness_lifecycle/reproducers/run_reproducers.py \
  --reproducers harness_lifecycle/reproducers \
  --plugin <candidate-plugin-dir> \
  --include-resolved
```

- Every reproducer folder is validated (schema + sanitization).
- Every `open` `deterministic` reproducer must exit `0` against the candidate
  (otherwise the release gate fails).
- Every `open` `behavioral` reproducer prints a `WARN  manual-verify` line
  requiring manual or fresh-context verification before closing it (it never
  fabricates a deterministic pass; pass `--strict-behavioral` to fail on open
  behavioral reproducers).
- With `--include-resolved`, every `resolved` `deterministic` reproducer is
  rerun as a regression check and must exit `0`.
