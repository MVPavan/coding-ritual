"""Checks for COS two-profile distribution in mvp-harness (`mvp-plugin` + `mvp-cos`)."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MKT = ROOT / "mvp-harness"


def test_marketplace_manifests_register_mvp_plugin_and_mvp_cos_without_mvp_minimal() -> None:
    claude_mkt = json.loads((MKT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    codex_mkt = json.loads((MKT / ".agents" / "plugins" / "marketplace.json").read_text(encoding="utf-8"))

    claude_names = {p["name"] for p in claude_mkt["plugins"]}
    codex_names = {p["name"] for p in codex_mkt["plugins"]}

    assert {"mvp-plugin", "mvp-cos"}.issubset(claude_names)
    assert {"mvp-plugin", "mvp-cos"}.issubset(codex_names)
    # mvp-minimal stays untouched on its separate track; no 5th project-lead profile!
    assert "mvp-minimal" not in claude_names
    assert "mvp-project-lead" not in claude_names
    assert "mvp-project-lead" not in codex_names


def test_mvp_cos_ships_outside_agents_skills_and_mvp_plugin_excludes_cos_procedures() -> None:
    cos_plugin = MKT / "plugins" / "mvp-cos"
    mvp_plugin = MKT / "plugins" / "mvp-plugin"

    assert (cos_plugin / "template" / "cos-manifest.txt").is_file()
    assert (cos_plugin / "template" / "cos" / "profile" / "index.md").is_file()
    # Zero COS procedures inside mvp-cos/.agents/skills or mvp-plugin/template/agents/skills
    assert not list((cos_plugin / "template").rglob("*skills*"))
    assert not (mvp_plugin / "template" / "agents" / "skills" / "mvp-cos").exists()
    # Lead assignment mode & worker brief v1 synced into mvp-plugin!
    assert (mvp_plugin / "template" / "agents" / "skills" / "mvp-mode" / "references" / "lead-assignment-mode.md").is_file()
    assert (mvp_plugin / "template" / "agents" / "skills" / "delegation" / "references" / "worker-brief-v1.md").is_file()


def test_published_mvp_cos_runtime_guards_both_neutral_and_legacy_workshop_identities(tmp_path: Path) -> None:
    import subprocess
    import sys

    cos_tpl = MKT / "plugins" / "mvp-cos" / "template"
    effects_text = (cos_tpl / "cos" / "effects.py").read_text(encoding="utf-8")
    assert "coding-ritual" not in effects_text.lower()

    # Run an isolated Python process importing ONLY from the published template
    code = r"""
import sys
from datetime import datetime, timezone
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import cos.contracts as c
import cos.effects as e

assert Path(e.__file__).resolve().is_relative_to(Path(sys.argv[1]).resolve() / "cos")
now = datetime(2026, 12, 18, 12, 0, tzinfo=timezone.utc)
scope = Path(sys.argv[2]) / "repo"
outside = Path(sys.argv[2]) / "state"
scope.mkdir(exist_ok=True)
outside.mkdir(exist_ok=True)

for ref in ("harness-workshop", "coding-ritual", "Coding-Ritual"):
    brief = c.BriefV1(
        request_id="req-1",
        task_id="t-1",
        bead_id="sa-1",
        revision=1,
        attempt_id="a-1",
        return_to="cos-main",
        sender_id="cos-main",
        role=c.RoleKind.project_lead,
        purpose="self-mod test",
        attendance=c.AttendanceMode.attended,
        enrollment_ref=ref,
        branch="main",
        base_sha="a" * 40,
        inputs=(),
        policy_digest="sha256:pol",
        profile_digest="sha256:prof",
        contract_digest="sha256:cont",
        authorized_intent_or_ref="fix-1",
        intent_digest="sha256:intent",
        cos_spec="docs/specs/2026-12-18-cos-architecture.md",
        criteria=(c.CriterionSpec(id="c1", outcome="ok", proof_id="p1"),),
        grants=(),
        roster_ref=".delegation/roster.toml",
        proofs=(
            c.ProofSpec(
                id="p1",
                cwd=".",
                argv_or_inspection=("pytest", "-q"),
                expected_signal="0 failed",
                negative_control="fails before fix",
            ),
        ),
        deadline=now,
    )
    try:
        e.enforce_self_modification_guard(
            brief,
            approved_control_versions={"ctrl-v1"},
            candidate_write_scopes=(scope,),
            grant_store_path=outside / "grants.json",
            evidence_store_path=outside / "evidence.json",
        )
    except e.SelfModificationGuardError:
        pass
    else:
        raise AssertionError(f"expected SelfModificationGuardError for {ref!r}")
"""
    proc = subprocess.run(
        [sys.executable, "-I", "-B", "-c", code, str(cos_tpl), str(tmp_path)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, f"isolated published runtime check failed:\n{proc.stdout}\n{proc.stderr}"
