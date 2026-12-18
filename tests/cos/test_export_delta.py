"""Tests for the deterministic post-review `.beads/issues.jsonl` bookkeeping delta verifier (C1.2)."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

import pytest

from cos.export_delta import (
    ApprovedBookkeepingExpectation,
    ExportDeltaError,
    verify_git_post_review_export_delta,
    verify_post_review_export_delta,
)
from cos.review_actor import ReviewVerdictRecord
from tests.cos.probes.conftest import init_git_repo, make_sanitized_env, run


def _to_jsonl(rows: list[dict[str, object]]) -> str:
    return "\n".join(json.dumps(r, sort_keys=True) for r in rows) + "\n"


def _sample_verdict() -> ReviewVerdictRecord:
    return ReviewVerdictRecord(
        review_bead_id="app-1.1",
        reviewed_bead_id="app-1",
        reviewer_actor="reviewer:astra",
        brief_digest="sha256:brief",
        candidate_tree="tree-abc",
        verdict_pass=True,
        verdict_key="0123456789abcdef",
        verdict_comment="Review verdict: PASS | key=0123456789abcdef | tree=tree-abc | model=gpt-6.3-astra (openai) | clean",
        close_reason="PASS [0123456789abcdef]: clean",
        recorded_at=datetime(2026, 12, 18, 16, 0, tzinfo=UTC),
    )


def test_accepts_exact_verdict_and_rejects_contradictory_reopen_timestamp_and_null_field() -> None:
    verdict = _sample_verdict()
    exp = ApprovedBookkeepingExpectation.from_verdict_record(
        verdict, expected_mirror_refs={"app-2": "gh-42"}
    )
    before: list[dict[str, object]] = [
        {
            "id": "app-1",
            "title": "Fix parser",
            "status": "review",
            "updated_at": "2026-12-18T10:00:00Z",
            "comments": [],
            "comment_count": 0,
        },
        {
            "id": "app-1.1",
            "title": "Review parser",
            "status": "in_progress",
            "assignee": "reviewer:astra",
            "updated_at": "2026-12-18T10:00:00Z",
        },
        {
            "id": "app-2",
            "title": "Mirror item",
            "status": "open",
            "updated_at": "2026-12-18T10:00:00Z",
        },
    ]
    after: list[dict[str, object]] = [
        {
            "id": "app-1",
            "title": "Fix parser",
            "status": "review",
            "updated_at": "2026-12-18T10:05:00Z",
            "comments": [{"author": "reviewer:astra", "text": verdict.verdict_comment}],
            "comment_count": 1,
        },
        {
            "id": "app-1.1",
            "title": "Review parser",
            "status": "closed",
            "assignee": "reviewer:astra",
            "close_reason": verdict.close_reason,
            "closed_at": "2026-12-18T10:05:00Z",
            "updated_at": "2026-12-18T10:05:00Z",
        },
        {
            "id": "app-2",
            "title": "Mirror item",
            "status": "open",
            "external_ref": "gh-42",
            "updated_at": "2026-12-18T10:05:00Z",
        },
    ]
    assert verify_post_review_export_delta(
        changed_paths=[".beads/issues.jsonl"],
        before_jsonl=_to_jsonl(before),
        after_jsonl=_to_jsonl(after),
        expectation=exp,
    ) == ["app-1", "app-1.1", "app-2"]

    # C12-5: Contradictory FAIL comment containing "PASS" substring rejected!
    contradictory = json.loads(json.dumps(after))
    contradictory[0]["comments"] = [{"author": "reviewer:astra", "text": "FAIL | tree=wrong | do not PASS"}]
    with pytest.raises(ExportDeltaError, match="does not exactly match"):
        verify_post_review_export_delta(
            changed_paths=[".beads/issues.jsonl"],
            before_jsonl=_to_jsonl(before),
            after_jsonl=_to_jsonl(contradictory),
            expectation=exp,
        )

    # C12-5: Adding unauthorized null-valued field rejected!
    null_field = json.loads(json.dumps(after))
    null_field[0]["sneaky_null"] = None
    with pytest.raises(ExportDeltaError, match="unauthorized field edit"):
        verify_post_review_export_delta(
            changed_paths=[".beads/issues.jsonl"],
            before_jsonl=_to_jsonl(before),
            after_jsonl=_to_jsonl(null_field),
            expectation=exp,
        )

    # C12-5: Timestamp-only / started_at-only edits rejected!
    ts_only = json.loads(json.dumps(before))
    ts_only[0]["updated_at"] = "2026-12-18T11:00:00Z"
    with pytest.raises(ExportDeltaError, match="metadata-only"):
        verify_post_review_export_delta(
            changed_paths=[".beads/issues.jsonl"],
            before_jsonl=_to_jsonl(before),
            after_jsonl=_to_jsonl(ts_only),
            expectation=exp,
        )

    # C12-5: Comment-only (incomplete) verdict export rejected!
    comment_only = json.loads(json.dumps(before))
    comment_only[0] = after[0]
    with pytest.raises(ExportDeltaError, match="incomplete verdict export"):
        verify_post_review_export_delta(
            changed_paths=[".beads/issues.jsonl"],
            before_jsonl=_to_jsonl(before),
            after_jsonl=_to_jsonl(comment_only),
            expectation=exp,
        )

    # C12-5: Empty changed_paths rejected when transition is expected!
    with pytest.raises(ExportDeltaError, match="absent"):
        verify_post_review_export_delta(
            changed_paths=[],
            before_jsonl=_to_jsonl(before),
            after_jsonl=_to_jsonl(before),
            expectation=exp,
        )

    # C12-5: Partial mirror update (1 of 2 expected mirror refs) rejected!
    two_mirror_exp = ApprovedBookkeepingExpectation(
        expected_mirror_refs={"app-2": "gh-42", "app-3": "gh-43"}
    )
    two_mirror_before = before + [{"id": "app-3", "title": "Mirror 2", "status": "open"}]
    one_mirror_after = json.loads(json.dumps(two_mirror_before))
    one_mirror_after[2]["external_ref"] = "gh-42"
    with pytest.raises(ExportDeltaError, match="incomplete mirror export"):
        verify_post_review_export_delta(
            changed_paths=[".beads/issues.jsonl"],
            before_jsonl=_to_jsonl(two_mirror_before),
            after_jsonl=_to_jsonl(one_mirror_after),
            expectation=two_mirror_exp,
        )

    # C12-5: Reopening an already-closed review bead rejected!
    closed_before = json.loads(json.dumps(after))
    reopened_after = json.loads(json.dumps(after))
    reopened_after[1]["status"] = "in_progress"
    with pytest.raises(ExportDeltaError, match="already closed"):
        verify_post_review_export_delta(
            changed_paths=[".beads/issues.jsonl"],
            before_jsonl=_to_jsonl(closed_before),
            after_jsonl=_to_jsonl(reopened_after),
            expectation=exp,
        )


def test_git_export_delta_catches_staged_code_even_when_working_tree_matches_head(tmp_path: Path) -> None:
    """Regression for BLOCKER C12-4: unreviewed staged app.py with reverted working tree MUST fail."""
    fake_home = tmp_path / "home"
    fake_home.mkdir()
    env = make_sanitized_env(fake_home)
    repo = tmp_path / "repo"
    init_git_repo(repo, env)
    (repo / "app.py").write_text("v = 1\n", encoding="utf-8")
    (repo / ".beads").mkdir()
    jsonl = repo / ".beads" / "issues.jsonl"
    jsonl.write_text(
        _to_jsonl([{"id": "app-1", "title": "Bug", "status": "review", "comments": [], "comment_count": 0}]),
        encoding="utf-8",
    )
    run(["git", "add", "app.py", ".beads/issues.jsonl"], cwd=repo, env=env)
    run(["git", "commit", "-q", "-m", "reviewed snapshot"], cwd=repo, env=env)

    # Stage an unreviewed change to app.py, then revert working tree so `git diff HEAD` looks empty!
    (repo / "app.py").write_text("v = 999  # unreviewed staged payload\n", encoding="utf-8")
    run(["git", "add", "app.py"], cwd=repo, env=env)
    (repo / "app.py").write_text("v = 1\n", encoding="utf-8")

    exp = ApprovedBookkeepingExpectation.from_verdict_record(_sample_verdict())
    with pytest.raises(ExportDeltaError, match="non-bookkeeping paths"):
        verify_git_post_review_export_delta(repo, reviewed_ref="HEAD", expectation=exp, env=env)
