"""Tests for `registry.py hash`."""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path

import pytest

from curation.registry.cli import build_parser, cmd_hash
from curation.registry.config import RegistryConfig


def _run(cfg: RegistryConfig, *argv: str) -> int:
    ns: argparse.Namespace = build_parser().parse_args(["hash", *argv])
    return cmd_hash(cfg, ns)


def _independent_framed_sha256(name: str, raw: bytes) -> str:
    """Independent SHA-256 of one framed file (`name\\0len\\0bytes`) without
    importing production hashing helpers."""
    h = hashlib.sha256()
    h.update(name.encode("utf-8") + b"\0" + str(len(raw)).encode("ascii") + b"\0" + raw)
    return h.hexdigest()


def _make_cfg(repo: Path) -> RegistryConfig:
    reg = repo / "harness_lifecycle/registry"
    return RegistryConfig(
        repo_root=repo,
        registry_dir=reg,
        ledger_dir=reg / "ledger",
        manifest_path=reg / "ledger/MANIFEST.json",
        skill_records_dir=reg / "skill-records",
        references_dir=reg / "references",
        index_path=reg / "INDEX.md",
        trait_definitions_path=reg / "trait-definitions.yaml",
        traits_dir=reg / "traits",
        skills_path=reg / "skills.yaml",
        traits_md_path=reg / "TRAITS.md",
        catalogs_dir=repo / "harness_lifecycle/catalogs",
        skills_dir=repo / ".claude/skills",
        our_harness_root=repo / ".claude",
        codex_root=repo / ".codex",
    )


def _seed_fixture_repo(tmp_path: Path) -> tuple[Path, RegistryConfig, dict[str, str]]:
    repo = tmp_path / "repo"
    (repo / ".claude/skills/demo").mkdir(parents=True)
    demo_bytes = b"---\nname: demo\ndescription: Demo.\n---\nBody\n"
    (repo / ".claude/skills/demo/SKILL.md").write_bytes(demo_bytes)

    (repo / ".claude/skills/mvp-mode/principles").mkdir(parents=True)
    (repo / ".claude/skills/mvp-mode/SKILL.md").write_bytes(
        b"---\nname: mvp-mode\ndescription: Router.\n---\n"
    )
    princ_bytes = b"# Keep it crisp\n"
    (repo / ".claude/skills/mvp-mode/principles/keep-it-crisp.md").write_bytes(
        princ_bytes
    )

    agents_bytes = b"# Agents\n"
    (repo / "AGENTS.md").write_bytes(agents_bytes)
    (repo / ".repo-context").mkdir(parents=True)
    style_bytes = b"# Style\n"
    (repo / ".repo-context/coding-style.md").write_bytes(style_bytes)

    (repo / "harness_lifecycle/registry/traits").mkdir(parents=True)

    expected = {
        "ours:demo": _independent_framed_sha256("SKILL.md", demo_bytes),
        "ours:principle-keep-it-crisp": _independent_framed_sha256(
            "keep-it-crisp.md", princ_bytes
        ),
        "doc:AGENTS.md": _independent_framed_sha256("AGENTS.md", agents_bytes),
        "doc:.repo-context/coding-style.md": _independent_framed_sha256(
            ".repo-context/coding-style.md", style_bytes
        ),
    }
    return repo, _make_cfg(repo), expected


def test_hash_named_skill_principle_and_docs_independent_digests(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _, cfg, expected = _seed_fixture_repo(tmp_path)
    rc = _run(
        cfg,
        "demo",
        "ours:principle-keep-it-crisp",
        "doc:AGENTS.md",
        "AGENTS.md",
        ".repo-context/coding-style.md",
        "doc:.repo-context/coding-style.md",
    )
    assert rc == 0
    lines = capsys.readouterr().out.strip().splitlines()
    assert lines == [
        f"ours:demo: {expected['ours:demo']}",
        f"ours:principle-keep-it-crisp: {expected['ours:principle-keep-it-crisp']}",
        f"doc:AGENTS.md: {expected['doc:AGENTS.md']}",
        f"doc:AGENTS.md: {expected['doc:AGENTS.md']}",
        f"doc:.repo-context/coding-style.md: {expected['doc:.repo-context/coding-style.md']}",
        f"doc:.repo-context/coding-style.md: {expected['doc:.repo-context/coding-style.md']}",
    ]


def test_hash_unknown_missing_and_playbook_units_exit_nonzero(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _, cfg, _ = _seed_fixture_repo(tmp_path)
    rc = _run(
        cfg,
        "demo",
        "nonexistent-skill-xyz",
        "doc:.repo-context/missing.md",
        "doc:.claude/skills/mvp-mode/playbooks/bug-fix.md",
        "doc:README.md",
    )
    assert rc == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "nonexistent-skill-xyz: unknown skill or principle" in captured.err
    assert "doc:.repo-context/missing.md: no such file" in captured.err
    assert "playbooks have no traits/ours.yaml tree_hash" in captured.err
    assert "doc:README.md: doc: key must be AGENTS.md" in captured.err


def test_hash_no_args_reports_stale_and_all_current(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    repo, cfg, expected = _seed_fixture_repo(tmp_path)
    ours_yaml = repo / "harness_lifecycle/registry/traits/ours.yaml"
    ours_yaml.write_text(
        'ours:demo:\n  tree_hash: "0"\n  traits: []\n'
        'ours:principle-keep-it-crisp:\n  tree_hash: "0"\n  traits: []\n'
        'doc:AGENTS.md:\n  tree_hash: "0"\n  traits: []\n'
        f'doc:.repo-context/coding-style.md:\n  tree_hash: "{expected["doc:.repo-context/coding-style.md"]}"\n  traits: []\n',
        encoding="utf-8",
    )
    rc = _run(cfg)
    assert rc == 0
    lines = capsys.readouterr().out.strip().splitlines()
    assert lines == [
        f"ours:demo: {expected['ours:demo']}",
        f"ours:principle-keep-it-crisp: {expected['ours:principle-keep-it-crisp']}",
        f"doc:AGENTS.md: {expected['doc:AGENTS.md']}",
    ]

    ours_yaml.write_text(
        f'ours:demo:\n  tree_hash: "{expected["ours:demo"]}"\n  traits: []\n'
        f'ours:principle-keep-it-crisp:\n  tree_hash: "{expected["ours:principle-keep-it-crisp"]}"\n  traits: []\n'
        f'doc:AGENTS.md:\n  tree_hash: "{expected["doc:AGENTS.md"]}"\n  traits: []\n'
        f'doc:.repo-context/coding-style.md:\n  tree_hash: "{expected["doc:.repo-context/coding-style.md"]}"\n  traits: []\n',
        encoding="utf-8",
    )
    rc2 = _run(cfg)
    assert rc2 == 0
    assert "all tree_hash entries" in capsys.readouterr().out


@pytest.mark.parametrize(
    ("extra_yaml", "expected_err"),
    [
        ('doc:README.md:\n  tree_hash: "0"\n  traits: []\n', "invalid doc: key"),
        (
            'doc:.repo-context/gone.md:\n  tree_hash: "0"\n  traits: []\n',
            "no such file",
        ),
        ('ours:ghost-skill:\n  tree_hash: "0"\n  traits: []\n', "unresolved skill"),
    ],
)
def test_hash_no_args_fails_on_invalid_missing_or_unresolved_entries(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    extra_yaml: str,
    expected_err: str,
) -> None:
    repo, cfg, expected = _seed_fixture_repo(tmp_path)
    ours_yaml = repo / "harness_lifecycle/registry/traits/ours.yaml"
    # Mix valid, stale, and broken entries to confirm broken entries always exit 1.
    ours_yaml.write_text(
        f'ours:demo:\n  tree_hash: "{expected["ours:demo"]}"\n  traits: []\n'
        'doc:AGENTS.md:\n  tree_hash: "0"\n  traits: []\n' + extra_yaml,
        encoding="utf-8",
    )
    rc = _run(cfg)
    assert rc == 1
    captured = capsys.readouterr()
    assert "all tree_hash entries" not in captured.out
    assert expected_err in captured.err
