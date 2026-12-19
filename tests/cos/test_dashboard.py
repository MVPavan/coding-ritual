"""Tests for the read-only COS HTML portfolio dashboard generator (`cos.dashboard`)."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

from cos.contracts import (
    AllowedRoute,
    EnrollmentV1,
    ForgeIdentity,
    FreshnessBudget,
    LeadBinding,
    TrackerIdentity,
)
from cos.dashboard import build_dashboard_from_cos_home, main, render_dashboard_html
from cos.forge_cache import ForgeItemV1
from cos.hub_query import HubProjectSummary
from cos.portfolio import PortfolioDigestV1, ProjectPortfolioEntry


def _sample_enrollment(key: str, node_id: str) -> EnrollmentV1:
    return EnrollmentV1(
        logical_key=key,
        environment="local",
        t3_project=f"proj-{key}",
        expected_root=f"/tmp/{key}",
        repo_identity=f"github.com/example/{key}",
        forge=ForgeIdentity(host="github.com", account="example", node_id=node_id),
        tracker=TrackerIdentity(store_id=f"store-{key}", authoritative_clone=f"/tmp/{key}"),
        binary_digest="a" * 64,
        policy_version="1.0",
        allowed_routes=(AllowedRoute.local_read, AllowedRoute.pinned_lead),
        writer_switch_enabled=False,
        lead_binding=LeadBinding(
            thread_id=f"thread-{key}",
            provider="antigravity",
            model="gemini-4-neon",
            profile_version="mvp-plugin-2.0.1",
            pinned=True,
        ),
        freshness_budget=FreshnessBudget(hub_max_age_seconds=900, forge_max_age_seconds=900),
    )


def test_render_dashboard_html_escapes_untrusted_text_and_respects_metadata_only() -> None:
    now = datetime(2026, 12, 19, 15, 0, tzinfo=UTC)
    alpha = _sample_enrollment("proj-alpha", "R_kgDOAlpha1")
    beta = _sample_enrollment("proj-beta", "R_kgDOBeta2")

    digest = PortfolioDigestV1(
        generated_at=now,
        hub_available=True,
        hub_generation=3,
        hub_last_attempt_ok=True,
        hub_expected_sources=("proj-alpha", "proj-beta"),
        hub_observed_sources=("proj-alpha", "proj-beta"),
        forge_overdue=True,
        projects={
            "proj-alpha": ProjectPortfolioEntry(
                project="proj-alpha",
                repo_node_id="R_kgDOAlpha1",
                hub_observed_at=now,
                hub_overdue=False,
                hub_summary=HubProjectSummary(
                    project="proj-alpha",
                    observed_at=now,
                    total_open=5,
                    ready_ids=("pa-1",),
                    backlog_ids=("pa-2",),
                    due_snooze_ids=("pa-3",),
                    dependency_blocked_ids=(),
                    stored_only_blocked_ids=(),
                    human_decision_ids=("pa-4",),
                    open_gate_ids=(),
                    squash_pair_primary_ids=(),
                    lease_unknown_or_expired_ids=("pa-5",),
                    cross_project_held_ids=(),
                ),
                forge_status="ok",
                forge_cursor="2026-12-19T14:30:00Z",
                forge_overdue=True,
                active_forge_items=(
                    ForgeItemV1(
                        provider="github",
                        repo_node_id="R_kgDOAlpha1",
                        number=42,
                        kind="pr",
                        state="OPEN",
                        updated_at="2026-12-19T14:25:00Z",
                        head_sha="1" * 40,
                        base_sha="2" * 40,
                        check_state="PASSED",
                        review_state="REVIEW_REQUIRED",
                        linked_refs=(),
                        url="https://github.com/example/proj-alpha/pull/42",
                    ),
                ),
            ),
            "proj-beta": ProjectPortfolioEntry(
                project="proj-beta",
                repo_node_id="R_kgDOBeta2",
                hub_observed_at=None,
                hub_overdue=True,
                hub_summary=None,
                forge_status="quarantined_error",
                forge_cursor=None,
                forge_overdue=True,
                active_forge_items=(),
            ),
        },
    )

    hub_rows = {
        "pa-1": {"title": "Implement parser", "priority": 1},
        "pa-4": {"title": '<script>alert("xss")</script> Decide API', "priority": 0},
        "pa-5": {"title": "Stale lease item", "priority": 2},
    }
    html_out = render_dashboard_html(
        digest,
        enrollments=(alpha, beta),
        hub_rows=hub_rows,
        waiting_t3_threads=({"project": "proj-alpha", "thread_id": "t-1", "title": "Waiting <b>now</b>"},),
    )

    assert "<!doctype html>" in html_out
    assert "<script>alert(" not in html_out
    assert "&lt;script&gt;alert(&quot;xss&quot;)&lt;/script&gt;" in html_out
    assert "Waiting &lt;b&gt;now&lt;/b&gt;" in html_out
    assert "Forge Cache overdue · metadata-only" in html_out
    assert "quarantined_error" in html_out
    assert "https://github.com/example/proj-alpha/pull/42" in html_out
    assert "2 bd human" not in html_out
    assert "1 bd human · 1 T3 paused" in html_out


def test_build_dashboard_from_cos_home_and_cli_degraded_state(tmp_path: Path) -> None:
    (tmp_path / "holds.json").write_text("[]\n", encoding="utf-8")
    (tmp_path / "enrollments.local.json").write_text(
        json.dumps({"schema_version": "1.0", "enrollments": []}) + "\n",
        encoding="utf-8",
    )
    html_out = build_dashboard_from_cos_home(
        tmp_path,
        now=datetime(2026, 12, 19, 15, 0, tzinfo=UTC),
    )
    assert "Hub gen 0" in html_out
    assert "No enrolled projects in this digest snapshot." in html_out

    # Corrupt holds.json must fail closed without crashing dashboard rendering
    (tmp_path / "holds.json").write_text("{}\n", encoding="utf-8")
    degraded = build_dashboard_from_cos_home(
        tmp_path,
        now=datetime(2026, 12, 19, 15, 0, tzinfo=UTC),
    )
    assert "Hub unavailable (fail-closed)" in degraded
    (tmp_path / "holds.json").write_text("[]\n", encoding="utf-8")

    rc = main(["--cos-home", str(tmp_path), "--out", "cos-dashboard.local.html"])
    assert rc == 0
    out_file = tmp_path / "cos-dashboard.local.html"
    assert out_file.is_file()
    assert "COS Portfolio Dashboard" in out_file.read_text(encoding="utf-8")
