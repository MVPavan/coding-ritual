---
name: harness-publish
description: Publish this repo's harness into the mvp-plugin (the mvp-harness submodule) — stage the shippable skills as the plugin's template payload, run the provider-neutrality and leak audits, regenerate the shipped router and Codex sidecars, rebuild the residue template, validate both manifests, bump the version. Root-only; never runs in adopted repos.
disable-model-invocation: true
---

# harness-publish

This repo is the workshop; `mvp-harness/plugins/mvp-plugin` is the one plugin both
Claude Code and Codex install (with Antigravity hooks). Publishing is a manual,
user-authorized step. For direct edits to `mvp-plugin`'s own scripts, hooks or
tests prior to publishing, see
`.agents/skills/mvp-mode/playbooks/skill-curation/plugin-maintenance.md`.

## Steps

1. **Prerequisites and scope.** Confirm this is the source workshop and the
   `mvp-harness` submodule is initialized with `publish-plugin.sh` available. If
   absent, report the missing prerequisite; do not pretend publication ran. Read
   `mvp-harness/plugins/mvp-plugin/publish-manifest.txt` and confirm its `expect`
   skill count matches the current **shipped** set (root skills minus
   `repo-owned` entries in `.repo-context/harness-settings.txt`; workshop-only
   skill additions or retirements leave the shipped count unchanged). Only when
   the shipped count itself changed — and with commit authority for `mvp-harness` —
   update and commit `publish-manifest.txt` before publishing. Confirm
   publication, commit, tag and push authority separately; a no-commit or
   no-push instruction remains binding.

   **Preflight here.** Required root gates must pass; the publish script
   requires committed source and plugin trees unless an explicitly authorized
   dirty-tree mode applies:

   ```bash
   uv run python .claude/scripts/skill-catalog.py --check
   uv run python .claude/scripts/sync-codex.py --check
   uv run python harness_lifecycle/registry/registry.py check
   git status --short
   git -C mvp-harness status --short
   ```

2. **Dry run.** Shows the gates, the provider-neutrality audit on the source,
   and what rsync would change — writes nothing:

   ```bash
   bash mvp-harness/plugins/mvp-plugin/scripts/publish-plugin.sh --check
   ```

   Fix anything it reports **in this repo** (never in the plugin's
   `template/agents/skills/`, which each publish overwrites), re-run the catalog
   check, return here.

3. **Publish.** Pick the bump by the release contract below, from everything
   shipped since the last publish: compare all shipped source inputs
   (`.agents/skills/`, `.agents/hooks*`, `.claude/hooks*`, `.claude/settings.json`,
   `.claude/scripts/skill-catalog.py`, `.codex/`, `AGENTS.md`, `CLAUDE.md`,
   `.repo-context/harness-settings.txt`, and `harness_lifecycle/publish-scrub.txt`)
   against the previous `source-commit` in `publish-info.txt` (step 2's dry run
   covers only skills and caps its list at 40), plus any plugin commits made
   since `publish-info.txt` last changed.

   ```bash
   bash mvp-harness/plugins/mvp-plugin/scripts/publish-plugin.sh --bump <patch|minor|major> --smoke
   ```

   `--smoke` installs the result into a throwaway `$HOME` with `codex` and
   asserts discovery; drop it if `codex` is not on `PATH` or cannot run in the
   current environment. `--allow-dirty` only when the user has explicitly
   accepted publishing from an uncommitted tree. Each `--bump` run bumps again:
   if a run failed after its `version ->` line, re-run without `--bump` (and
   with `--allow-dirty` plus the same consent).

4. **Review, verify and commit the plugin repo** (a separate repository on its
   own branch). Commit only when commit authority was granted:

   ```bash
   git -C mvp-harness status --short
   git -C mvp-harness diff --stat
   ```

   Verify the complete generated change — both `git -C mvp-harness diff HEAD`
   and every untracked generated file listed by `git -C mvp-harness status --short` —
   against the chosen bump, and write this version's changelog entry now so it
   lands in the release commit. Written before step 3 and left uncommitted, it
   trips the dirty-tree gate.

   Run deterministic release acceptance on the candidate tree (both fresh-B and
   legacy `196a3ce`) before committing; when `--workshop "$PWD"` is passed and
   `harness_lifecycle/reproducers/` exists, `acceptance.sh` also validates all
   reproducers, requires every `open` and `resolved` deterministic reproducer to
   pass against the candidate, and warns on any `open` behavioral reproducer
   requiring manual verification. If plugin scripts also changed since the last
   publish, run the plugin test suites listed in
   `skill-curation/plugin-maintenance.md` too:

   ```bash
   (
     set -euo pipefail
     tmp_leg="$(mktemp -d)"
     trap 'rm -rf -- "$tmp_leg"' EXIT
     git -C mvp-harness archive 196a3ce plugins/mvp-plugin | tar -x -C "$tmp_leg"
     PATH="$PWD/.venv/bin:$PATH" bash mvp-harness/plugins/mvp-plugin/test/acceptance.sh \
       --plugin "$PWD/mvp-harness/plugins/mvp-plugin" --workshop "$PWD"
     PATH="$PWD/.venv/bin:$PATH" bash mvp-harness/plugins/mvp-plugin/test/acceptance.sh \
       --plugin "$PWD/mvp-harness/plugins/mvp-plugin" --legacy "$tmp_leg/plugins/mvp-plugin" --workshop "$PWD"
   )
   ```

   Stage explicit paths, commit with a message that names the plugin version
   and the source commit from `plugins/mvp-plugin/publish-info.txt`. When the
   user authorizes tagging, create the annotated tag on that release commit:

   ```bash
   git -C mvp-harness tag -a mvp-plugin-vX.Y.Z <release-sha> -m "mvp-plugin vX.Y.Z (source <src-sha>)"
   ```

   Do not push `mvp-harness` unless the user explicitly authorizes pushing it.

5. **Bump the submodule pointer and commit only when authorized.** Otherwise
   report the prepared plugin state and proposed pointer update:

   ```bash
   git add mvp-harness && git commit -m "chore(plugin): mvp-plugin vX.Y.Z (source <sha>)"
   ```

   Give consumers the update command verified against their current local CLI
   help, then start a new session to verify discovery. Do not assume a historical
   marketplace command is supported.

## Release contract

**The version is a promise to repositories that adopted the plugin.** Judge by
what they can observe, not by the size of the diff:

| Bump | Promise | Examples |
|---|---|---|
| `major` | breaking: they must change something, or behaviour they relied on is different | adopt/update contract change; a shipped skill removed or renamed |
| `minor` | backward-compatible addition, safe to update | new skill; new optional behaviour |
| `patch` | backward-compatible fix, safe to update | bug fix; wording that changes no behaviour |

When unsure whether a change is breaking, treat it as breaking. Never ship a
breaking change as `minor` or `patch`, including while the version is `0.y.z`.

**The changelog tells them what changed and whether it affects them.** It is
`CHANGELOG.md` at the plugin root, beside `publish-info.txt`; if it is missing,
create it with this release's entry and do not reconstruct older ones.

- Newest on top, headed `## [X.Y.Z] - YYYY-MM-DD`, grouped under whichever of
  `Added / Changed / Fixed / Deprecated / Removed / Security` apply.
- Curate it; do not paste `git log`. Phrase each line as the effect on an adopted
  repository, not the internal mechanics.
- A breaking change carries a migration note: what to do, and what replaces
  anything removed.
- A change committed directly in the plugin (`skills/`, `scripts/`) adds its line
  under `## [Unreleased]` in that same commit; the next release moves those lines
  under its version.

**Version, changelog and tag agree.** `publish-plugin.sh` alone sets the version,
in all four manifests and `publish-info.txt`; never hand-edit it. Copy the
changelog heading's version from `publish-info.txt`. Tag only when the user
chooses to: an annotated `mvp-plugin-vX.Y.Z` (the marketplace holds other plugins)
on the release commit in `mvp-harness`. Never move a published tag; publish a new
version instead.

## What the script enforces (so you know what a failure means)

| Failure line | Cause | Fix |
|---|---|---|
| `uncommitted changes` | source or plugin tree dirty | commit, or `--allow-dirty` with user consent |
| `NOT NEUTRAL <file>:<line>` | a shipped line names a Claude-only tool / env var / `.claude/skills/…` path without a "Claude Code: … / Codex: …" two-branch | reword in this repo; allowlist only with a reason in `publish-manifest.txt` (`neutral` / `skip`) |
| `expect template/agents/skills N, found M` (or `expect skills …`) | the shipped set (or the plugin-owned skills) changed | if intended, edit `expect` in `publish-manifest.txt` |
| `LEAK (…)` | project/machine string in a shipped file | genericise the source, or add a `rewrite` rule to this repo's `harness_lifecycle/publish-scrub.txt` (the sweep and leak list `scripts/lib/genericize.sh` reads) |
| `skill-catalog --check failed` | dead slash/path ref or sidecar drift in the shipped set | fix in this repo; plugin-owned skills (`adopt/update/doctor`) are fixed in the plugin |
| `cannot scrub without the workshop's scrub list` | `harness_lifecycle/publish-scrub.txt` missing, or without a `rewrite` and a `leak` rule | restore it (its header gives the format) |
| `claude plugin validate failed` | manifest schema | run it by hand for the detail |

Never edit `mvp-harness/plugins/mvp-plugin/template/` by hand: its
`agents/skills/` payload and residue are build output of this repo. The
plugin-owned skills in its `skills/` (`adopt`, `update`, `doctor`) and its
`scripts/` are edited in the plugin.
