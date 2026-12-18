"""Tests for the mvp-cos external 1-line `when` index generator and profile layout (C1.3)."""

from __future__ import annotations

from pathlib import Path

import pytest

from cos.index_gen import (
    DEFAULT_PROFILE_DIR,
    IndexErrorViolation,
    check_index,
    collect_procedures,
    main,
    render_index,
    write_index,
)
from tests.cos.test_public_hygiene import scan_paths

REPO_ROOT = Path(__file__).resolve().parents[2]


def test_cos_profile_lives_outside_agents_skills_and_index_is_current() -> None:
    agents_skills = (REPO_ROOT / ".agents" / "skills").resolve()
    profile_resolved = DEFAULT_PROFILE_DIR.resolve()
    assert not str(profile_resolved).startswith(str(agents_skills))
    assert (profile_resolved / "AGENTS.md").is_file()
    assert (profile_resolved / "templates" / "worker-brief-v1.md").is_file()
    assert check_index(profile_resolved) is True
    assert main(["--profile-dir", str(profile_resolved), "--check"]) == 0
    entries = collect_procedures(profile_resolved)
    assert len(entries) >= 5
    for entry in entries:
        assert "\n" not in entry.when
        assert entry.rel_path.startswith("procedures/")


def test_index_generator_detects_drift_and_missing_when(tmp_path: Path) -> None:
    prof = tmp_path / "profile"
    procs = prof / "procedures"
    procs.mkdir(parents=True)
    (procs / "alpha.md").write_text("# Alpha\n\nwhen: alpha condition occurs.\n", encoding="utf-8")

    assert check_index(prof) is False
    assert main(["--profile-dir", str(prof), "--check"]) == 1

    write_index(prof)
    assert check_index(prof) is True
    assert "`procedures/alpha.md`: alpha condition occurs." in render_index(prof)

    # CRLF line endings must be rejected by strict byte equality
    idx = prof / "index.md"
    idx.write_bytes(idx.read_bytes().replace(b"\n", b"\r\n"))
    assert check_index(prof) is False
    write_index(prof)
    assert check_index(prof) is True

    # Missing `when:` fails loudly
    (procs / "broken.md").write_text("# Broken\n\nNo trigger here.\n", encoding="utf-8")
    with pytest.raises(IndexErrorViolation, match="missing a `when:"):
        collect_procedures(prof)


def test_profile_and_lead_references_pass_public_hygiene() -> None:
    targets = [
        REPO_ROOT / "cos",
        REPO_ROOT / ".agents" / "skills" / "mvp-mode" / "references" / "lead-assignment-mode.md",
        REPO_ROOT / ".agents" / "skills" / "delegation" / "references" / "worker-brief-v1.md",
    ]
    assert scan_paths(targets, base_dir=REPO_ROOT) == []


def test_worker_brief_template_header_matches_self_mod_guard_exactly() -> None:
    """Regression for C11-9/C1.3: instantiating worker-brief-v1.md header matches canonical validator."""
    from cos.effects import format_worker_role_precedence_header

    template_text = (DEFAULT_PROFILE_DIR / "templates" / "worker-brief-v1.md").read_text(encoding="utf-8")
    header_line = next(ln for ln in template_text.splitlines() if ln.startswith("> ROLE PRECEDENCE HEADER"))
    rendered = (
        header_line.lstrip("> ")
        .replace("{{role}}", "implementer")
        .replace("{{task_id}}", "t-1")
        .replace("{{attempt_id}}", "a-1")
        .replace("{{revision}}", "2")
    )
    assert rendered == format_worker_role_precedence_header(
        role="implementer", task_id="t-1", attempt_id="a-1", revision=2
    )
