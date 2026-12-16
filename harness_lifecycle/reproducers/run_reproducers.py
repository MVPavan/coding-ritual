#!/usr/bin/env python3
"""Validate and run adopter failure reproducers against a candidate plugin tree.

Usage:
  run_reproducers.py --reproducers <dir> [--plugin <candidate-plugin-dir>]
                     [--validate-only] [--include-resolved]
                     [--strict-behavioral] [--timeout 120]

Exit codes:
  0  all reproducer records valid and (unless --validate-only) every checked
     deterministic reproducer passed
  1  validation error, failing deterministic reproducer, or (--strict-behavioral)
     an open behavioral reproducer
  2  usage or missing prerequisite error
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError:
    print("reproducers: PyYAML is required", file=sys.stderr)
    sys.exit(2)

ID_RE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}-[a-z0-9][a-z0-9-]*$")
REQUIRED_STR_FIELDS = (
    "id",
    "status",
    "plugin_version",
    "runtime",
    "kind",
    "request",
    "observed",
    "expected",
)
OPTIONAL_STR_FIELDS = ("issue", "bead", "notes")
ALLOWED_FIELDS = (
    set(REQUIRED_STR_FIELDS)
    | set(OPTIONAL_STR_FIELDS)
    | {
        "check",
        "resolved_in",
        "environment",
        "doctor_summary",
    }
)
VALID_STATUS = {"open", "resolved"}
VALID_KIND = {"deterministic", "behavioral"}
ROOT_INFRA_FILES = {"README.md", "run_reproducers.py"}
ROOT_INFRA_DIRS = {"__pycache__"}
DOCTOR_SUMMARY_PREFIXES = ("FAIL  ", "WARN  ", "INCOMPLETE  ")

# Patterns that must never appear in committed adopter reproducers (YAML, keys,
# comments, or companion scripts).
HYGIENE_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("unedited TODO placeholder", re.compile(r"(?:^|\s)TODO(?::|\s)")),
    (
        "machine-local /home/ path",
        re.compile(r"(?<![A-Za-z0-9_.-])/home/[A-Za-z0-9_.-]+"),
    ),
    (
        "machine-local /Users/ path",
        re.compile(r"(?<![A-Za-z0-9_.-])/Users/[A-Za-z0-9_.-]+"),
    ),
    ("machine-local Windows Users path", re.compile(r"[A-Za-z]:\\Users\\[^\\\s]+")),
    ("private key block", re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----")),
    (
        "credential or token prefix",
        re.compile(
            r"\b(?:ghp_[A-Za-z0-9]{20,}|gho_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|"
            r"sk-[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16})\b"
        ),
    ),
]

GIT_CLEAR_EXACT = {
    "GIT_DIR",
    "GIT_WORK_TREE",
    "GIT_INDEX_FILE",
    "GIT_OBJECT_DIRECTORY",
    "GIT_ALTERNATE_OBJECT_DIRECTORIES",
    "GIT_COMMON_DIR",
    "GIT_NAMESPACE",
    "GIT_CEILING_DIRECTORIES",
    "GIT_CONFIG",
    "GIT_CONFIG_GLOBAL",
    "GIT_CONFIG_SYSTEM",
    "GIT_CONFIG_COUNT",
    "GIT_CONFIG_PARAMETERS",
    "GIT_PREFIX",
    "CLAUDE_PROJECT_DIR",
    "CLAUDE_PLUGIN_ROOT",
}


class _UniqueKeySafeLoader(yaml.SafeLoader):
    """SafeLoader rejecting duplicate mapping keys and non-string keys."""


def _construct_unique_mapping(
    loader: _UniqueKeySafeLoader, node: yaml.MappingNode, deep: bool = False
) -> dict[str, Any]:
    mapping: dict[str, Any] = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if not isinstance(key, str):
            raise yaml.constructor.ConstructorError(
                "while constructing a mapping",
                node.start_mark,
                f"non-string mapping key {key!r}",
                key_node.start_mark,
            )
        if key in mapping:
            raise yaml.constructor.ConstructorError(
                "while constructing a mapping",
                node.start_mark,
                f"duplicate mapping key {key!r}",
                key_node.start_mark,
            )
        mapping[key] = loader.construct_object(value_node, deep=deep)
    return mapping


_UniqueKeySafeLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _construct_unique_mapping
)


def _iter_strings(obj: Any, path: str = "") -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    if isinstance(obj, str):
        out.append((path, obj))
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            out.extend(_iter_strings(item, f"{path}[{idx}]"))
    elif isinstance(obj, dict):
        for k, v in obj.items():
            sub = f"{path}.{k}" if path else str(k)
            out.append((f"{sub} (key)", str(k)))
            out.extend(_iter_strings(v, sub))
    return out


def _inspect_tree(folder: Path) -> tuple[list[Path], list[str]]:
    """Walk folder without following links; reject symlinks, non-regular files, and traversal errors."""
    errors: list[str] = []
    regular_files: list[Path] = []
    if folder.is_symlink():
        return [], [f"symlink refused inside reproducer directory: {folder}"]

    def on_err(exc: OSError) -> None:
        errors.append(f"cannot traverse reproducer directory: {exc}")

    for root, dirs, files in os.walk(folder, followlinks=False, onerror=on_err):
        rpath = Path(root)
        for dname in sorted(dirs):
            cand = rpath / dname
            try:
                st = cand.lstat()
            except OSError as exc:
                errors.append(f"cannot stat {cand.relative_to(folder.parent)}: {exc}")
                continue
            if stat.S_ISLNK(st.st_mode):
                errors.append(
                    f"symlink refused inside reproducer directory: {cand.relative_to(folder.parent)}"
                )
        for fname in sorted(files):
            cand = rpath / fname
            rel = cand.relative_to(folder.parent)
            try:
                st = cand.lstat()
            except OSError as exc:
                errors.append(f"cannot stat {rel}: {exc}")
                continue
            if stat.S_ISLNK(st.st_mode):
                errors.append(f"symlink refused inside reproducer directory: {rel}")
            elif not stat.S_ISREG(st.st_mode):
                errors.append(
                    f"non-regular file refused inside reproducer directory: {rel}"
                )
            else:
                regular_files.append(cand)
    return regular_files, errors


def _safe_rel_inside(folder: Path, rel: str) -> Path | None:
    if not rel or rel.startswith("/") or "\\" in rel:
        return None
    parts = Path(rel).parts
    if not parts or any(p in ("", ".", "..") for p in parts):
        return None
    cur = folder
    for part in parts:
        cur = cur / part
        if cur.is_symlink():
            return None
    try:
        cur.resolve().relative_to(folder.resolve())
    except ValueError:
        return None
    return cur


def _scan_raw_file(path: Path, rel_label: str, errors: list[str]) -> None:
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        errors.append(f"cannot read UTF-8 text in {rel_label}: {exc}")
        return
    for lineno, line in enumerate(text.splitlines(), start=1):
        for label, pat in HYGIENE_PATTERNS:
            if pat.search(line):
                errors.append(f"sanitization failure in {rel_label}:{lineno}: {label}")


def validate_reproducer_dir(folder: Path) -> tuple[dict[str, Any] | None, list[str]]:
    regular_files, errors = _inspect_tree(folder)
    if errors:
        return None, errors

    rec_path = folder / "reproducer.yaml"
    if not rec_path.is_file():
        return None, [f"missing reproducer.yaml in {folder.name}"]

    try:
        raw = rec_path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return None, [f"cannot read {rec_path}: {exc}"]

    try:
        docs = list(yaml.load_all(raw, Loader=_UniqueKeySafeLoader))
    except (yaml.YAMLError, ValueError) as exc:
        return None, [f"invalid YAML in {folder.name}/reproducer.yaml: {exc}"]

    if len(docs) != 1 or not isinstance(docs[0], dict):
        return None, [f"{folder.name}/reproducer.yaml must be a single YAML mapping"]

    data: dict[str, Any] = docs[0]
    unknown = sorted(set(data.keys()) - ALLOWED_FIELDS)
    if unknown:
        errors.append(f"unknown field(s): {', '.join(unknown)}")

    for field in REQUIRED_STR_FIELDS:
        val = data.get(field)
        if not isinstance(val, str) or not val.strip():
            errors.append(f"field '{field}' must be a non-empty string")

    for field in OPTIONAL_STR_FIELDS:
        if field in data:
            val = data[field]
            if not isinstance(val, str) or not val.strip():
                errors.append(
                    f"field '{field}' must be a non-empty string when present"
                )

    rec_id = data.get("id")
    if isinstance(rec_id, str):
        if rec_id != folder.name:
            errors.append(
                f"id '{rec_id}' does not match directory name '{folder.name}'"
            )
        if not ID_RE.fullmatch(rec_id):
            errors.append(f"id '{rec_id}' must match YYYY-MM-DD-<kebab-slug>")

    status = data.get("status")
    if isinstance(status, str) and status not in VALID_STATUS:
        errors.append(f"status '{status}' must be one of {sorted(VALID_STATUS)}")

    kind = data.get("kind")
    if isinstance(kind, str) and kind not in VALID_KIND:
        errors.append(f"kind '{kind}' must be one of {sorted(VALID_KIND)}")

    resolved_in = data.get("resolved_in")
    if status == "resolved":
        if not isinstance(resolved_in, str) or not resolved_in.strip():
            errors.append(
                "resolved_in must be a non-empty string when status is 'resolved'"
            )
    elif status == "open" and "resolved_in" in data and resolved_in is not None:
        errors.append("resolved_in must be omitted or null when status is 'open'")

    check_rel = data.get("check")
    if kind == "deterministic":
        if not isinstance(check_rel, str) or not check_rel.strip():
            errors.append(
                "check must name a relative executable script when kind is 'deterministic'"
            )
        else:
            check_path = _safe_rel_inside(folder, check_rel)
            if check_path is None or not check_path.is_file():
                errors.append(
                    f"check '{check_rel}' is missing or escapes {folder.name}"
                )
            elif not os.access(check_path, os.X_OK):
                errors.append(f"check '{check_rel}' is not executable")
    elif kind == "behavioral" and check_rel is not None:
        errors.append("check must be omitted or null when kind is 'behavioral'")

    if "environment" in data:
        env_map = data["environment"]
        if not isinstance(env_map, dict):
            errors.append("environment must be a mapping when present")
        else:
            for ek, ev in env_map.items():
                if not isinstance(ek, str) or not ek.strip():
                    errors.append("environment keys must be non-empty strings")
                if not isinstance(ev, (str, int, float, bool)):
                    errors.append(
                        f"environment['{ek}'] must be a scalar string, number, or boolean"
                    )

    if "doctor_summary" in data:
        ds = data["doctor_summary"]
        if not isinstance(ds, list) or not all(isinstance(x, str) for x in ds):
            errors.append("doctor_summary must be a list of strings when present")
        else:
            for idx, item in enumerate(ds):
                if "\n" in item or "\r" in item:
                    errors.append(f"doctor_summary[{idx}] must be a single line")
                elif not item.startswith(DOCTOR_SUMMARY_PREFIXES):
                    errors.append(
                        f"doctor_summary[{idx}] must start with FAIL, WARN, or INCOMPLETE"
                    )

    # Hygiene check 1: decoded strings (including keys) in reproducer.yaml
    for field_path, text in _iter_strings(data):
        for label, pat in HYGIENE_PATTERNS:
            if pat.search(text):
                errors.append(f"sanitization failure in '{field_path}': {label}")

    # Hygiene check 2: raw text of every verified regular file in the reproducer folder
    # (catches YAML comments, keys, companion check.sh, and fixture files).
    for fpath in regular_files:
        rel_label = str(fpath.relative_to(folder.parent))
        _scan_raw_file(fpath, rel_label, errors)

    if errors:
        return None, errors
    return data, []


def _isolated_env(work_dir: Path) -> dict[str, str]:
    env = {
        k: v
        for k, v in os.environ.items()
        if k not in GIT_CLEAR_EXACT
        and not k.startswith("XDG_")
        and not re.match(r"^GIT_CONFIG_(KEY|VALUE)_[0-9]+$", k)
    }
    home = work_dir / "home"
    tmp = work_dir / "tmp"
    home.mkdir(parents=True, exist_ok=True)
    tmp.mkdir(parents=True, exist_ok=True)
    env["HOME"] = str(home)
    env["TMPDIR"] = str(tmp)
    env["XDG_CONFIG_HOME"] = str(home / ".config")
    env["XDG_CACHE_HOME"] = str(home / ".cache")
    env["XDG_DATA_HOME"] = str(home / ".local/share")
    env["XDG_STATE_HOME"] = str(home / ".local/state")
    env["GIT_CONFIG_NOSYSTEM"] = "1"
    env["GIT_CONFIG_GLOBAL"] = str(home / ".gitconfig")
    return env


def run_deterministic_check(
    folder: Path, check_rel: str, plugin_dir: Path, timeout_sec: int
) -> tuple[bool, str]:
    script = (folder / check_rel).resolve()
    work_dir = Path(tempfile.mkdtemp(prefix="mvp-repro-"))
    os.chmod(work_dir, 0o700)
    try:
        env = _isolated_env(work_dir)
        proc = subprocess.Popen(
            ["bash", str(script), "--plugin", str(plugin_dir)],
            cwd=str(work_dir),
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            start_new_session=True,
        )
        try:
            out, _ = proc.communicate(timeout=timeout_sec)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            out, _ = proc.communicate()
            return False, f"timed out after {timeout_sec}s\n{out}".strip()
        return proc.returncode == 0, (out or "").strip()
    finally:
        shutil.rmtree(work_dir, ignore_errors=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate and run adopter failure reproducers against a candidate plugin tree."
    )
    parser.add_argument(
        "--reproducers", required=True, help="Directory holding reproducer folders"
    )
    parser.add_argument(
        "--plugin",
        help="Candidate mvp-plugin directory (required unless --validate-only)",
    )
    parser.add_argument(
        "--validate-only",
        action="store_true",
        help="Validate reproducer folders (schema, containment, sanitization) without executing checks",
    )
    parser.add_argument(
        "--include-resolved",
        action="store_true",
        help="Also rerun resolved deterministic reproducers as regression checks",
    )
    parser.add_argument(
        "--strict-behavioral",
        action="store_true",
        help="Fail instead of warning when an open behavioral reproducer exists",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=120,
        help="Per-reproducer timeout in seconds (default: 120)",
    )
    args = parser.parse_args(argv)

    repro_root = Path(args.reproducers)
    if repro_root.is_symlink():
        print(f"reproducers: symlinked root refused: {repro_root}", file=sys.stderr)
        return 2
    if not repro_root.is_dir():
        print(f"reproducers: directory not found: {repro_root}", file=sys.stderr)
        return 2

    plugin_dir: Path | None = None
    if not args.validate_only:
        if not args.plugin:
            print(
                "reproducers: --plugin is required unless --validate-only is set",
                file=sys.stderr,
            )
            return 2
        cand = Path(args.plugin)
        if not (cand / "scripts/install-harness.sh").is_file():
            print(f"reproducers: not a valid plugin directory: {cand}", file=sys.stderr)
            return 2
        plugin_dir = cand.resolve()

    if args.timeout <= 0:
        print("reproducers: --timeout must be positive", file=sys.stderr)
        return 2

    passed = 0
    warned = 0
    failed = 0
    open_count = 0
    resolved_count = 0

    for entry in sorted(repro_root.iterdir()):
        name = entry.name
        if name in ROOT_INFRA_FILES and not entry.is_symlink() and entry.is_file():
            continue
        if name in ROOT_INFRA_DIRS and not entry.is_symlink() and entry.is_dir():
            continue
        if entry.is_symlink():
            failed += 1
            print(f"  FAIL  validate {name}: symlink refused at reproducer root")
            continue
        if not entry.is_dir():
            failed += 1
            print(
                f"  FAIL  validate {name}: unexpected non-directory entry at reproducer root"
            )
            continue

        data, errs = validate_reproducer_dir(entry)
        if errs or data is None:
            failed += 1
            print(f"  FAIL  validate {name}: {'; '.join(errs)}")
            continue

        rec_id = data["id"]
        status = data["status"]
        kind = data["kind"]
        if status == "open":
            open_count += 1
        else:
            resolved_count += 1

        if args.validate_only:
            passed += 1
            print(f"  PASS  validate {rec_id} ({status}, {kind})")
            continue

        if status == "open" and kind == "behavioral":
            msg = (
                f"manual-verify {rec_id}: open behavioral reproducer "
                f"(runtime={data['runtime']}, reported on v{data['plugin_version']}) "
                f"requires fresh-context verification before release"
            )
            if args.strict_behavioral:
                failed += 1
                print(f"  FAIL  {msg}")
            else:
                warned += 1
                print(f"  WARN  {msg}")
            continue

        if status == "resolved" and (kind == "behavioral" or not args.include_resolved):
            continue

        assert plugin_dir is not None
        ok, output = run_deterministic_check(
            entry, data["check"], plugin_dir, args.timeout
        )
        label = "open" if status == "open" else "regression"
        if ok:
            passed += 1
            print(f"  PASS  {label} {rec_id} ({data['runtime']})")
        else:
            failed += 1
            print(f"  FAIL  {label} {rec_id} ({data['runtime']})")
            if output:
                for line in output.splitlines()[:25]:
                    print(f"        {line}")

    print(
        f"==== reproducers: {passed} pass, {warned} warn (manual), {failed} fail "
        f"(open: {open_count}, resolved: {resolved_count}) ===="
    )
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
