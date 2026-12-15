"""Status and shared traits (stages-design Stage 4, §Shared traits;
Acceptance 1, 11, 12, 22)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
import yaml

from curation.registry import cli, reports, status
from curation.scan import catalog as scan
from curation.scan.models import Catalog
from tests.curation.test_decisions import (
    NEW,
    ROUND,
    SHA,
    _decided,
    _fails,
    _first_round,
    _lists,
    _ok,
)
from tests.curation.test_registry import (
    _PLACEMENT,
    LOGICAL,
    SUBJECT,
    _cap,
    _catalog,
    _ns,
    _ours_event,
    _write_round,
)
from tests.curation.test_reports import UPSTREAM, _cfg, _draft, _edit, _judge

OTHER = "skill:skills/other"
WHOLE = "skill:skills/whole"
EMPTY = "skill:skills/empty"


def _caps(tree_hash: str | None = f"T-{SHA}", tdd: bool = True) -> list[dict[str, Any]]:
    caps = [
        _cap("skill", "other", OTHER, "h"),
        _cap("skill", "whole", WHOLE, "h"),
        {**_cap("skill", "empty", EMPTY, "h"), "tree_hash": "T-e"},
        _cap("agent", "x", "agent:agents/x", "h"),
    ]
    if tdd:
        caps.append({**_cap("skill", "tdd", LOGICAL, "h"), "tree_hash": tree_hash})
    return caps


def _upstream(
    cfg: Any,
    accepted: str | None,
    proposed: str | None,
    removed: tuple[str, ...] = (),
    whole: bool = False,
) -> None:
    """The tdd entry (NEW changes seams and mocks), an empty analysis and,
    with `whole`, a proposed analysis of the whole-skill-deferred skill."""

    def analysis(sha: str, traits: list[str], extra: str = "") -> str:
        return (
            f'    "{sha}":\n      tree_hash: "T-{sha}"\n      placement: {_PLACEMENT}\n'
            f"      traits: [{', '.join(traits)}]\n{extra}"
        )

    out = f"refrepo:{LOGICAL}:\n"
    out += f"  accepted: {json.dumps(accepted)}\n  proposed: {json.dumps(proposed)}\n"
    out += "  analyses:\n" + analysis(SHA, UPSTREAM)
    if NEW in (accepted, proposed):
        extra = '      changed: {seams: "x", mocks: "x"}\n'
        if removed:
            extra += (
                "      removed: {" + ", ".join(f'{t}: "x"' for t in removed) + "}\n"
            )
        out += analysis(NEW, [t for t in UPSTREAM if t not in removed], extra)
    out += f'refrepo:{EMPTY}:\n  accepted: null\n  proposed: "e"\n  analyses:\n'
    out += analysis("e", [])
    if whole:
        out += f'refrepo:{WHOLE}:\n  accepted: null\n  proposed: "w"\n  analyses:\n'
        out += analysis("w", ["red-green"])
    (cfg.traits_dir / "refrepo.yaml").write_text(out, encoding="utf-8")


def _status(cfg: Any) -> dict[str, status.SkillStatus]:
    path = cfg.catalogs_dir / "refrepo.json"
    catalog = Catalog.from_dict(json.loads(path.read_text(encoding="utf-8")))
    ctx = reports.load_context(cfg)
    return {s.logical_id: s for s in status.skill_statuses(ctx, catalog)}


def _stages(cfg: Any) -> dict[str, str]:
    return {t.trait: t.stage for t in _status(cfg)[LOGICAL].traits}


def _provisions(cfg: Any) -> dict[str, str | None]:
    return {t.trait: t.provision for t in _status(cfg)[LOGICAL].traits}


def _status_out(cfg: Any, capsys: pytest.CaptureFixture[str], **kw: Any) -> str:
    args = {"harness": "refrepo", "skill": None, "traits": False} | kw
    assert cli.cmd_status(cfg, _ns(**args)) == 0
    return capsys.readouterr().out


def _whole_defer() -> dict[str, Any]:
    return {
        "type": "event",
        "id": f"{ROUND}:8",
        "date": "2026-10-20",
        "kind": "defer",
        "subject": f"refrepo:{WHOLE}",
        "why": "later",
        "evidence": ["x:1"],
        "revisit_when": "when analysed",
        "source": {"repo": "refrepo", "logical_id": WHOLE},
    }


# --- Acceptance 1: pin moves, tree hashes ------------------------------------------


def test_stage_follows_tree_hash_not_pin(tmp_path: Path) -> None:
    cfg = _cfg(tmp_path)
    harness = tmp_path / "upstream"
    folder = harness / "skills" / "engineering" / "tdd"
    folder.mkdir(parents=True)
    (folder / "SKILL.md").write_text("---\nname: tdd\n---\n# tdd\n", encoding="utf-8")

    def rescan(pin: str) -> str:
        cat = scan.scan_repo(harness, "refrepo", source="x", source_commit=pin)
        path = cfg.catalogs_dir / "refrepo.json"
        path.write_text(json.dumps(cat.to_dict()), encoding="utf-8")
        found = cat.by_logical_id()[LOGICAL].tree_hash
        assert found is not None
        return found

    tree = rescan("pin1")
    path = cfg.traits_dir / "refrepo.yaml"
    path.write_text(path.read_text().replace(f"T-{SHA}", tree), encoding="utf-8")
    assert _status(cfg)[LOGICAL].stage == "analysed"
    (folder / "SKILL.md").chmod(0o755)  # an executable bit only
    assert rescan("pin2") == tree
    assert _status(cfg)[LOGICAL].stage == "analysed"
    (folder / "SKILL.md").write_text("---\nname: tdd\n---\n# changed\n")
    assert rescan("pin3") != tree
    assert _status(cfg)[LOGICAL].stage == "needs re-analysis"
    assert set(_stages(cfg).values()) == {"needs re-analysis"}


# --- Acceptance 11: every stage and provision ---------------------------------------


def test_status_stages_and_provisions(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    cfg, key = _decided(tmp_path)
    first = _first_round(key)
    _write_round(cfg, ROUND, *first, _whole_defer(), trait_level=True)
    _catalog(cfg, "refrepo", _caps())
    _upstream(cfg, SHA, None)
    got = _status(cfg)
    assert got[LOGICAL].stage == "decided"
    assert {t.trait: (t.stage, t.ruling, t.provision) for t in got[LOGICAL].traits} == {
        "red-green": ("decided", "adopt", "delivered"),
        "seams": ("decided", "adopt", "delivered"),
        "mocks": ("decided", "defer", None),
        "agents-rule": ("decided", "adopt", "delivered"),
        "style-rule": ("decided", "defer", None),
        "novel": ("decided", "adopt", "pending"),
    }
    assert got[OTHER].stage == "not analysed"
    assert got[WHOLE].stage == "decided (whole skill)"
    assert got[EMPTY].stage == "analysed, no traits"
    out = _status_out(cfg, capsys, traits=True)
    assert "agent:agents/x  not reviewed" in out and "novel" in out
    _upstream(cfg, SHA, None, whole=True)
    assert _status(cfg)[WHOLE].stage == "decided (whole skill) + analysed"

    # Provision: withdrawn, target dropped, target retired without replacement.
    withdraw = _ours_event(
        f"{ROUND}:9", "update", "tdd", withdraws=[f"{SUBJECT}#red-green"]
    )
    _write_round(cfg, ROUND, *first, withdraw, trait_level=True)
    _lists(cfg, "traits: [red-green, seams]", "traits: [red-green]")
    assert _provisions(cfg) == {
        "red-green": "withdrawn",
        "seams": "no longer provided",
        "mocks": None,
        "agents-rule": "delivered",
        "style-rule": None,
        "novel": "pending",
    }
    _lists(cfg, "traits: [red-green]", "traits: [red-green, seams]")
    retire = _ours_event(f"{ROUND}:9", "retire", "tdd")
    _write_round(cfg, ROUND, *first, retire, trait_level=True)
    assert _provisions(cfg)["seams"] == "no longer provided"
    _write_round(cfg, ROUND, *first, trait_level=True)

    # A newer analysis: the old tree hash needs re-analysis; once current, an
    # untouched ruling carries and a changed deferred trait is `analysed`.
    _upstream(cfg, SHA, NEW)
    assert set(_stages(cfg).values()) == {"needs re-analysis"}
    _catalog(cfg, "refrepo", _caps(f"T-{NEW}"))
    assert _stages(cfg) == {
        "red-green": "decided",
        "seams": "analysed",
        "mocks": "analysed",
        "agents-rule": "decided",
        "style-rule": "decided",
        "novel": "decided",
    }
    assert _status(cfg)[LOGICAL].stage == "analysed"

    draft = _draft(cfg)
    assert {_stages(cfg)[t] for t in ("seams", "mocks")} == {"in review"}
    _edit(draft, _judge)
    assert reports.seal(cfg, draft) == []
    assert {_stages(cfg)[t] for t in ("seams", "mocks")} == {"reported"}
    _draft(cfg, report_path=Path("registry/reviews/second.yaml"))
    assert _stages(cfg)["seams"] == "reported"  # a draft never displaces it
    _lists(cfg, "traits: [red-green, seams]", "traits: [red-green]")
    assert _stages(cfg)["seams"] == "needs re-comparison"
    # review 2 #12: the skill shows its least advanced trait by progress rank;
    # seams (needs re-comparison) is behind mocks (reported).
    assert _status(cfg)[LOGICAL].stage == "needs re-comparison"
    _lists(cfg, "traits: [red-green]", "traits: [red-green, seams]")

    _upstream(cfg, SHA, NEW, removed=("novel",))
    novel = next(t for t in _status(cfg)[LOGICAL].traits if t.trait == "novel")
    assert (novel.stage, novel.ruling, novel.provision) == (
        "removed upstream",
        "adopt",
        "pending",
    )
    _catalog(cfg, "refrepo", _caps(tdd=False))
    assert _status(cfg)[LOGICAL].stage == "removed upstream"


def test_variant_with_two_candidates_is_one_row(tmp_path: Path) -> None:
    cfg = _cfg(tmp_path)
    defs = yaml.safe_load(cfg.trait_definitions_path.read_text())
    defs["mocks-loose"] = dict(defs["mocks-strict"], definition="Looser.")
    cfg.trait_definitions_path.write_text(yaml.safe_dump(defs))
    _lists(cfg, "mocks-strict]", "mocks-strict, mocks-loose]")
    path = _draft(cfg, "debug")
    row = yaml.safe_load(path.read_text())["skills"][LOGICAL]["traits"]["mocks"]
    assert (row["fact"], row["candidates"]) == (
        "variant",
        ["mocks-loose", "mocks-strict"],
    )
    _edit(path, _judge)  # selects one `via`
    assert reports.seal(cfg, path) == []
    mocks = [t for t in _status(cfg)[LOGICAL].traits if t.trait == "mocks"]
    assert [t.stage for t in mocks] == ["reported"]


# --- Acceptance 12: shared traits ---------------------------------------------------


def _sharing(cfg: Any, **entries: list[str]) -> None:
    body = {
        tid: {"skills": skills, "why": "One format.", "reviewed": "2026-10-30"}
        for tid, skills in entries.items()
    }
    cfg.trait_sharing_path.write_text(yaml.safe_dump(body), encoding="utf-8")


def test_shared_traits(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    cfg = _cfg(tmp_path)  # tdd and debug both list red-green and seams
    assert cli.cmd_check(cfg, _ns()) == 0
    err = capsys.readouterr().err
    assert "shared trait 'seams' (debug, tdd) has no trait-sharing.yaml entry" in err
    assert "overlap" not in err
    _sharing(cfg, seams=["tdd", "debug"])
    _ok(cfg, capsys)
    md = cfg.traits_md_path.read_text()
    assert "| `seams` | debug, tdd | One format. |" in md
    assert "| `red-green` | debug, tdd | not yet justified |" in md
    _sharing(cfg, seams=["tdd"])
    _fails(cfg, capsys, "trait-sharing.yaml: seams: skills ['tdd'] are not its")
    _sharing(cfg, seams=["tdd", "debug"], mocks=["debug"])
    _fails(cfg, capsys, "trait-sharing.yaml: mocks: not a shared trait")
    # doc:AGENTS.md counts as a holder
    _sharing(cfg, seams=["tdd", "debug"])
    _lists(cfg, "traits: [red-green, seams]", "traits: [red-green, seams, agents-rule]")
    assert cli.cmd_build(cfg, _ns()) == 0
    assert cli.cmd_check(cfg, _ns()) == 0
    assert "'agents-rule' (doc:AGENTS.md, tdd) has no" in capsys.readouterr().err


def test_overlap_view(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """Exact shares, a cross-unit `distinct_from` neighbour (mocks-strict names
    mocks) and a `.repo-context` co-holder; info only, never a check warning."""
    cfg = _cfg(tmp_path)
    _lists(cfg, "traits: [red-green, seams]", "traits: [red-green, seams, mocks]")
    _lists(cfg, "traits: [style-rule]", "traits: [style-rule, seams]")
    assert cli.cmd_build(cfg, _ns()) == 0
    capsys.readouterr()
    args = cli.build_parser().parse_args(["overlap", "tdd"])
    assert args.func(cfg, args) == 0
    out = capsys.readouterr().out
    assert "  red-green: debug  [no trait-sharing.yaml entry]\n" in out
    assert "  seams: debug, doc:.repo-context/style.md  [no trait-sharing" in out
    assert "  mocks ~ mocks-strict: debug\n" in out
    assert "### .repo-context co-holders: 1\n  seams: doc:.repo-context/style.md" in out
    with pytest.raises(SystemExit, match="no unit 'nope'"):
        cli.cmd_overlap(cfg, _ns(unit="nope"))
    assert cli.cmd_check(cfg, _ns()) == 0
    assert "mocks-strict" not in capsys.readouterr().err
    # tdd holding both linked traits still shows the cross-unit neighbour and
    # its .repo-context co-holder; a link held only within tdd stays out.
    _lists(
        cfg,
        "traits: [red-green, seams, mocks]",
        "traits: [red-green, seams, mocks, mocks-strict]",
    )
    _lists(
        cfg, "traits: [style-rule, seams]", "traits: [style-rule, seams, mocks-strict]"
    )
    assert args.func(cfg, args) == 0
    out = capsys.readouterr().out
    assert "  mocks ~ mocks-strict: debug, doc:.repo-context/style.md\n" in out
    assert "  mocks ~ mocks-strict: doc:.repo-context/style.md\n" in out
    assert "mocks-strict ~ mocks" not in out
