#!/usr/bin/env bash
# Deterministic reproducer check for 2026-12-16-nested-sync-remote (#33 / cr-ewv9).
# Runs inside the isolated temp workdir prepared by run_reproducers.py.
set -euo pipefail

PLUGIN=""
while [ $# -gt 0 ]; do
  case "$1" in
    --plugin) [ $# -ge 2 ] || { echo "usage: check.sh --plugin <dir>" >&2; exit 2; }; PLUGIN="$2"; shift ;;
    *) echo "unknown arg: $1" >&2; exit 2 ;;
  esac
  shift
done
[ -n "$PLUGIN" ] && [ -f "$PLUGIN/scripts/install-harness.sh" ] || { echo "invalid --plugin: $PLUGIN" >&2; exit 2; }

REPO="$PWD/repo"
STUB="$PWD/stub"
mkdir -p "$REPO/.beads" "$STUB"

# Noop bd stub so install-harness.sh exercises ensure_yaml_key without needing Dolt/network.
printf '#!/bin/sh\nif [ "${1:-}" = version ]; then echo "bd version 1.3.0"; exit 0; fi\nexit 0\n' > "$STUB/bd"
chmod +x "$STUB/bd"

git -C "$REPO" init -q -b main
git -C "$REPO" config user.email "repro@example.invalid"
git -C "$REPO" config user.name "Reproducer"
git -C "$REPO" remote add origin "https://github.com/example/reproducer.git"
: > "$REPO/.beads/metadata.json"
printf 'sync:\n  mode: git\n  remote: "git+https://old.invalid/r.git"\n' > "$REPO/.beads/config.yaml"
git -C "$REPO" add -A
git -C "$REPO" commit -qm "seed nested sync.remote"

PATH="$STUB:$PATH" CLAUDE_PLUGIN_ROOT="$PLUGIN" CLAUDE_PROJECT_DIR="$REPO" \
  bash "$PLUGIN/scripts/install-harness.sh" > "$PWD/adopt.log" 2>&1

CFG="$REPO/.beads/config.yaml"
if grep -q '^sync\.remote:' "$CFG"; then
  echo "FAIL: flat sync.remote: duplicate was appended"
  cat "$CFG"
  exit 1
fi
if ! grep -qx '  remote: "git+https://github.com/example/reproducer.git"' "$CFG"; then
  echo "FAIL: nested remote: was not updated in place"
  cat "$CFG"
  exit 1
fi
if ! grep -qx '  mode: git' "$CFG"; then
  echo "FAIL: sibling mode: git was lost"
  cat "$CFG"
  exit 1
fi

DOC_RC=0
PATH="$STUB:$PATH" CLAUDE_PLUGIN_ROOT="$PLUGIN" CLAUDE_PROJECT_DIR="$REPO" \
  bash "$PLUGIN/scripts/doctor.sh" > "$PWD/doctor.log" 2>&1 || DOC_RC=$?
if ! grep -qF "PASS  beads sync.remote set" "$PWD/doctor.log"; then
  echo "FAIL: doctor did not report nested sync.remote as set (rc=$DOC_RC)"
  cat "$PWD/doctor.log"
  exit 1
fi
echo "PASS: nested sync.remote updated in place and recognized by doctor"
