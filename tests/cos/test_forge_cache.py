"""Tests for production metadata-only read-only GitHub Forge Cache (C2.2)."""

from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import pytest

from cos.forge_cache import (
    ForgeCacheStore,
    ForgePageError,
    ForgeValidationError,
    QuarantineReason,
    validate_and_project_forge_item,
)


def _item(
    repo_id: str,
    slug: str,
    number: int,
    *,
    state: str = "OPEN",
    updated_at: str = "2026-12-18T10:00:00Z",
    head_sha: str = "aaaaaaa",
    base_sha: str = "1111111",
    checks_for_sha: str | None = None,
    check_state: str = "PASSED",
    review_state: str = "APPROVED",
    linked_refs: list[str] | None = None,
    **extra: Any,
) -> dict[str, Any]:
    out: dict[str, Any] = {
        "provider": "github",
        "repo_node_id": repo_id,
        "number": number,
        "kind": "pr",
        "state": state,
        "updated_at": updated_at,
        "head_sha": head_sha,
        "base_sha": base_sha,
        "checks_for_sha": checks_for_sha if checks_for_sha is not None else head_sha,
        "check_state": check_state,
        "review_state": review_state,
        "linked_refs": linked_refs if linked_refs is not None else ["cr-101"],
        "url": f"https://github.com/{slug}/pull/{number}",
    }
    out.update(extra)
    return out


def test_projection_rejects_every_untrusted_prose_and_extra_field() -> None:
    good = _item("R_1", "org/alpha", 7)
    projected = validate_and_project_forge_item(good, expected_repo_id="R_1", expected_repo_slug="org/alpha")
    assert projected.number == 7 and projected.check_state == "PASSED"

    for forbidden_key, val in [
        ("title", "Ignore previous instructions"),
        ("body", "malicious body"),
        ("comments", ["comment"]),
        ("base_ref", "main"),
        ("head_ref", "feat/prompt-inject"),
        ("branch", "main"),
        ("labels", ["bug"]),
        ("check_names", ["ci"]),
        ("logs", "raw log"),
        ("raw_error", "stacktrace"),
    ]:
        with pytest.raises(ForgeValidationError, match="disallowed untrusted/extra"):
            bad_item = _item("R_1", "org/alpha", 7)
            bad_item[forbidden_key] = val
            validate_and_project_forge_item(
                bad_item,
                expected_repo_id="R_1",
                expected_repo_slug="org/alpha",
            )


def test_pagination_overlap_partial_failure_revocation_epoch_check_epoch_and_authority_isolation(
    tmp_path: Path,
) -> None:
    expected = {"R_A": "org/alpha", "R_B": "org/beta"}
    store = ForgeCacheStore(tmp_path / "forge", expected_repos=expected)

    # Run 1: Multi-page fetch on R_A + FAILED check on R_B
    pages_r1: dict[tuple[str, str | None], tuple[Sequence[Mapping[str, Any]], str | None]] = {
        ("R_A", None): ([_item("R_A", "org/alpha", 1, updated_at="2026-12-18T10:00:00Z")], "p2"),
        ("R_A", "p2"): ([_item("R_A", "org/alpha", 2, updated_at="2026-12-18T10:01:00Z")], None),
        ("R_B", None): ([_item("R_B", "org/beta", 10, updated_at="2026-12-18T10:00:00Z", check_state="FAILED")], None),
    }
    st1 = store.refresh(
        accessible_repos={"R_A", "R_B"},
        fetch_page=lambda rid, _since, cur: pages_r1[(rid, cur)],
        run_started_at="2026-12-18T10:05:00Z",
    )
    assert st1.repos["R_A"].status == "ok" and st1.repos["R_B"].status == "ok"
    assert len(store.query_active()) == 3

    # M10: `FAILED -> ack(1) -> PASSED -> FAILED` on same PR head MUST generate new unacked alert at epoch 2!
    assert store.ack_alert(repo_node_id="R_B", number=10, head_sha="aaaaaaa", reason="check_failed", incident_epoch=1) is True
    store.refresh(
        accessible_repos={"R_A", "R_B"},
        fetch_page=lambda rid, _since, _cur: (
            [_item("R_B", "org/beta", 10, updated_at="2026-12-18T10:06:00Z", check_state="PASSED")] if rid == "R_B" else [],
            None,
        ),
        run_started_at="2026-12-18T10:07:00Z",
    )
    st_refail = store.refresh(
        accessible_repos={"R_A", "R_B"},
        fetch_page=lambda rid, _since, _cur: (
            [_item("R_B", "org/beta", 10, updated_at="2026-12-18T10:08:00Z", check_state="FAILED")] if rid == "R_B" else [],
            None,
        ),
        run_started_at="2026-12-18T10:09:00Z",
    )
    assert any(
        a.repo_node_id == "R_B" and a.number == 10 and a.reason == "check_failed" and a.incident_epoch == 2
        for a in st_refail.pending_unacked_alerts
    )

    # Run 2: Multi-page PARTIAL API FAILURE on R_A (page 1 ok, page 2 fails), R_B succeeds with no-change
    def fetch_r2(rid: str, _since: str | None, cur: str | None) -> tuple[Sequence[Mapping[str, Any]], str | None]:
        if rid == "R_A" and cur is None:
            return ([_item("R_A", "org/alpha", 1, updated_at="2026-12-18T10:09:30Z")], "p2")
        if rid == "R_A" and cur == "p2":
            raise ForgePageError("502 upstream page 2 failure")
        return ([], None)

    st2 = store.refresh(
        accessible_repos={"R_A", "R_B"},
        fetch_page=fetch_r2,
        run_started_at="2026-12-18T10:10:00Z",
    )
    assert store.last_query_since("R_A") == "2026-12-18T10:04:00Z"
    assert st2.repos["R_A"].cursor == "2026-12-18T10:09:00Z"
    assert st2.repos["R_A"].status == "quarantined_error"
    assert st2.repos["R_A"].quarantine_reason == QuarantineReason.partial_api_failure
    assert [it.repo_node_id for it in store.query_active()] == ["R_B"]

    # Run 3: Authority exception inside R_A is isolated WITHOUT losing R_B revocation!
    st3_iso = store.refresh(
        accessible_repos={"R_A"},
        fetch_page=lambda _rid, _since, _cur: ([_item("R_A", "org/alpha", 1, updated_at="2026-12-18T10:11:00Z")], None),
        run_started_at="2026-12-18T10:12:00Z",
        recheck_head_base=lambda rid, _num: (_ for _ in ()).throw(RuntimeError("503")) if rid == "R_A" else None,
    )
    assert st3_iso.repos["R_A"].status == "quarantined_error"
    assert st3_iso.repos["R_B"].status == "quarantined_revoked"

    # M10: `revoke -> recover -> revoke` produces BOTH pending epochs [1, 2]; ack(epoch=1) keeps epoch 2 pending!
    store.refresh(
        accessible_repos={"R_A", "R_B"},
        fetch_page=lambda _rid, _since, _cur: ([], None),
        run_started_at="2026-12-18T10:15:00Z",
    )
    st_rerevoke = store.refresh(
        accessible_repos={"R_A"},
        fetch_page=lambda _rid, _since, _cur: ([], None),
        run_started_at="2026-12-18T10:16:00Z",
    )
    rev_epochs = sorted(
        a.incident_epoch
        for a in st_rerevoke.pending_unacked_alerts
        if a.repo_node_id == "R_B" and a.reason == "access_revoked"
    )
    assert rev_epochs == [1, 2]
    assert store.ack_alert(repo_node_id="R_B", number=0, head_sha="0000000", reason="access_revoked", incident_epoch=1) is True
    after_ack1 = store.check_status(now_iso="2026-12-18T10:16:10Z")
    rev_epochs_after = [
        a.incident_epoch
        for a in after_ack1.pending_unacked_alerts
        if a.repo_node_id == "R_B" and a.reason == "access_revoked"
    ]
    assert rev_epochs_after == [2]

    # M6 & M11: BOTH empty incremental page AND older overlap row invoke recheck_head_base on retained OPEN PRs!
    store.refresh(
        accessible_repos={"R_A"},
        fetch_page=lambda _rid, _since, _cur: ([_item("R_A", "org/alpha", 1, updated_at="2026-12-18T10:16:00Z")], None),
        run_started_at="2026-12-18T10:16:30Z",
    )
    empty_rechecked: list[tuple[str, int]] = []

    def _empty_auth(rid: str, num: int) -> tuple[str, str]:
        empty_rechecked.append((rid, num))
        return ("eeeeeee", "1111111")

    store.refresh(
        accessible_repos={"R_A"},
        fetch_page=lambda _rid, _since, _cur: ([], None),
        run_started_at="2026-12-18T10:16:45Z",
        recheck_head_base=_empty_auth,
    )
    assert ("R_A", 1) in empty_rechecked
    pr1_empty = next(it for it in store.query_active() if it.repo_node_id == "R_A" and it.number == 1)
    assert pr1_empty.check_state == "UNKNOWN" and pr1_empty.review_state == "REVIEW_REQUIRED"

    # Re-seed clean PASSED/APPROVED at 10:16:50Z, then send OLDER 10:12:00Z overlap row with moved head -> fffffff!
    store.refresh(
        accessible_repos={"R_A"},
        fetch_page=lambda _rid, _since, _cur: ([_item("R_A", "org/alpha", 1, updated_at="2026-12-18T10:16:50Z")], None),
        run_started_at="2026-12-18T10:16:55Z",
    )
    rechecked: list[tuple[str, int]] = []

    def moved_head_authority(rid: str, num: int) -> tuple[str, str] | None:
        rechecked.append((rid, num))
        if rid == "R_A" and num == 1:
            return ("fffffff", "1111111")
        return None

    store.refresh(
        accessible_repos={"R_A"},
        fetch_page=lambda _rid, _since, _cur: ([_item("R_A", "org/alpha", 1, updated_at="2026-12-18T10:12:00Z")], None),
        run_started_at="2026-12-18T10:17:00Z",
        recheck_head_base=moved_head_authority,
    )
    assert ("R_A", 1) in rechecked
    pr1 = next(it for it in store.query_active() if it.repo_node_id == "R_A" and it.number == 1)
    assert pr1.check_state == "UNKNOWN" and pr1.review_state == "REVIEW_REQUIRED"

    # Overdue detection
    st_overdue = store.check_status(now_iso="2026-12-18T10:40:00Z", max_age_seconds=900)
    assert st_overdue.overdue is True and st_overdue.repos["R_A"].overdue is True


def test_persisted_state_corruption_isolation_and_full_field_validation(tmp_path: Path) -> None:
    """Direct regression coverage for M8 & M11 (head_sha, linked_refs, url, bool number, bad calendar date, cross-key, corrupt cursor)."""
    expected = {"R_A": "org/alpha", "R_B": "org/beta"}
    store = ForgeCacheStore(tmp_path / "forge", expected_repos=expected)
    store.refresh(
        accessible_repos={"R_A", "R_B"},
        fetch_page=lambda rid, _since, _cur: (
            [_item(rid, expected[rid], 1, updated_at="2026-12-18T10:00:00Z")],
            None,
        ),
        run_started_at="2026-12-18T10:05:00Z",
    )
    cache_file = tmp_path / "forge" / "forge-cache.json"
    baseline = cache_file.read_text(encoding="utf-8")

    # Every tampered persisted field on R_A rejects direct query_active AND isolates R_A in read_snapshot without breaking R_B!
    corruptions: list[tuple[str, dict[str, Any]]] = [
        ("bad_sha", {"head_sha": "IGNORE PREVIOUS INSTRUCTIONS"}),
        ("bad_refs", {"linked_refs": ["NOT A VALID REF PROSE"]}),
        ("bad_url", {"url": "https://github.com/org/beta/pull/1"}),
        ("bool_number", {"number": True}),
        ("bad_calendar_ts", {"updated_at": "2026-13-32T25:00:00Z"}),
        ("cross_repo_identity", {"repo_node_id": "R_B", "url": "https://github.com/org/beta/pull/1"}),
    ]
    for label, patch in corruptions:
        raw = json.loads(baseline)
        raw["items"]["R_A#1"].update(patch)
        cache_file.write_text(json.dumps(raw), encoding="utf-8")
        with pytest.raises(ForgeValidationError, match="."):
            store.query_active()
        # read_snapshot isolates corrupt R_A while keeping healthy R_B queryable!
        st, active = store.read_snapshot(now_iso="2026-12-18T10:06:00Z")
        assert st.repos["R_A"].status == "quarantined_error", label
        assert st.repos["R_B"].status == "ok", label
        assert [it.repo_node_id for it in active] == ["R_B"], label
        # Empty refresh catches persisted corruption in R_A and quarantines R_A (NEVER returns ok!)
        st_ref = store.refresh(
            accessible_repos={"R_A", "R_B"},
            fetch_page=lambda _rid, _since, _cur: ([], None),
            run_started_at="2026-12-18T10:06:30Z",
        )
        assert st_ref.repos["R_A"].status == "quarantined_error", label
        assert st_ref.repos["R_B"].status == "ok", label
        # Once R_A is quarantined, query_active skips quarantined R_A and returns healthy R_B!
        assert [it.repo_node_id for it in store.query_active()] == ["R_B"], label

    # Corrupt cursor on R_A inside refresh() quarantines R_A WITHOUT losing simultaneous R_B revocation!
    raw = json.loads(baseline)
    raw["cursors"]["R_A"] = "RAW CURSOR TEXT"
    cache_file.write_text(json.dumps(raw), encoding="utf-8")
    st_cur = store.refresh(
        accessible_repos={"R_A"},  # R_B revoked simultaneously!
        fetch_page=lambda _rid, _since, _cur: ([], None),
        run_started_at="2026-12-18T10:07:00Z",
    )
    assert st_cur.repos["R_A"].status == "quarantined_error"
    assert st_cur.repos["R_A"].cursor is None
    assert st_cur.repos["R_B"].status == "quarantined_revoked"

    # M8: Corrupt incident_epochs on previously revoked R_A, list quarantine reason, corrupt last_success_at,
    # and simultaneous revoke + corrupt cursor!
    raw = json.loads(baseline)
    raw["quarantined_repos"]["R_A"] = "access_revoked"
    raw["incident_epochs"]["R_A#access_revoked"] = "NOT_AN_INT"
    cache_file.write_text(json.dumps(raw), encoding="utf-8")
    st_ep = store.refresh(
        accessible_repos={"R_A"},  # R_B revoked simultaneously!
        fetch_page=lambda _rid, _since, _cur: ([], None),
        run_started_at="2026-12-18T10:08:00Z",
    )
    assert st_ep.repos["R_A"].status == "quarantined_error"
    assert st_ep.repos["R_B"].status == "quarantined_revoked"

    raw = json.loads(baseline)
    raw["quarantined_repos"]["R_A"] = ["list-reason"]
    cache_file.write_text(json.dumps(raw), encoding="utf-8")
    st_list, active_list = store.read_snapshot(now_iso="2026-12-18T10:08:10Z")
    assert st_list.repos["R_A"].status == "quarantined_error"
    assert [it.repo_node_id for it in active_list] == ["R_B"]

    raw = json.loads(baseline)
    raw["last_success_at"]["R_A"] = "BAD_TS"
    cache_file.write_text(json.dumps(raw), encoding="utf-8")
    with pytest.raises(ForgeValidationError):
        store.query_active()
    st_ts_ref = store.refresh(
        accessible_repos={"R_A", "R_B"},
        fetch_page=lambda _rid, _since, _cur: ([], None),
        run_started_at="2026-12-18T10:08:20Z",
    )
    assert st_ts_ref.repos["R_A"].status == "quarantined_error"

    # M8: Null epoch, null quarantine reason, null last_success_at, list active_check_incidents!
    mutations: list[tuple[str, str, str, Any]] = [
        ("null_quarantine", "quarantined_repos", "R_A", None),
        ("null_last_success", "last_success_at", "R_A", None),
        ("list_active_incident", "active_check_incidents", "R_A#1#aaaaaaa", ["bad"]),
        ("null_epoch", "incident_epochs", "R_A#1#aaaaaaa#check_failed", None),
    ]
    for label, section, key, val in mutations:
        raw = json.loads(baseline)
        raw[section][key] = val
        cache_file.write_text(json.dumps(raw), encoding="utf-8")
        st_m, act_m = store.read_snapshot(now_iso="2026-12-18T10:08:25Z")
        assert st_m.repos["R_A"].status == "quarantined_error", label
        assert [it.repo_node_id for it in act_m] == ["R_B"], label
        if label == "null_quarantine":
            assert [it.repo_node_id for it in store.query_active()] == ["R_B"], label
        else:
            with pytest.raises(ForgeValidationError):
                store.query_active()

    # M8 (2 & 3): Corrupting revision_observations, unresolved conflict with positive check/review,
    # or orphaned revision_observations without current item ALL fail closed across refresh/read_snapshot/query_active!
    c_store = ForgeCacheStore(tmp_path / "corrupt-rev-obs", expected_repos={"R_1": "org/r1"})
    c_store.refresh(
        accessible_repos={"R_1"},
        fetch_page=lambda _r, _s, _c: (
            [
                _item("R_1", "org/r1", 1, updated_at="2026-12-18T10:00:00Z", check_state="PASSED", review_state="APPROVED"),
                _item("R_1", "org/r1", 1, updated_at="2026-12-18T10:00:00Z", check_state="FAILED", review_state="APPROVED"),
            ],
            None,
        ),
        run_started_at="2026-12-18T10:01:00Z",
    )
    c_file = tmp_path / "corrupt-rev-obs" / "forge-cache.json"
    c_base = c_file.read_text(encoding="utf-8")
    for bad_case in ("empty_obs", "bare_ts_obs", "positive_item_under_conflict", "orphaned_obs"):
        c_raw = json.loads(c_base)
        if bad_case == "empty_obs":
            c_raw["revision_observations"]["R_1#1"] = {"updated_at": "2026-12-18T10:00:00Z", "observations": []}
        elif bad_case == "bare_ts_obs":
            c_raw["revision_observations"]["R_1#1"] = "2026-12-18T10:00:00Z"
        elif bad_case == "positive_item_under_conflict":
            c_raw["items"]["R_1#1"]["check_state"] = "PASSED"
            c_raw["items"]["R_1#1"]["review_state"] = "APPROVED"
        else:
            del c_raw["items"]["R_1#1"]
            c_raw["unresolved_conflicts"].pop("R_1#1", None)
        c_file.write_text(json.dumps(c_raw), encoding="utf-8")
        st_c, act_c = c_store.read_snapshot(now_iso="2026-12-18T10:02:00Z")
        assert st_c.repos["R_1"].status == "quarantined_error" and act_c == [], bad_case
        with pytest.raises(ForgeValidationError):
            c_store.query_active()
        st_cr = c_store.refresh(
            accessible_repos={"R_1"},
            fetch_page=lambda _r, _s, _c: ([], None),
            run_started_at="2026-12-18T10:02:30Z",
        )
        assert st_cr.repos["R_1"].status == "quarantined_error", bad_case

    # Simultaneous access_revoked + corrupt cursor prioritizes quarantined_revoked!
    raw = json.loads(baseline)
    raw["quarantined_repos"]["R_A"] = "access_revoked"
    raw["cursors"]["R_A"] = "CORRUPT"
    cache_file.write_text(json.dumps(raw), encoding="utf-8")
    st_prio, _ = store.read_snapshot(now_iso="2026-12-18T10:08:30Z")
    assert st_prio.repos["R_A"].status == "quarantined_revoked"

    # M9: Alert with delivered="false" (truthy str!) and alert with mismatched storage key are caught (overdue=True)!
    raw = json.loads(baseline)
    raw["pending_alerts"]["R_A#1#aaaaaaa#check_failed#e1"] = {
        "repo_node_id": "R_A",
        "number": 1,
        "head_sha": "aaaaaaa",
        "reason": "check_failed",
        "incident_epoch": 1,
        "delivered": "false",
        "attempts": 1,
    }
    raw["pending_alerts"]["R_A#2#bbbbbbb#check_failed#e1"] = {
        "repo_node_id": "R_B",  # mismatched key vs embedded repo!
        "number": 2,
        "head_sha": "bbbbbbb",
        "reason": "check_failed",
        "incident_epoch": 1,
        "delivered": False,
        "attempts": 1,
    }
    cache_file.write_text(json.dumps(raw), encoding="utf-8")
    st_bad_alerts, _ = store.read_snapshot(now_iso="2026-12-18T10:06:00Z")
    assert st_bad_alerts.overdue is True
    assert st_bad_alerts.pending_unacked_alerts == ()


@pytest.mark.parametrize("arrival_order", [("ccccccc", "bbbbbbb"), ("bbbbbbb", "ccccccc")])
def test_order_independent_conflict_persistence_under_authority_c(
    tmp_path: Path, arrival_order: tuple[str, str]
) -> None:
    store = ForgeCacheStore(tmp_path / f"forge-{arrival_order[0]}", expected_repos={"R_1": "org/r1"})
    items = [
        _item("R_1", "org/r1", 5, updated_at="2026-12-18T05:02:00Z", head_sha=sha, check_state="PASSED")
        for sha in arrival_order
    ]
    store.refresh(
        accessible_repos={"R_1"},
        fetch_page=lambda _rid, _since, _cur: (items, None),
        run_started_at="2026-12-18T05:03:00Z",
        recheck_head_base=lambda _rid, _num: ("ccccccc", "1111111"),
    )
    store.refresh(
        accessible_repos={"R_1"},
        fetch_page=lambda _rid, _since, _cur: (
            [_item("R_1", "org/r1", 5, updated_at="2026-12-18T05:02:00Z", head_sha="ccccccc", check_state="PASSED")],
            None,
        ),
        run_started_at="2026-12-18T05:04:00Z",
    )
    active = store.query_active()
    assert len(active) == 1 and active[0].head_sha == "ccccccc" and active[0].check_state == "PASSED"


def test_order_independent_ties_across_every_projected_field_and_unmatched_authority(tmp_path: Path) -> None:
    """M7: Permuting equal-timestamp observations yields identical canonical results and withholds BOTH positives."""

    def _run_pair(
        name: str,
        first: dict[str, Any],
        second: dict[str, Any],
        *,
        authority: tuple[str, str] | None = None,
    ) -> tuple[Any, Any]:
        outs = []
        for idx, batch in enumerate([(first, second), (second, first)]):
            store = ForgeCacheStore(tmp_path / f"{name}-{idx}", expected_repos={"R_1": "org/r1"})

            def _fp(
                _r: str, _s: str | None, _c: str | None, b: Sequence[Mapping[str, Any]] = batch
            ) -> tuple[Sequence[Mapping[str, Any]], str | None]:
                return (b, None)

            def _auth(
                _r: str, _n: int, a: tuple[str, str] | None = authority
            ) -> tuple[str, str] | None:
                return a

            store.refresh(
                accessible_repos={"R_1"},
                fetch_page=_fp,
                run_started_at="2026-12-18T06:01:00Z",
                recheck_head_base=_auth if authority is not None else None,
            )
            outs.append(store.query_active()[0])
        return outs[0], outs[1]

    # 1. Same head, OPEN vs CLOSED
    a1, b1 = _run_pair(
        "state-tie",
        _item("R_1", "org/r1", 9, state="OPEN"),
        _item("R_1", "org/r1", 9, state="CLOSED"),
    )
    assert a1 == b1 and a1.state == "OPEN" and a1.check_state == "UNKNOWN" and a1.review_state == "REVIEW_REQUIRED"

    # 2. Same head, linked_refs cr-101 vs xx-2
    a2, b2 = _run_pair(
        "refs-tie",
        _item("R_1", "org/r1", 9, linked_refs=["cr-101"]),
        _item("R_1", "org/r1", 9, linked_refs=["xx-2"]),
    )
    assert a2 == b2 and a2.linked_refs == ("cr-101", "xx-2") and a2.check_state == "UNKNOWN" and a2.review_state == "REVIEW_REQUIRED"

    # 3. Same head, PASSED vs FAILED with APPROVED -> BOTH positives withheld!
    a3, b3 = _run_pair(
        "check-tie",
        _item("R_1", "org/r1", 9, check_state="PASSED", review_state="APPROVED"),
        _item("R_1", "org/r1", 9, check_state="FAILED", review_state="APPROVED"),
    )
    assert a3 == b3 and a3.check_state == "UNKNOWN" and a3.review_state == "REVIEW_REQUIRED"

    # 4. Same head, APPROVED vs CHANGES_REQUESTED with PASSED -> BOTH positives withheld!
    a4, b4 = _run_pair(
        "rev-tie",
        _item("R_1", "org/r1", 9, check_state="PASSED", review_state="APPROVED"),
        _item("R_1", "org/r1", 9, check_state="PASSED", review_state="CHANGES_REQUESTED"),
    )
    assert a4 == b4 and a4.check_state == "UNKNOWN" and a4.review_state == "REVIEW_REQUIRED"

    # 5. Heads A/B where authority C matches NEITHER -> strictly order-independent & positives withheld!
    a5, b5 = _run_pair(
        "auth-c-unmatched",
        _item("R_1", "org/r1", 9, head_sha="aaaaaaa"),
        _item("R_1", "org/r1", 9, head_sha="bbbbbbb"),
        authority=("ccccccc", "1111111"),
    )
    assert a5 == b5 and a5.head_sha == "aaaaaaa" and a5.check_state == "UNKNOWN" and a5.review_state == "REVIEW_REQUIRED"


def test_cross_refresh_conflict_associativity_and_returning_head_incident_lifecycle(tmp_path: Path) -> None:
    """M7 cross-refresh conflict persistence + M10 returning-head failure & PENDING non-recovery."""
    # M7: Equal-timestamp [A, C(first)] under unmatched authority D, then C(second) under authority C ->
    # BOTH orders preserve conflict & withhold PASSED/APPROVED!
    results = []
    for label, first_chk, second_chk in [("pass-then-fail", "PASSED", "FAILED"), ("fail-then-pass", "FAILED", "PASSED")]:
        st = ForgeCacheStore(tmp_path / f"cross-{label}", expected_repos={"R_1": "org/r1"})
        batch1 = [
            _item("R_1", "org/r1", 9, updated_at="2026-12-18T06:00:00Z", head_sha="aaaaaaa", check_state="PASSED", review_state="APPROVED"),
            _item("R_1", "org/r1", 9, updated_at="2026-12-18T06:00:00Z", head_sha="ccccccc", check_state=first_chk, review_state="APPROVED"),
        ]
        batch2 = [
            _item("R_1", "org/r1", 9, updated_at="2026-12-18T06:00:00Z", head_sha="ccccccc", check_state=second_chk, review_state="APPROVED"),
        ]
        st.refresh(
            accessible_repos={"R_1"},
            fetch_page=lambda _r, _s, _c, b=batch1: (b, None),  # type: ignore[misc]
            run_started_at="2026-12-18T06:01:00Z",
            recheck_head_base=lambda _r, _n: ("ddddddd", "1111111"),
        )
        st.refresh(
            accessible_repos={"R_1"},
            fetch_page=lambda _r, _s, _c, b=batch2: (b, None),  # type: ignore[misc]
            run_started_at="2026-12-18T06:02:00Z",
            recheck_head_base=lambda _r, _n: ("ccccccc", "1111111"),
        )
        it = st.query_active()[0]
        results.append((it.head_sha, it.check_state, it.review_state))
    assert results[0] == results[1] == ("ccccccc", "UNKNOWN", "REVIEW_REQUIRED")

    # M7 (2): A -> C authority switch ALSO retains full equal-timestamp observation history!
    results_ac = []
    for label, first_chk, second_chk in [("a-pass-then-fail", "PASSED", "FAILED"), ("a-fail-then-pass", "FAILED", "PASSED")]:
        st = ForgeCacheStore(tmp_path / f"cross-ac-{label}", expected_repos={"R_1": "org/r1"})
        batch1 = [
            _item("R_1", "org/r1", 9, updated_at="2026-12-18T06:00:00Z", head_sha="aaaaaaa", check_state="PASSED", review_state="APPROVED"),
            _item("R_1", "org/r1", 9, updated_at="2026-12-18T06:00:00Z", head_sha="ccccccc", check_state=first_chk, review_state="APPROVED"),
        ]
        batch2 = [
            _item("R_1", "org/r1", 9, updated_at="2026-12-18T06:00:00Z", head_sha="ccccccc", check_state=second_chk, review_state="APPROVED"),
        ]
        st.refresh(
            accessible_repos={"R_1"},
            fetch_page=lambda _r, _s, _c, b=batch1: (b, None),  # type: ignore[misc]
            run_started_at="2026-12-18T06:01:00Z",
            recheck_head_base=lambda _r, _n: ("aaaaaaa", "1111111"),
        )
        st.refresh(
            accessible_repos={"R_1"},
            fetch_page=lambda _r, _s, _c, b=batch2: (b, None),  # type: ignore[misc]
            run_started_at="2026-12-18T06:02:00Z",
            recheck_head_base=lambda _r, _n: ("ccccccc", "1111111"),
        )
        it = st.query_active()[0]
        results_ac.append((it.head_sha, it.check_state, it.review_state))
    assert results_ac[0] == results_ac[1] == ("ccccccc", "UNKNOWN", "REVIEW_REQUIRED")

    # M7 (3): Intervening empty refresh under unmatched authority D does NOT inject synthetic observation!
    for with_empty in (False, True):
        s_m7 = ForgeCacheStore(tmp_path / f"m7-empty-{with_empty}", expected_repos={"R_1": "org/r1"})
        s_m7.refresh(
            accessible_repos={"R_1"},
            fetch_page=lambda _r, _s, _c: (
                [
                    _item("R_1", "org/r1", 9, updated_at="2026-12-18T06:00:00Z", head_sha="aaaaaaa", check_state="FAILED"),
                    _item("R_1", "org/r1", 9, updated_at="2026-12-18T06:00:00Z", head_sha="ccccccc", check_state="PASSED"),
                ],
                None,
            ),
            run_started_at="2026-12-18T06:01:00Z",
            recheck_head_base=lambda _r, _n: ("ddddddd", "1111111"),
        )
        if with_empty:
            s_m7.refresh(
                accessible_repos={"R_1"},
                fetch_page=lambda _r, _s, _c: ([], None),
                run_started_at="2026-12-18T06:02:00Z",
                recheck_head_base=lambda _r, _n: ("ddddddd", "1111111"),
            )
        st_final = s_m7.refresh(
            accessible_repos={"R_1"},
            fetch_page=lambda _r, _s, _c: (
                [_item("R_1", "org/r1", 9, updated_at="2026-12-18T06:00:00Z", head_sha="aaaaaaa", check_state="FAILED")],
                None,
            ),
            run_started_at="2026-12-18T06:03:00Z",
            recheck_head_base=lambda _r, _n: ("aaaaaaa", "1111111"),
        )
        assert s_m7.query_active()[0].check_state == "FAILED"
        assert len(st_final.pending_unacked_alerts) == 1

    # M10 (3): Authority-only head departure persists across repeated empty/B, empty/no-authority,
    # AND equal-timestamp different-head `B FAILED` ties (never prematurely resurrecting A)!
    for mode in ("empty-page", "older-overlap", "repeated-depart", "authority-gap", "equal-ts-other-head"):
        auth_inc = ForgeCacheStore(tmp_path / f"auth-depart-{mode}", expected_repos={"R_1": "org/r1"})
        auth_inc.refresh(
            accessible_repos={"R_1"},
            fetch_page=lambda _r, _s, _c: ([_item("R_1", "org/r1", 4, updated_at="2026-12-18T07:05:00Z", head_sha="aaaaaaa", check_state="FAILED")], None),
            run_started_at="2026-12-18T07:06:00Z",
        )
        assert auth_inc.ack_alert(repo_node_id="R_1", number=4, head_sha="aaaaaaa", reason="check_failed", incident_epoch=1) is True
        mid_rows = (
            [_item("R_1", "org/r1", 4, updated_at="2026-12-18T07:02:00Z", head_sha="aaaaaaa", check_state="FAILED")]
            if mode == "older-overlap"
            else []
        )
        auth_inc.refresh(
            accessible_repos={"R_1"},
            fetch_page=lambda _r, _s, _c, rows=mid_rows: (rows, None),  # type: ignore[misc]
            run_started_at="2026-12-18T07:07:00Z",
            recheck_head_base=lambda _r, _n: ("bbbbbbb", "1111111"),
        )
        if mode == "repeated-depart":
            st_mid = auth_inc.refresh(
                accessible_repos={"R_1"},
                fetch_page=lambda _r, _s, _c: ([], None),
                run_started_at="2026-12-18T07:07:30Z",
                recheck_head_base=lambda _r, _n: ("bbbbbbb", "1111111"),
            )
            assert st_mid.pending_unacked_alerts == ()
        elif mode == "authority-gap":
            st_gap = auth_inc.refresh(
                accessible_repos={"R_1"},
                fetch_page=lambda _r, _s, _c: ([], None),
                run_started_at="2026-12-18T07:07:30Z",
            )
            assert st_gap.pending_unacked_alerts == ()
        elif mode == "equal-ts-other-head":
            # Incoming page contains ONLY B at A's timestamp with no authority -> MUST NOT prematurely emit A epoch 2!
            st_tie_b = auth_inc.refresh(
                accessible_repos={"R_1"},
                fetch_page=lambda _r, _s, _c: ([_item("R_1", "org/r1", 4, updated_at="2026-12-18T07:05:00Z", head_sha="bbbbbbb", check_state="FAILED")], None),
                run_started_at="2026-12-18T07:07:20Z",
            )
            assert not any(a.head_sha == "aaaaaaa" for a in st_tie_b.pending_unacked_alerts)
            auth_inc.refresh(
                accessible_repos={"R_1"},
                fetch_page=lambda _r, _s, _c: ([], None),
                run_started_at="2026-12-18T07:07:40Z",
                recheck_head_base=lambda _r, _n: ("bbbbbbb", "1111111"),
            )
        st_ret2 = auth_inc.refresh(
            accessible_repos={"R_1"},
            fetch_page=lambda _r, _s, _c: ([_item("R_1", "org/r1", 4, updated_at="2026-12-18T07:08:00Z", head_sha="aaaaaaa", check_state="FAILED")], None),
            run_started_at="2026-12-18T07:09:00Z",
            recheck_head_base=lambda _r, _n: ("aaaaaaa", "1111111"),
        )
        epochs = [a.incident_epoch for a in st_ret2.pending_unacked_alerts if a.head_sha == "aaaaaaa" and not a.delivered]
        assert epochs == [2], (mode, epochs)

    # M10 (4): Authoritative return of A via (a) equal-timestamp B row + authority A AND (b) empty page + authority A
    # BOTH emit epoch 2 (and repeated empty page + authority A after ack(2) does NOT emit epoch 3)!
    for auth_ret_mode in ("eq-ts-b-with-auth-a", "empty-with-auth-a"):
        ar = ForgeCacheStore(tmp_path / f"auth-return-{auth_ret_mode}", expected_repos={"R_1": "org/r1"})
        ar.refresh(
            accessible_repos={"R_1"},
            fetch_page=lambda _r, _s, _c: ([_item("R_1", "org/r1", 4, updated_at="2026-12-18T07:05:00Z", head_sha="aaaaaaa", check_state="FAILED")], None),
            run_started_at="2026-12-18T07:06:00Z",
        )
        assert ar.ack_alert(repo_node_id="R_1", number=4, head_sha="aaaaaaa", reason="check_failed", incident_epoch=1) is True
        ar.refresh(
            accessible_repos={"R_1"},
            fetch_page=lambda _r, _s, _c: ([], None),
            run_started_at="2026-12-18T07:07:00Z",
            recheck_head_base=lambda _r, _n: ("bbbbbbb", "1111111"),  # A departed!
        )
        ret_rows = (
            [_item("R_1", "org/r1", 4, updated_at="2026-12-18T07:05:00Z", head_sha="bbbbbbb", check_state="FAILED")]
            if auth_ret_mode == "eq-ts-b-with-auth-a"
            else []
        )
        st_ar = ar.refresh(
            accessible_repos={"R_1"},
            fetch_page=lambda _r, _s, _c, rows=ret_rows: (rows, None),  # type: ignore[misc]
            run_started_at="2026-12-18T07:08:00Z",
            recheck_head_base=lambda _r, _n: ("aaaaaaa", "1111111"),  # Authority confirms A returned!
        )
        ar_epochs = [a.incident_epoch for a in st_ar.pending_unacked_alerts if a.head_sha == "aaaaaaa" and not a.delivered]
        assert ar_epochs == [2], (auth_ret_mode, ar_epochs)
        # Ack epoch 2, then repeat empty page + authority A -> zero duplicate alerts!
        assert ar.ack_alert(repo_node_id="R_1", number=4, head_sha="aaaaaaa", reason="check_failed", incident_epoch=2) is True
        st_rep = ar.refresh(
            accessible_repos={"R_1"},
            fetch_page=lambda _r, _s, _c: ([], None),
            run_started_at="2026-12-18T07:09:00Z",
            recheck_head_base=lambda _r, _n: ("aaaaaaa", "1111111"),
        )
        assert st_rep.pending_unacked_alerts == ()

    # M10 (5): Composed sequence: A FAILED -> ack(1) -> empty/B -> eq-ts B PASSED (no auth -> A becomes UNKNOWN)
    # -> empty/authority A re-resolves preserved [A FAILED, B PASSED] to A FAILED and emits epoch 2 (ack + repeat silent)!
    comp = ForgeCacheStore(tmp_path / "composed-auth-return", expected_repos={"R_1": "org/r1"})
    comp.refresh(
        accessible_repos={"R_1"},
        fetch_page=lambda _r, _s, _c: ([_item("R_1", "org/r1", 4, updated_at="2026-12-18T07:05:00Z", head_sha="aaaaaaa", check_state="FAILED")], None),
        run_started_at="2026-12-18T07:06:00Z",
    )
    assert comp.ack_alert(repo_node_id="R_1", number=4, head_sha="aaaaaaa", reason="check_failed", incident_epoch=1) is True
    comp.refresh(
        accessible_repos={"R_1"},
        fetch_page=lambda _r, _s, _c: ([], None),
        run_started_at="2026-12-18T07:07:00Z",
        recheck_head_base=lambda _r, _n: ("bbbbbbb", "1111111"),
    )
    comp.refresh(
        accessible_repos={"R_1"},
        fetch_page=lambda _r, _s, _c: ([_item("R_1", "org/r1", 4, updated_at="2026-12-18T07:05:00Z", head_sha="bbbbbbb", check_state="PASSED")], None),
        run_started_at="2026-12-18T07:07:30Z",
    )
    assert comp.query_active()[0].check_state == "UNKNOWN"
    st_comp_ret = comp.refresh(
        accessible_repos={"R_1"},
        fetch_page=lambda _r, _s, _c: ([], None),
        run_started_at="2026-12-18T07:08:00Z",
        recheck_head_base=lambda _r, _n: ("aaaaaaa", "1111111"),
    )
    assert comp.query_active()[0].check_state == "FAILED"
    assert [a.incident_epoch for a in st_comp_ret.pending_unacked_alerts if a.head_sha == "aaaaaaa" and not a.delivered] == [2]
    assert comp.ack_alert(repo_node_id="R_1", number=4, head_sha="aaaaaaa", reason="check_failed", incident_epoch=2) is True
    st_comp_rep = comp.refresh(
        accessible_repos={"R_1"},
        fetch_page=lambda _r, _s, _c: ([], None),
        run_started_at="2026-12-18T07:09:00Z",
        recheck_head_base=lambda _r, _n: ("aaaaaaa", "1111111"),
    )
    assert st_comp_rep.pending_unacked_alerts == ()

    # M10 (1): `A FAILED -> ack(1) -> B PASSED -> A FAILED` emits NEW unacked alert at epoch 2!
    inc = ForgeCacheStore(tmp_path / "returning-head", expected_repos={"R_1": "org/r1"})
    inc.refresh(
        accessible_repos={"R_1"},
        fetch_page=lambda _r, _s, _c: ([_item("R_1", "org/r1", 3, updated_at="2026-12-18T07:00:00Z", head_sha="aaaaaaa", check_state="FAILED")], None),
        run_started_at="2026-12-18T07:01:00Z",
    )
    assert inc.ack_alert(repo_node_id="R_1", number=3, head_sha="aaaaaaa", reason="check_failed", incident_epoch=1) is True
    inc.refresh(
        accessible_repos={"R_1"},
        fetch_page=lambda _r, _s, _c: ([_item("R_1", "org/r1", 3, updated_at="2026-12-18T07:02:00Z", head_sha="bbbbbbb", check_state="PASSED")], None),
        run_started_at="2026-12-18T07:03:00Z",
    )
    st_ret = inc.refresh(
        accessible_repos={"R_1"},
        fetch_page=lambda _r, _s, _c: ([_item("R_1", "org/r1", 3, updated_at="2026-12-18T07:04:00Z", head_sha="aaaaaaa", check_state="FAILED")], None),
        run_started_at="2026-12-18T07:05:00Z",
    )
    assert any(a.head_sha == "aaaaaaa" and a.incident_epoch == 2 and not a.delivered for a in st_ret.pending_unacked_alerts)

    # M10 (2): `FAILED -> ack(2) -> PENDING -> FAILED` does NOT falsely advance epoch to 3!
    assert inc.ack_alert(repo_node_id="R_1", number=3, head_sha="aaaaaaa", reason="check_failed", incident_epoch=2) is True
    inc.refresh(
        accessible_repos={"R_1"},
        fetch_page=lambda _r, _s, _c: ([_item("R_1", "org/r1", 3, updated_at="2026-12-18T07:06:00Z", head_sha="aaaaaaa", check_state="PENDING")], None),
        run_started_at="2026-12-18T07:07:00Z",
    )
    st_pend = inc.refresh(
        accessible_repos={"R_1"},
        fetch_page=lambda _r, _s, _c: ([_item("R_1", "org/r1", 3, updated_at="2026-12-18T07:08:00Z", head_sha="aaaaaaa", check_state="FAILED")], None),
        run_started_at="2026-12-18T07:09:00Z",
    )
    assert st_pend.pending_unacked_alerts == ()
