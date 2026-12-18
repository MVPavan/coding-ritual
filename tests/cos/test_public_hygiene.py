"""Workshop-level public hygiene checks for COS artifacts.

Enforces private-identifier and machine-local path exclusions across COS-owned
workshop files and any explicitly supplied changed paths, while accepting
legitimate public workshop references (such as `coding-ritual` and
`harness_lifecycle/`).
"""

from __future__ import annotations

import os
import re
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
PUBLISH_SCRUB_PATH = REPO_ROOT / "harness_lifecycle" / "publish-scrub.txt"
DEFAULT_SCRATCHPAD_DIR = REPO_ROOT / "scratchpad"


def discover_default_denylists(scratchpad_dir: Path = DEFAULT_SCRATCHPAD_DIR) -> list[Path]:
    """Discover private-denylist.txt files under scratchpad/ (depth 1 and 2), aligned with genericize.sh."""
    if scratchpad_dir.is_symlink():
        raise ValueError(f"refusing symlinked scratchpad directory: {scratchpad_dir}")
    if not scratchpad_dir.exists():
        return []
    if not scratchpad_dir.is_dir():
        raise ValueError(f"scratchpad path is not a directory: {scratchpad_dir}")
    found: list[Path] = []
    top = scratchpad_dir / "private-denylist.txt"
    if top.exists() or top.is_symlink():
        found.append(top)
    for child in sorted(scratchpad_dir.iterdir()):
        if child.is_symlink():
            if (child / "private-denylist.txt").exists():
                raise ValueError(f"refusing symlinked scratchpad subdirectory containing denylist: {child}")
            continue
        if not child.is_dir():
            continue
        nested = child / "private-denylist.txt"
        if nested.exists() or nested.is_symlink():
            found.append(nested)
    return found

# Labels from harness_lifecycle/publish-scrub.txt that apply inside the public
# workshop itself (deliberately excluding source-harness repo/path labels).
WORKSHOP_SCRUB_LABELS = frozenset({"project name", "machine path"})

# Generic machine-local home path patterns (excluding angle-bracket placeholders).
GENERIC_MACHINE_PATH_RULES: tuple[tuple[str, re.Pattern[str]], ...] = (
    (
        "unix home path",
        re.compile(r"(?:^|[^A-Za-z0-9_<])/home/[a-zA-Z0-9._-]+(?:/|[^A-Za-z0-9._>-]|$)"),
    ),
    (
        "macos home path",
        re.compile(r"(?:^|[^A-Za-z0-9_<])/Users/[a-zA-Z0-9._-]+(?:/|[^A-Za-z0-9._>-]|$)"),
    ),
)

COS_OWNED_PATHS: tuple[Path, ...] = (
    REPO_ROOT / "docs" / "specs" / "2026-12-18-cos-architecture.md",
    REPO_ROOT / "docs" / "workstreams" / "cos",
    REPO_ROOT / "cos",
    REPO_ROOT / "tests" / "cos",
)


@dataclass(frozen=True)
class HygieneRule:
    label: str
    pattern: re.Pattern[str]


@dataclass(frozen=True)
class HygieneViolation:
    path: Path
    location: str  # "filename" or "line:<n>"
    label: str
    matched: str


def _load_publish_scrub_workshop_rules(scrub_path: Path = PUBLISH_SCRUB_PATH) -> list[HygieneRule]:
    rules: list[HygieneRule] = []
    if not scrub_path.is_file():
        return rules
    for raw_line in scrub_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split("\t")
        if len(parts) < 3 or parts[0] != "leak":
            continue
        pattern_text, label = parts[1], parts[2].strip()
        if label in WORKSHOP_SCRUB_LABELS:
            rules.append(HygieneRule(label=label, pattern=re.compile(pattern_text, re.IGNORECASE)))
    return rules


def _load_denylist_file(path: Path, *, required: bool = False) -> list[HygieneRule]:
    if not path.exists() and not path.is_symlink():
        if required:
            raise FileNotFoundError(f"explicit private denylist does not exist: {path}")
        return []
    if not path.is_file():
        raise ValueError(f"private denylist is not a regular file: {path}")
    rules: list[HygieneRule] = []
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        entry = raw_line.strip()
        if not entry or entry.startswith("#"):
            continue
        rules.append(HygieneRule(label="private denylist", pattern=re.compile(re.escape(entry), re.IGNORECASE)))
    return rules


def load_workshop_rules(
    *,
    scrub_path: Path = PUBLISH_SCRUB_PATH,
    denylist_path: Path | None = None,
    extra_denylist: Sequence[str] = (),
) -> list[HygieneRule]:
    """Build the workshop-specific hygiene rule set."""
    rules: list[HygieneRule] = [
        HygieneRule(label=label, pattern=pat) for label, pat in GENERIC_MACHINE_PATH_RULES
    ]
    rules.extend(_load_publish_scrub_workshop_rules(scrub_path))

    env_path = os.environ.get("COS_PRIVATE_DENYLIST_FILE")
    if denylist_path is not None:
        rules.extend(_load_denylist_file(denylist_path, required=True))
    elif env_path is not None and env_path != "":
        rules.extend(_load_denylist_file(Path(env_path), required=True))
    else:
        for default_path in discover_default_denylists():
            rules.extend(_load_denylist_file(default_path, required=True))

    for token in extra_denylist:
        if token.strip():
            rules.append(
                HygieneRule(
                    label="extra private denylist",
                    pattern=re.compile(re.escape(token.strip()), re.IGNORECASE),
                )
            )
    return rules


def _iter_files(paths: Sequence[Path]) -> list[Path]:
    found: list[Path] = []
    for root in paths:
        if not root.exists():
            continue
        if root.is_file():
            found.append(root)
            continue
        for child in sorted(root.rglob("*")):
            if child.is_file() and "__pycache__" not in child.parts and child.suffix != ".pyc":
                found.append(child)
    return found


def scan_paths(
    paths: Sequence[Path],
    *,
    base_dir: Path | None = None,
    rules: Sequence[HygieneRule] | None = None,
    extra_denylist: Sequence[str] = (),
) -> list[HygieneViolation]:
    """Scan file names and UTF-8 text contents under `paths` for hygiene violations."""
    active_rules = list(rules) if rules is not None else load_workshop_rules(extra_denylist=extra_denylist)
    violations: list[HygieneViolation] = []
    for file_path in _iter_files(paths):
        rel_display = (
            file_path.relative_to(base_dir).as_posix()
            if base_dir is not None and file_path.is_relative_to(base_dir)
            else file_path.name
        )
        for rule in active_rules:
            m_name = rule.pattern.search(rel_display)
            if m_name is not None:
                violations.append(
                    HygieneViolation(
                        path=file_path,
                        location="filename",
                        label=rule.label,
                        matched=m_name.group(0),
                    )
                )

        text = file_path.read_text(encoding="utf-8", errors="replace")
        for lineno, line in enumerate(text.splitlines(), start=1):
            for rule in active_rules:
                m_body = rule.pattern.search(line)
                if m_body is not None:
                    violations.append(
                        HygieneViolation(
                            path=file_path,
                            location=f"line:{lineno}",
                            label=rule.label,
                            matched=m_body.group(0),
                        )
                    )
    return violations


def test_positive_controls_accept_legitimate_workshop_references(tmp_path: Path) -> None:
    sample = tmp_path / "cos-doc.md"
    sample.write_text(
        "Author in coding-ritual under harness_lifecycle/beads/ and docs/workstreams/cos/.\n"
        "Operational home alias: <cos-home> and neutral home placeholder /home/<user>/repo.\n"
        "Check harness_lifecycle/registry/registry.py and .agents/skills/mvp-mode/.\n",
        encoding="utf-8",
    )
    violations = scan_paths([tmp_path], base_dir=tmp_path, extra_denylist=["private-ops-home"])
    assert violations == []


def test_negative_controls_reject_private_content_filename_and_machine_paths(tmp_path: Path) -> None:
    body_leak = tmp_path / "notes.md"
    body_leak.write_text("Migrating private-ops-home from stale config.\n", encoding="utf-8")

    name_leak = tmp_path / "private-ops-home-cutover.md"
    name_leak.write_text("Clean body text.\n", encoding="utf-8")

    unix_path_leak = tmp_path / "unix-path.md"
    planted_unix = "/" + "home" + "/alice/work/repo"
    unix_path_leak.write_text(f"Repo lives at {planted_unix}.\n", encoding="utf-8")

    mac_path_leak = tmp_path / "mac-path.md"
    planted_mac = "/" + "Users" + "/alice/work/repo"
    mac_path_leak.write_text(f"Repo lives at {planted_mac}.\n", encoding="utf-8")

    violations = scan_paths([tmp_path], base_dir=tmp_path, extra_denylist=["private-ops-home"])
    by_file = {(v.path.name, v.location) for v in violations}
    assert ("notes.md", "line:1") in by_file
    assert ("private-ops-home-cutover.md", "filename") in by_file
    assert ("unix-path.md", "line:1") in by_file
    assert ("mac-path.md", "line:1") in by_file


def test_negative_control_loads_denylist_from_env_file(tmp_path: Path) -> None:
    denylist = tmp_path / "deny.txt"
    denylist.write_text("# private tokens\nsecret-alpha\n", encoding="utf-8")
    target = tmp_path / "doc.md"
    target.write_text("Mentions SECRET-ALPHA in prose.\n", encoding="utf-8")

    rules = load_workshop_rules(denylist_path=denylist)
    violations = scan_paths([target], base_dir=tmp_path, rules=rules)
    assert len(violations) == 1
    assert violations[0].label == "private denylist"


def test_explicit_denylist_missing_or_unreadable_fails_closed(
    tmp_path: Path, monkeypatch: object
) -> None:
    import pytest

    missing = tmp_path / "does-not-exist.txt"
    with pytest.raises(FileNotFoundError):
        load_workshop_rules(denylist_path=missing)

    as_dir = tmp_path / "a-dir"
    as_dir.mkdir()
    with pytest.raises(ValueError, match="not a regular file"):
        load_workshop_rules(denylist_path=as_dir)

    assert hasattr(monkeypatch, "setenv")
    monkeypatch.setenv("COS_PRIVATE_DENYLIST_FILE", str(missing))
    with pytest.raises(FileNotFoundError):
        load_workshop_rules()

    unreadable = tmp_path / "unreadable.txt"
    unreadable.write_text("secret-token\n", encoding="utf-8")
    unreadable.chmod(0o000)
    try:
        if os.geteuid() != 0:
            with pytest.raises(PermissionError):
                load_workshop_rules(denylist_path=unreadable)
    finally:
        unreadable.chmod(0o600)


def test_publish_scrub_workshop_subset_excludes_source_repo_labels() -> None:
    rules = _load_publish_scrub_workshop_rules()
    labels = {r.label for r in rules}
    assert labels <= WORKSHOP_SCRUB_LABELS
    assert "source-harness repo name" not in labels
    assert "source-harness path" not in labels
    assert len(rules) >= 2


def test_cos_owned_workshop_paths_are_clean() -> None:
    existing = [p for p in COS_OWNED_PATHS if p.exists()]
    assert existing, "expected COS-owned workshop paths to exist"
    violations = scan_paths(existing, base_dir=REPO_ROOT)
    assert violations == [], f"workshop hygiene violations found: {violations}"
