"""ADLC placement checks (cr-r2pa.3.40): every playbook has a `skills.yaml`
entry, boundaries group by (sub-stage, kind) across domains, an `add` cites
its nearest alternative, and a playbook entry holds no `trigger`."""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest
import yaml

from curation.registry import cli, steps
from curation.registry.checks.ledger import add_alternative_errors
from curation.registry.checks.records import _check_boundaries
from curation.registry.models import Event, OwnerEntry, SkillEntry
from curation.registry.views.index import _unit_lines
from tests.curation.test_registry import _fails_with, _ns
from tests.curation.test_steps import FIX, FIX_PATH, _playbook_cfg


def test_every_playbook_file_has_an_entry_and_every_entry_a_file(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    cfg = _playbook_cfg(tmp_path)
    assert cli.cmd_check(cfg, _ns()) == 0
    skills_path = cfg.skills_path  # type: ignore[attr-defined]
    original = skills_path.read_text(encoding="utf-8")
    entries = yaml.safe_load(original)
    index = cfg.index_path.read_text(encoding="utf-8")  # type: ignore[attr-defined]
    assert "## Coverage gaps" in index and "- Verification: " in index  # GUIDE rule 8

    def write(changed: dict[str, object]) -> None:
        skills_path.write_text(yaml.safe_dump(changed, sort_keys=False))

    # No entry, even when the key is listed as a skill's alias (M1).
    without = {k: v for k, v in entries.items() if k != "playbook-fix"}
    without["mvp-mode"] = without["mvp-mode"] | {"aliases": ["playbook-fix"]}
    write(without)
    _fails_with(cfg, capsys, "playbook-fix: no skills.yaml entry for")
    # A retired entry while the file and its ledger events are live (M1).
    write(entries | {"playbook-fix": entries["playbook-fix"] | {"status": "retired"}})
    _fails_with(cfg, capsys, "playbook-fix: status retired, but")
    write(entries | {"playbook-gone": entries["playbook-ship"]})
    _fails_with(cfg, capsys, "skills.yaml: playbook-gone: no file")
    skills_path.write_text(original)
    # A skill folder may not take a placement key's reserved prefix (R2-1).
    collide = cfg.skills_dir / "playbook-ship"  # type: ignore[attr-defined]
    collide.mkdir()
    (collide / "SKILL.md").write_text("---\nname: x\n---\n", encoding="utf-8")
    _fails_with(cfg, capsys, ".claude/skills/playbook-ship: `playbook-` is reserved")
    shutil.rmtree(collide)
    # The placement key is never a skill name (M3); `overlap` accepts it (m1).
    assert cli.cmd_overlap(cfg, _ns(unit="playbook-fix")) == 0
    with pytest.raises(ValueError, match="placement key"):
        Event(
            type="event",
            id="r:1",
            date="2026-10-14",
            kind="update",
            subject="ours:playbook-fix",
            skill="playbook-fix",
            why="w",
        )


def _entry(domain: str, substage: str, boundary: str | None = None) -> SkillEntry:
    return SkillEntry(
        domain=domain,
        stage="Design",
        substage=substage,
        secondary=[],
        family=None,
        aliases=[],
        status="active",
        boundary=boundary,
    )


def test_boundaries_group_by_substage_and_kind_across_domains() -> None:
    errors = _check_boundaries(
        {
            "a": _entry("core", "Grounding"),
            "b": _entry("engineering", "Grounding", "B."),
            "principle-c": _entry("engineering", "Grounding"),
            "playbook-d": _entry("engineering", "Grounding"),
        }
    )
    assert errors == [
        "skills.yaml: a: shares Design · Grounding with skills b and has no boundary"
    ]


def test_entry_validates_domain_and_secondary_count() -> None:
    with pytest.raises(ValueError, match="unknown domain"):
        _entry("cor", "Grounding")
    with pytest.raises(ValueError, match="at most two secondary"):
        SkillEntry.model_validate(
            _entry("core", "Grounding").model_dump()
            | {"secondary": ["Research", "Review", "Testing"]}
        )


def test_an_add_cites_a_resolvable_alternative_outside_itself(tmp_path: Path) -> None:
    cfg = _playbook_cfg(tmp_path)

    def add(date: str, *evidence: str) -> Event:
        return Event(
            type="event",
            id="r:1",
            date=date,
            kind="add",
            subject=f"doc:{FIX_PATH}",
            skill=f"doc:{FIX_PATH}",
            why="w",
            evidence=list(evidence),
            target_tree_hash="h",
        )

    ship = ".claude/skills/mvp-mode/playbooks/ship.md"
    # Before the cutoff, in any ISO form, an add is not held to the rule (M5).
    for early in ("2026-12-10", "20261210", "2026-W50-4"):
        assert add_alternative_errors(cfg, [add(early)]) == [], early
    assert add_alternative_errors(cfg, [add("2026-12-11", f"{ship}:1")]) == []
    # The skills tree's other spelling and `./` resolve to the unit itself (M4).
    real = cfg.repo_root / ".agents" / "skills"  # type: ignore[attr-defined]
    real.parent.mkdir()
    real.symlink_to(cfg.skills_dir)  # type: ignore[attr-defined]
    alias = FIX_PATH.replace(".claude/skills", ".agents/skills")
    binary = cfg.repo_root / "blob.bin"  # type: ignore[attr-defined]
    binary.write_bytes(b"\xff\xfe\n")
    for bad in (
        f"{FIX_PATH}:1",
        f"{alias}:1",
        f"./{FIX_PATH}:1",
        f"{FIX_PATH[:-3]}/notes.md:1",
        f"{ship}:999",
        "missing.md:1",
        ship,
        "blob.bin:1",
    ):
        assert add_alternative_errors(cfg, [add("2026-12-11", bad)]), bad
    # A non-text, null-byte or overlong candidate is only non-qualifying; a
    # later one still counts and nothing raises (R2-3).
    for junk in ("blob.bin:1", "bad\x00.md:1", f"{ship}:{'9' * 4500}"):
        assert add_alternative_errors(cfg, [add("2026-12-11", junk, f"{ship}:1")]) == []
    # A skill whose SKILL.md is a symlink out of its folder still owns it (R2-2).
    shared = cfg.repo_root / "shared.md"  # type: ignore[attr-defined]
    shared.write_text("slicing\n", encoding="utf-8")
    folder = cfg.skills_dir / "slicing"  # type: ignore[attr-defined]
    folder.mkdir()
    (folder / "SKILL.md").symlink_to(shared)
    own = add("2026-12-11", ".claude/skills/slicing/SKILL.md:1")
    own = own.model_copy(update={"subject": "ours:slicing", "skill": "slicing"})
    assert add_alternative_errors(cfg, [own])


def test_a_playbook_entry_holds_no_trigger() -> None:
    raw = yaml.safe_load(FIX.split("---\n")[1]) | {"trigger": "Fix it."}
    with pytest.raises(ValueError, match="Extra inputs are not permitted"):
        steps.parse_playbook("fix", FIX_PATH, raw)
    # An entry read at a revision from before cr-r2pa.3.40 still parses.
    assert steps.parse_playbook("fix", FIX_PATH, raw, historical=True).steps


def test_owner_paths_are_repository_files() -> None:
    for bad in ("", " ", ".", "./", "/etc/hosts", "a/.."):
        with pytest.raises(ValueError, match="repository-relative"):
            OwnerEntry(domain="core", stage="X", substage="Governance", paths=[bad])


def test_index_shortens_only_skill_descriptions() -> None:
    long = "Use for a thing; " + "word " * 60
    entry = _entry("core", "Grounding", "B.")
    skill = _unit_lines("skill-a", entry, long, {})[0]
    book = _unit_lines("playbook-a", entry, long, {})[0]
    assert skill.endswith("Use for a thing.") and book.endswith(long)
