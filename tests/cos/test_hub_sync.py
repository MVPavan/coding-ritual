"""Production Beads Hub (`cos/hub_sync.py`, `cos/hub_query.py`, `cos/dependencies.py`) suite (C2.1)."""

from __future__ import annotations

import concurrent.futures
import json
import subprocess
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest

from cos import hub_sync
from cos.binding import (
    LiveBeadState,
    PreDispatchRevalidationError,
    ProducerHoldRecord,
    revalidate_live_target_beads,
)
from cos.dependencies import ProducerHoldStore
from cos.hub_query import HubQueryError, query_hub
from cos.hub_sync import (
    HubCollisionError,
    HubSourceSpec,
    HubStoreSafetyError,
    HubSyncError,
    sync_hub,
)
from tests.cos.probes.conftest import (
    export_beads_rows,
    init_beads_repo,
    make_sanitized_env,
    run,
    source_fingerprint,
)


@pytest.mark.bd
def test_hub_sync_parity_invariance_anomalies_holds_and_fault_recovery(tmp_path: Path) -> None:
    now_base = datetime.now(UTC).replace(microsecond=0) + timedelta(seconds=5)
    fake_home = tmp_path / "home"
    fake_home.mkdir()
    env = make_sanitized_env(fake_home, actor="hub-test")

    hub = tmp_path / "hub.local"
    init_beads_repo(hub, "hub", env)

    proj_a = tmp_path / "proj-a"
    proj_b = tmp_path / "proj-b"
    proj_dup = tmp_path / "proj-dup"
    init_beads_repo(proj_a, "pja", env)
    init_beads_repo(proj_b, "pjb", env)
    init_beads_repo(proj_dup, "pjd", env)

    # Create linked worktree of proj_a with lexicographically EARLIER logical key (`aaa-wt`)
    proj_a_wt = tmp_path / "aaa-wt"
    run(["git", "worktree", "add", "-q", "-b", "wt-a", str(proj_a_wt)], cwd=proj_a, env=env)

    # Populate diverse bd 1.3.0 states in proj_a
    a_ready = str(
        json.loads(
            run(
                ["bd", "create", "--title", "Ready V1", "--type", "task", "--external-ref", "gh-101", "--json"],
                cwd=proj_a,
                env=env,
            ).stdout
        )["id"]
    )
    a_blocker = str(
        json.loads(run(["bd", "create", "--title", "Blocker", "--type", "task", "--json"], cwd=proj_a, env=env).stdout)[
            "id"
        ]
    )
    a_dep_blk = str(
        json.loads(run(["bd", "create", "--title", "Dep Blocked", "--type", "task", "--json"], cwd=proj_a, env=env).stdout)[
            "id"
        ]
    )
    run(["bd", "dep", "add", a_dep_blk, a_blocker, "--type", "blocks"], cwd=proj_a, env=env)

    a_stored_blk = str(
        json.loads(run(["bd", "create", "--title", "Stored Blocked", "--type", "task", "--json"], cwd=proj_a, env=env).stdout)[
            "id"
        ]
    )
    run(["bd", "update", a_stored_blk, "--status", "blocked"], cwd=proj_a, env=env)

    a_snoozed = str(
        json.loads(
            run(
                ["bd", "create", "--title", "Due Snooze", "--type", "task", "--defer", "2020-01-01", "--json"],
                cwd=proj_a,
                env=env,
            ).stdout
        )["id"]
    )
    run(["bd", "update", a_snoozed, "--status", "deferred"], cwd=proj_a, env=env)

    a_backlog = str(
        json.loads(
            run(
                ["bd", "create", "--title", "Future Backlog", "--type", "task", "--defer", "2099-01-01", "--json"],
                cwd=proj_a,
                env=env,
            ).stdout
        )["id"]
    )
    run(["bd", "update", a_backlog, "--status", "deferred"], cwd=proj_a, env=env)

    a_human = str(
        json.loads(
            run(
                ["bd", "create", "--title", "Owner Call", "--type", "decision", "--labels", "human", "--json"],
                cwd=proj_a,
                env=env,
            ).stdout
        )["id"]
    )
    a_unlabeled_decision = str(
        json.loads(
            run(
                ["bd", "create", "--title", "Internal ADR", "--type", "decision", "--json"],
                cwd=proj_a,
                env=env,
            ).stdout
        )["id"]
    )
    a_open_gate = str(
        json.loads(
            run(
                ["bd", "create", "--title", "Release Gate", "--type", "gate", "--json"],
                cwd=proj_a,
                env=env,
            ).stdout
        )["id"]
    )

    # Real `bd mol squash` pair (M5): closed molecule root + closed digest child!
    mol_root = str(
        json.loads(
            run(
                ["bd", "create", "--title", "Mol Root", "--type", "molecule", "--ephemeral", "--json"],
                cwd=proj_a,
                env=env,
            ).stdout
        )["id"]
    )
    run(
        ["bd", "create", "--title", "Step 1", "--type", "task", "--parent", mol_root, "--ephemeral", "--json"],
        cwd=proj_a,
        env=env,
    )
    sq_out = json.loads(run(["bd", "mol", "squash", mol_root, "--summary", "done", "--json"], cwd=proj_a, env=env).stdout)
    a_real_squash_digest = str(sq_out["digest_id"])

    # Negative control 1 (M5): closed duplicate pointing to open canonical bead must NOT suppress open canonical
    # and must NOT appear in squash_pair_primary_ids!
    a_canonical_open = str(
        json.loads(run(["bd", "create", "--title", "Canonical Open", "--type", "task", "--json"], cwd=proj_a, env=env).stdout)[
            "id"
        ]
    )
    a_closed_dup_open = str(
        json.loads(run(["bd", "create", "--title", "Closed Dup Open", "--type", "task", "--json"], cwd=proj_a, env=env).stdout)[
            "id"
        ]
    )
    run(["bd", "dep", "add", a_closed_dup_open, a_canonical_open, "--type", "duplicates"], cwd=proj_a, env=env)
    run(["bd", "close", a_closed_dup_open, "--reason", "duplicate"], cwd=proj_a, env=env)

    # Negative control 2 (M5): two closed tasks linked by `duplicates` must NOT be classified as a squash pair!
    a_closed_orig = str(
        json.loads(run(["bd", "create", "--title", "Closed Orig", "--type", "task", "--json"], cwd=proj_a, env=env).stdout)[
            "id"
        ]
    )
    a_closed_dup = str(
        json.loads(run(["bd", "create", "--title", "Closed Dup", "--type", "task", "--json"], cwd=proj_a, env=env).stdout)[
            "id"
        ]
    )
    run(["bd", "dep", "add", a_closed_dup, a_closed_orig, "--type", "duplicates"], cwd=proj_a, env=env)
    run(["bd", "close", a_closed_orig, "--reason", "done"], cwd=proj_a, env=env)
    run(["bd", "close", a_closed_dup, "--reason", "duplicate"], cwd=proj_a, env=env)

    # Negative control 3 (M5): standalone closed task carrying `digest` label must NOT be classified as a squash pair!
    a_labeled_digest = str(
        json.loads(
            run(
                ["bd", "create", "--title", "Unrelated Digest Label", "--type", "task", "--labels", "digest", "--json"],
                cwd=proj_a,
                env=env,
            ).stdout
        )["id"]
    )
    run(["bd", "close", a_labeled_digest, "--reason", "done"], cwd=proj_a, env=env)

    a_in_prog = str(
        json.loads(run(["bd", "create", "--title", "Active Lease", "--type", "task", "--json"], cwd=proj_a, env=env).stdout)[
            "id"
        ]
    )
    run(["bd", "update", a_in_prog, "--claim", "--actor", "lead:a"], cwd=proj_a, env=env)

    # Imported `in_progress` bead with fresh `updated_at` and NO `started_at` -> anomalous!
    a_no_started_at = "pja-nostart"
    # Imported `in_progress` bead with future `started_at` (N1) -> anomalous!
    a_future_start = "pja-future"
    future_iso = (now_base + timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%SZ")
    run(
        ["bd", "import", "--allow-stale", "-"],
        cwd=proj_a,
        env=env,
        stdin=(
            json.dumps({"id": a_no_started_at, "title": "No Start", "status": "in_progress", "issue_type": "task", "priority": 2})
            + "\n"
            + json.dumps(
                {
                    "id": a_future_start,
                    "title": "Future Start",
                    "status": "in_progress",
                    "issue_type": "task",
                    "priority": 2,
                    "started_at": future_iso,
                }
            )
            + "\n"
        ),
    )

    b_open = str(
        json.loads(run(["bd", "create", "--title", "Proj B Open", "--type", "task", "--json"], cwd=proj_b, env=env).stdout)[
            "id"
        ]
    )

    # Pre-mutation safety checks
    res_empty = sync_hub(hub, [], env=env, now=now_base)
    assert res_empty.published is False and res_empty.health.failure_code == "empty_source_list"

    with pytest.raises(HubStoreSafetyError, match="disjoint-store"):
        sync_hub(hub, [HubSourceSpec(logical_key="hub-self", root_path=str(hub))], env=env, now=now_base)

    # Duplicate logical keys across distinct physical stores rejected (M1)
    with pytest.raises(HubStoreSafetyError, match="duplicate logical_key"):
        sync_hub(
            hub,
            [
                HubSourceSpec(logical_key="proj-a", root_path=str(proj_a)),
                HubSourceSpec(logical_key="proj-a", root_path=str(proj_b)),
            ],
            env=env,
            now=now_base,
        )

    run(["git", "remote", "add", "origin", "https://example.invalid/hub.git"], cwd=hub, env=env)
    with pytest.raises(HubStoreSafetyError, match="zero git remotes"):
        sync_hub(hub, [HubSourceSpec(logical_key="proj-a", root_path=str(proj_a))], env=env, now=now_base)
    run(["git", "remote", "remove", "origin"], cwd=hub, env=env)

    with pytest.raises(HubStoreSafetyError, match="multiple non-alias sources"):
        sync_hub(
            hub,
            [
                HubSourceSpec(logical_key="aaa-wt", root_path=str(proj_a_wt)),
                HubSourceSpec(logical_key="proj-a", root_path=str(proj_a)),
            ],
            env=env,
            now=now_base,
        )

    # Positive control for source invariance required by C2.1 roadmap:
    # Remove `last-touched` on proj_a & proj_b, prove sync_hub preserves invariance (`last-touched` stays absent),
    # then prove real `bd --readonly show` DOES mutate `last-touched` on proj_b!
    for r_dir in (proj_a, proj_b):
        lt = r_dir / ".beads" / "last-touched"
        if lt.exists():
            lt.unlink()
    fp_a_before = source_fingerprint(proj_a)
    fp_b_before = source_fingerprint(proj_b)

    sources = [
        HubSourceSpec(logical_key="aaa-wt", root_path=str(proj_a_wt), is_worktree_alias_of="proj-a"),
        HubSourceSpec(logical_key="proj-a", root_path=str(proj_a)),
        HubSourceSpec(logical_key="proj-b", root_path=str(proj_b)),
    ]
    res1 = sync_hub(hub, sources, env=env, now=now_base)
    assert res1.published is True
    assert res1.generation == 1
    assert res1.changed_rows_imported > 0
    assert source_fingerprint(proj_a) == fp_a_before
    assert source_fingerprint(proj_b) == fp_b_before
    assert not (proj_a / ".beads" / "last-touched").exists()
    assert not (proj_b / ".beads" / "last-touched").exists()

    # Real `bd --readonly show` positive control explicitly asserts `last-touched` creation! (M11)
    run(["bd", "--readonly", "--directory", str(proj_b), "show", b_open, "--json"], cwd=proj_b, env=env)
    assert (proj_b / ".beads" / "last-touched").exists()
    assert source_fingerprint(proj_b) != fp_b_before

    # Unchanged 2nd sync imports ZERO rows and produces ZERO new Dolt commits!
    res2 = sync_hub(hub, sources, env=env, now=now_base + timedelta(seconds=30))
    assert res2.published is True
    assert res2.changed_rows_imported == 0
    assert res2.hub_manifest_before == res2.hub_manifest_after

    # Concurrent refresh serialization under single lock
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        f1 = pool.submit(sync_hub, hub, sources, env=env, now=now_base + timedelta(minutes=1))
        f2 = pool.submit(sync_hub, hub, sources, env=env, now=now_base + timedelta(minutes=1, seconds=5))
        r_c1, r_c2 = f1.result(), f2.result()
        assert r_c1.published and r_c2.published
        assert r_c1.generation != r_c2.generation

    # Canonicalized alias hold store: storing hold on alias `aaa-wt` blocks BOTH hub query AND live revalidation as `proj-a`! (M2)
    hold_store = ProducerHoldStore(tmp_path / "holds.json", alias_to_primary={"aaa-wt": "proj-a"})
    hold_store.upsert_hold(
        ProducerHoldRecord(
            producer_project="proj-b",
            criterion="api-v2",
            required_artifact_revision="rev-2",
            accepted_artifact_revision="rev-1",
            consumer_project="aaa-wt",
            consumer_bead_id=a_ready,
            verified_at=now_base,
        )
    )
    holds = hold_store.list_holds()
    assert holds[0].consumer_project == "proj-a"
    with pytest.raises(PreDispatchRevalidationError, match="producer hold"):
        revalidate_live_target_beads(
            a_ready,
            consumer_project="proj-a",
            consumer_project_aliases=("aaa-wt",),
            live_loader=lambda _: LiveBeadState(bead_id=a_ready, status="open", acceptance_criteria="ok"),
            expected_actor="lead:a",
            producer_holds=holds,
            now=now_base,
        )

    # Fresh query (+10s after a_in_prog's real started_at): missing started_at AND future started_at flagged;
    # active `a_in_prog` NOT expired yet!
    a_in_prog_start = datetime.fromisoformat(export_beads_rows(proj_a, env)[a_in_prog]["started_at"])
    report_fresh = query_hub(hub, now=a_in_prog_start + timedelta(seconds=10), producer_holds=holds)
    assert "proj-a" in report_fresh.projects and "aaa-wt" not in report_fresh.projects
    sum_a_fresh = report_fresh.projects["proj-a"]
    assert a_no_started_at in sum_a_fresh.lease_unknown_or_expired_ids
    assert a_future_start in sum_a_fresh.lease_unknown_or_expired_ids
    assert a_in_prog not in sum_a_fresh.lease_unknown_or_expired_ids

    # Exact TTL boundary (+300s from a_in_prog's started_at): age >= 300s IS expired (N1)!
    report_exact_ttl = query_hub(hub, now=a_in_prog_start + timedelta(seconds=300), producer_holds=holds)
    assert a_in_prog in report_exact_ttl.projects["proj-a"].lease_unknown_or_expired_ids

    report = query_hub(hub, now=a_in_prog_start + timedelta(minutes=10), producer_holds=holds)
    sum_a = report.projects["proj-a"]
    assert a_ready in sum_a.cross_project_held_ids and a_ready not in sum_a.ready_ids
    assert a_backlog in sum_a.backlog_ids and a_backlog not in sum_a.ready_ids
    assert a_snoozed in sum_a.due_snooze_ids
    assert a_dep_blk in sum_a.dependency_blocked_ids
    assert a_stored_blk in sum_a.stored_only_blocked_ids
    assert a_human in sum_a.human_decision_ids
    assert a_unlabeled_decision not in sum_a.human_decision_ids
    assert a_open_gate in sum_a.open_gate_ids and a_open_gate not in sum_a.ready_ids
    assert a_canonical_open in sum_a.ready_ids
    # M5: ONLY real `bd mol squash` digest is in squash_pair_primary_ids!
    assert sum_a.squash_pair_primary_ids == (a_real_squash_digest,)
    assert a_closed_dup not in sum_a.squash_pair_primary_ids
    assert a_labeled_digest not in sum_a.squash_pair_primary_ids
    assert export_beads_rows(proj_a, env)[a_ready]["external_ref"] == "gh-101"

    # Fault 1: Source-generation drift mid-export suppresses publication & preserves prior generation!
    gen_before_drift = report.generation

    def mutate_mid_export(logical_key: str) -> None:
        if logical_key == "proj-a":
            run(["bd", "update", a_ready, "--title", "Drifted Mid Export"], cwd=proj_a, env=env)

    res_drift = sync_hub(
        hub,
        [HubSourceSpec(logical_key="proj-a", root_path=str(proj_a)), HubSourceSpec(logical_key="proj-b", root_path=str(proj_b))],
        env=env,
        now=now_base + timedelta(minutes=2),
        mid_export_hook=mutate_mid_export,
    )
    assert res_drift.published is False
    assert res_drift.health.failed_sources["proj-a"] == "source_generation_drift"
    assert query_hub(hub, now=now_base + timedelta(minutes=2)).generation == gen_before_drift

    # Fault 2: Crash before atomic publication preserves prior generation AND next sync recovers cleanly!
    def simulate_crash(_snap: Path) -> None:
        raise RuntimeError("simulated power loss before atomic pointer flip")

    with pytest.raises(RuntimeError, match="simulated power loss"):
        sync_hub(
            hub,
            [HubSourceSpec(logical_key="proj-a", root_path=str(proj_a)), HubSourceSpec(logical_key="proj-b", root_path=str(proj_b))],
            env=env,
            now=now_base + timedelta(minutes=3),
            pre_publish_hook=simulate_crash,
        )
    assert query_hub(hub, now=now_base + timedelta(minutes=3)).generation == gen_before_drift
    res_recovered = sync_hub(
        hub,
        [HubSourceSpec(logical_key="proj-a", root_path=str(proj_a)), HubSourceSpec(logical_key="proj-b", root_path=str(proj_b))],
        env=env,
        now=now_base + timedelta(minutes=3, seconds=10),
    )
    assert res_recovered.published is True
    assert res_recovered.generation == gen_before_drift + 1

    # Fault 2b: Tampered staged snapshot bytes caught BEFORE atomic pointer flip!
    def tamper_staged(snap: Path) -> None:
        snap.write_text(snap.read_text(encoding="utf-8") + " ", encoding="utf-8")

    res_tampered = sync_hub(
        hub,
        [HubSourceSpec(logical_key="proj-a", root_path=str(proj_a)), HubSourceSpec(logical_key="proj-b", root_path=str(proj_b))],
        env=env,
        now=now_base + timedelta(minutes=3, seconds=20),
        pre_publish_hook=tamper_staged,
    )
    assert res_tampered.published is False
    assert res_tampered.health.failure_code == "staged_snapshot_tampered"
    assert query_hub(hub, now=now_base + timedelta(minutes=3, seconds=20)).generation == res_recovered.generation

    # Fault 3: Missing source suppresses deletions & publishes independent failed-attempt health
    res_missing = sync_hub(
        hub,
        [
            HubSourceSpec(logical_key="proj-a", root_path=str(proj_a)),
            HubSourceSpec(logical_key="proj-b", root_path=str(tmp_path / "unmounted-b")),
        ],
        env=env,
        now=now_base + timedelta(minutes=4),
    )
    assert res_missing.published is False
    assert res_missing.health.last_attempt_ok is False
    assert "proj-b" in res_missing.health.failed_sources
    still_there = query_hub(hub, now=now_base + timedelta(minutes=4))
    assert b_open in still_there.projects["proj-b"].ready_ids

    # Fault 4: Duplicate global bead ID across two physical stores halts with HubCollisionError
    # AND publishes sanitized health.json without leaking raw bead IDs or prose!
    run(
        ["bd", "--directory", str(proj_dup), "import", "--allow-stale", "-"],
        cwd=proj_dup,
        env=env,
        stdin=json.dumps(export_beads_rows(proj_a, env)[a_ready]) + "\n",
    )
    with pytest.raises(HubCollisionError):
        sync_hub(
            hub,
            [
                HubSourceSpec(logical_key="proj-a", root_path=str(proj_a)),
                HubSourceSpec(logical_key="proj-dup", root_path=str(proj_dup)),
            ],
            env=env,
            now=now_base + timedelta(minutes=5),
        )
    health_raw = (hub / "health.json").read_text(encoding="utf-8")
    assert '"failure_code": "duplicate_bead_id_collision"' in health_raw
    assert a_ready not in health_raw

    # Fault 5: Reader rejects malformed active_generation.json (both missing snapshot_sha256 AND {"generation": 1} without snapshot_rel) (M3)
    ptr_path = hub / "active_generation.json"
    ptr_data = json.loads(ptr_path.read_text(encoding="utf-8"))
    del ptr_data["snapshot_sha256"]
    ptr_path.write_text(json.dumps(ptr_data), encoding="utf-8")
    with pytest.raises(HubQueryError, match="snapshot_sha256"):
        query_hub(hub, now=now_base + timedelta(minutes=6))

    ptr_path.write_text(json.dumps({"generation": 1}), encoding="utf-8")
    with pytest.raises(HubQueryError, match="snapshot_rel"):
        query_hub(hub, now=now_base + timedelta(minutes=6))


def test_hub_binding_drift_interrupted_import_equal_count_obsolete_and_row_schema_validation(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Direct regression probes for B1, M1, M3, M4, and M11 (equal-count replacement & interrupted import)."""
    now = datetime(2026, 12, 18, 18, 0, tzinfo=UTC)
    hub = tmp_path / "hub"
    src = tmp_path / "src"
    for d in (hub, src):
        mf = d / ".beads" / "embeddeddolt" / "db" / ".dolt" / "noms" / "manifest"
        mf.parent.mkdir(parents=True, exist_ok=True)
        mf.write_bytes(b"manifest-bytes")

    # M1: _resolve_bd_where rejects relative `.beads` AND conflicting `Path:` output!
    def _mock_where_rel(*_a: Any, **_kw: Any) -> subprocess.CompletedProcess[str]:
        return subprocess.CompletedProcess(["bd"], 0, stdout=".beads\n", stderr="")

    monkeypatch.setattr(hub_sync, "_run_cmd", _mock_where_rel)
    with pytest.raises(HubSyncError, match="ambiguous_where_output"):
        hub_sync._resolve_bd_where(src, env={}, bd_bin="bd")

    def _mock_where_conflict(*_a: Any, **_kw: Any) -> subprocess.CompletedProcess[str]:
        return subprocess.CompletedProcess(
            ["bd"], 0, stdout=f"{src / '.beads'}\nPath: /unexpected/dir\n", stderr=""
        )

    monkeypatch.setattr(hub_sync, "_run_cmd", _mock_where_conflict)
    with pytest.raises(HubSyncError, match="ambiguous_where_output"):
        hub_sync._resolve_bd_where(src, env={}, bd_bin="bd")

    # B1 (1): Hub rebound to source AFTER existing-hub export must halt BEFORE bd import executes!
    hub_rebound = False
    import_called = False
    src_row: dict[str, Any] = {"id": "src-1", "title": "Valid", "status": "open", "issue_type": "task"}

    def _mock_b1_import(cmd: list[str], *, cwd: Path, **_kw: Any) -> subprocess.CompletedProcess[str]:
        nonlocal hub_rebound, import_called
        if "remote" in cmd:
            return subprocess.CompletedProcess(cmd, 0, stdout="No remotes\n", stderr="")
        if "where" in cmd:
            if cwd == hub and hub_rebound:
                return subprocess.CompletedProcess(cmd, 0, stdout=f"{src / '.beads'}\n", stderr="")
            return subprocess.CompletedProcess(cmd, 0, stdout=f"{cwd / '.beads'}\n", stderr="")
        if "export" in cmd:
            if cwd == hub:
                hub_rebound = True  # Rebind hub -> src RIGHT AFTER existing-hub export!
                return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")
            return subprocess.CompletedProcess(cmd, 0, stdout=json.dumps(src_row) + "\n", stderr="")
        if "import" in cmd:
            import_called = True
            return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")
        return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

    monkeypatch.setattr(hub_sync, "_run_cmd", _mock_b1_import)
    with pytest.raises(HubStoreSafetyError, match="identity drifted"):
        sync_hub(hub, [HubSourceSpec(logical_key="proj-a", root_path=str(src))], env={}, now=now)
    assert import_called is False
    assert json.loads((hub / "health.json").read_text(encoding="utf-8"))["last_attempt_ok"] is False

    # B1 (2): Hub rebound to source inside pre_publish_hook with zero remotes must fail closed!
    hub_rebound = False
    hub_store_rows: dict[str, dict[str, Any]] = {}

    def _mock_normal_then_hook(cmd: list[str], *, cwd: Path, stdin: str | None = None, **_kw: Any) -> subprocess.CompletedProcess[str]:
        if "remote" in cmd:
            return subprocess.CompletedProcess(cmd, 0, stdout="No remotes\n", stderr="")
        if "where" in cmd:
            if cwd == hub and hub_rebound:
                return subprocess.CompletedProcess(cmd, 0, stdout=f"{src / '.beads'}\n", stderr="")
            return subprocess.CompletedProcess(cmd, 0, stdout=f"{cwd / '.beads'}\n", stderr="")
        if "export" in cmd:
            rows_out = hub_store_rows.values() if cwd == hub else [src_row]
            return subprocess.CompletedProcess(cmd, 0, stdout="\n".join(json.dumps(r) for r in rows_out) + "\n", stderr="")
        if "import" in cmd and stdin:
            for ln in stdin.splitlines():
                if ln.strip():
                    r = json.loads(ln)
                    hub_store_rows[r["id"]] = r
            return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")
        return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

    monkeypatch.setattr(hub_sync, "_run_cmd", _mock_normal_then_hook)

    def _rebind_in_hook(_snap: Path) -> None:
        nonlocal hub_rebound
        hub_rebound = True

    with pytest.raises(HubStoreSafetyError, match="identity drifted"):
        sync_hub(
            hub,
            [HubSourceSpec(logical_key="proj-a", root_path=str(src))],
            env={},
            now=now,
            pre_publish_hook=_rebind_in_hook,
        )
    assert not (hub / "active_generation.json").exists()

    # Baseline clean publish (generation 1)
    hub_rebound = False
    res_ok = sync_hub(hub, [HubSourceSpec(logical_key="proj-a", root_path=str(src))], env={}, now=now)
    assert res_ok.published is True and res_ok.generation == 1

    # M9a: Timezone-naive `now` rejected at sync_hub entry BEFORE mutation; gen 1 stays readable & valid refresh works!
    with pytest.raises(ValueError, match="timezone-aware"):
        sync_hub(hub, [HubSourceSpec(logical_key="proj-a", root_path=str(src))], env={}, now=now.replace(tzinfo=None))
    assert query_hub(hub, now=now + timedelta(seconds=5)).generation == 1

    # M11: True equal-count replacement (hub has 1 row `src-1`, source now has 1 different row `src-2`) -> caught!
    src_row = {"id": "src-2", "title": "Replacement", "status": "open", "issue_type": "task"}
    res_eq = sync_hub(hub, [HubSourceSpec(logical_key="proj-a", root_path=str(src))], env={}, now=now + timedelta(seconds=10))
    assert res_eq.published is False
    assert res_eq.health.failure_code == "row_set_parity_mismatch"
    assert res_eq.health.failed_sources["_hub"] == "obsolete_hub_rows_present"

    # M4: Invalid row shapes (bad TS, bad dep list, numeric ID, whitespace/null dep type, int/null comment text) rejected!
    bad_rows: list[dict[str, Any]] = [
        {"id": "src-1", "title": "Bad TS", "status": "in_progress", "started_at": "unknown"},
        {"id": "src-1", "title": "Bad Dep", "status": "open", "dependencies": ["not-an-edge"]},
        {"id": 123, "title": "Numeric ID", "status": "open"},
        {"id": "src-1", "title": "WS Dep", "status": "open", "dependencies": [{"depends_on_id": "src-9", "type": "blocks "}]},
        {"id": "src-1", "title": "Null Dep", "status": "open", "dependencies": [{"depends_on_id": "src-9", "type": None}]},
        {"id": "src-1", "title": "Int Comment", "status": "open", "comments": [{"author": "a", "text": 42}]},
        {"id": "src-1", "title": "Null Comment", "status": "open", "comments": [{"author": "a", "text": None}]},
    ]
    for bad_row in bad_rows:
        src_row = bad_row
        res_bad = sync_hub(hub, [HubSourceSpec(logical_key="proj-a", root_path=str(src))], env={}, now=now + timedelta(seconds=20))
        assert res_bad.published is False
        assert res_bad.health.failed_sources["proj-a"] in ("schema_validation_failed", "invalid_bead_id_format")
        assert query_hub(hub, now=now + timedelta(seconds=20)).generation == 1

    # B1 (3): Stable hub redirect to a third physical store is rejected BEFORE any import!
    third = tmp_path / "third"
    (third / ".beads").mkdir(parents=True)

    def _mock_redirect(cmd: list[str], *, cwd: Path, **_kw: Any) -> subprocess.CompletedProcess[str]:
        if "remote" in cmd:
            return subprocess.CompletedProcess(cmd, 0, stdout="No remotes\n", stderr="")
        if "where" in cmd and cwd == hub:
            return subprocess.CompletedProcess(cmd, 0, stdout=f"{third / '.beads'}\n", stderr="")
        return subprocess.CompletedProcess(cmd, 0, stdout=f"{cwd / '.beads'}\n", stderr="")

    monkeypatch.setattr(hub_sync, "_run_cmd", _mock_redirect)
    with pytest.raises(HubStoreSafetyError, match="redirected outside hub_dir"):
        sync_hub(hub, [HubSourceSpec(logical_key="proj-a", root_path=str(src))], env={}, now=now + timedelta(seconds=22))

    # B1 (4): Late drift triggered by final source `where` lookup right before import is caught BEFORE import!
    src_row = {"id": "src-1", "title": "Late Drift Test", "status": "open", "issue_type": "task"}
    src_where_count = 0
    late_import_called = False

    def _mock_late_source_drift(cmd: list[str], *, cwd: Path, **_kw: Any) -> subprocess.CompletedProcess[str]:
        nonlocal src_where_count, late_import_called
        if "remote" in cmd:
            return subprocess.CompletedProcess(cmd, 0, stdout="No remotes\n", stderr="")
        if "where" in cmd:
            if cwd == src:
                src_where_count += 1
                return subprocess.CompletedProcess(cmd, 0, stdout=f"{src / '.beads'}\n", stderr="")
            # After the 2nd source `where` (inside _verify_store_bindings), hub points to src!
            if cwd == hub and src_where_count >= 2:
                return subprocess.CompletedProcess(cmd, 0, stdout=f"{src / '.beads'}\n", stderr="")
            return subprocess.CompletedProcess(cmd, 0, stdout=f"{hub / '.beads'}\n", stderr="")
        if "export" in cmd:
            rows_out = hub_store_rows.values() if cwd == hub else [src_row]
            return subprocess.CompletedProcess(cmd, 0, stdout="\n".join(json.dumps(r) for r in rows_out) + "\n", stderr="")
        if "import" in cmd:
            late_import_called = True
            return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")
        return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

    monkeypatch.setattr(hub_sync, "_run_cmd", _mock_late_source_drift)
    with pytest.raises(HubStoreSafetyError, match="identity drifted"):
        sync_hub(hub, [HubSourceSpec(logical_key="proj-a", root_path=str(src))], env={}, now=now + timedelta(seconds=25))
    assert late_import_called is False

    # M3: TimeoutExpired on hub export publishes failed health rather than leaving stale ok=True!
    def _mock_timeout(cmd: list[str], *, cwd: Path, **_kw: Any) -> subprocess.CompletedProcess[str]:
        if "export" in cmd and cwd == hub:
            raise subprocess.TimeoutExpired(cmd, 30.0)
        return _mock_normal_then_hook(cmd, cwd=cwd, **_kw)

    monkeypatch.setattr(hub_sync, "_run_cmd", _mock_timeout)
    res_to = sync_hub(hub, [HubSourceSpec(logical_key="proj-a", root_path=str(src))], env={}, now=now + timedelta(seconds=27))
    assert res_to.published is False and res_to.health.last_attempt_ok is False
    assert json.loads((hub / "health.json").read_text(encoding="utf-8"))["last_attempt_ok"] is False

    # M11: True 2-row partially applied interrupted import: TWO changed rows submitted, ONLY ONE applied before failure!
    # Proves generation 1 stays active & intact, and retry imports the remaining row cleanly to generation 2!
    src_rows_multi: list[dict[str, Any]] = [
        {"id": "src-1", "title": "Valid Updated 1", "status": "open", "issue_type": "task"},
        {"id": "src-2", "title": "Valid New 2", "status": "open", "issue_type": "task"},
    ]
    fail_import = True
    import_batches_seen: list[int] = []

    def _mock_partial_fail_import(cmd: list[str], *, cwd: Path, stdin: str | None = None, **_kw: Any) -> subprocess.CompletedProcess[str]:
        if "export" in cmd and cwd != hub:
            return subprocess.CompletedProcess(
                cmd, 0, stdout="\n".join(json.dumps(r) for r in src_rows_multi) + "\n", stderr=""
            )
        if "import" in cmd and stdin:
            lines = [ln for ln in stdin.splitlines() if ln.strip()]
            import_batches_seen.append(len(lines))
            if fail_import:
                assert len(lines) == 2
                # Apply ONLY 1 of 2 changed rows before failing nonzero!
                first_row = json.loads(lines[0])
                hub_store_rows[first_row["id"]] = first_row
                return subprocess.CompletedProcess(cmd, 1, stdout="", stderr="simulated partial interrupted import")
            for ln in lines:
                r = json.loads(ln)
                hub_store_rows[r["id"]] = r
            return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")
        return _mock_normal_then_hook(cmd, cwd=cwd, stdin=stdin, **_kw)

    monkeypatch.setattr(hub_sync, "_run_cmd", _mock_partial_fail_import)
    res_imp_fail = sync_hub(hub, [HubSourceSpec(logical_key="proj-a", root_path=str(src))], env={}, now=now + timedelta(seconds=30))
    assert res_imp_fail.published is False
    assert res_imp_fail.health.failure_code == "hub_import_failed"
    assert query_hub(hub, now=now + timedelta(seconds=30)).generation == 1
    assert import_batches_seen == [2]

    fail_import = False
    res_imp_rec = sync_hub(hub, [HubSourceSpec(logical_key="proj-a", root_path=str(src))], env={}, now=now + timedelta(seconds=40))
    assert res_imp_rec.published is True and res_imp_rec.generation == 2
    assert import_batches_seen == [2, 1]  # Retry only needed to import the remaining unapplied row!

    # M3: Crash between pointer flip (gen 2) and top-level health.json update (still gen 1) recovers seamlessly,
    # AND a subsequent failed refresh preserves gen 2's success/observation timestamps (NOT stale gen 1)!
    gen2_obs = json.loads((hub / "health.json").read_text(encoding="utf-8"))["per_source_observed_at"]["proj-a"]
    h_stale = json.loads((hub / "health.json").read_text(encoding="utf-8"))
    h_stale["last_verified_generation"] = 1
    h_stale["last_success_at"] = now.isoformat()
    h_stale["per_source_observed_at"] = {"proj-a": now.isoformat()}
    (hub / "health.json").write_text(json.dumps(h_stale), encoding="utf-8")
    recovered_q = query_hub(hub, now=now + timedelta(seconds=45))
    assert recovered_q.generation == 2 and recovered_q.health is not None and recovered_q.health.last_verified_generation == 2
    # Subsequent failed refresh (missing source) MUST retain gen 2 timestamps, not gen 1!
    res_after_crash = sync_hub(
        hub,
        [HubSourceSpec(logical_key="proj-a", root_path=str(tmp_path / "missing-after-crash"))],
        env={},
        now=now + timedelta(seconds=46),
    )
    assert res_after_crash.published is False
    assert res_after_crash.health.last_verified_generation == 2
    assert res_after_crash.health.per_source_observed_at["proj-a"] == datetime.fromisoformat(gen2_obs)

    # B1 (MINOR timing fix): Publication-path redirect triggered DURING final manifest/pointer prep
    # (AFTER pre_publish_hook & staged-file verification!) is caught BEFORE pointer flip!
    pub_redirect = False
    orig_manifest_fn = hub_sync._dolt_manifest_evidence
    manifest_calls = 0

    def _manifest_trigger_redirect(p: Path) -> tuple[int, str]:
        nonlocal pub_redirect, manifest_calls
        manifest_calls += 1
        res_m = orig_manifest_fn(p)
        # 2nd hub manifest call in sync_hub is AFTER pre_publish_hook & staged-file hash verification!
        if p == hub.resolve() and manifest_calls >= 4:
            pub_redirect = True
        return res_m

    def _mock_pub_redirect(cmd: list[str], *, cwd: Path, stdin: str | None = None, **_kw: Any) -> subprocess.CompletedProcess[str]:
        if "where" in cmd and cwd == hub and pub_redirect:
            return subprocess.CompletedProcess(cmd, 0, stdout=f"{src / '.beads'}\n", stderr="")
        return _mock_partial_fail_import(cmd, cwd=cwd, stdin=stdin, **_kw)

    with monkeypatch.context() as mp_b1:
        mp_b1.setattr(hub_sync, "_run_cmd", _mock_pub_redirect)
        mp_b1.setattr(hub_sync, "_dolt_manifest_evidence", _manifest_trigger_redirect)
        with pytest.raises(HubStoreSafetyError, match="identity drifted"):
            sync_hub(hub, [HubSourceSpec(logical_key="proj-a", root_path=str(src))], env={}, now=now + timedelta(seconds=47))
    assert query_hub(hub, now=now + timedelta(seconds=47)).generation == 2

    # M3: PermissionError on initial manifest read, final manifest read, and staged snapshot write ALL publish
    # sanitized failed health (`last_attempt_ok=False`) without propagating unhandled exceptions!
    monkeypatch.setattr(hub_sync, "_run_cmd", _mock_partial_fail_import)
    with monkeypatch.context() as mp_m3:
        mp_m3.setattr(hub_sync, "_dolt_manifest_evidence", lambda _p: (_ for _ in ()).throw(PermissionError("denied")))
        res_m_err = sync_hub(hub, [HubSourceSpec(logical_key="proj-a", root_path=str(src))], env={}, now=now + timedelta(seconds=48))
        assert res_m_err.published is False and res_m_err.health.last_attempt_ok is False
        assert json.loads((hub / "health.json").read_text(encoding="utf-8"))["last_attempt_ok"] is False

    orig_atomic_json = hub_sync._atomic_write_json

    def _fail_staged_write(p: Path, payload: Any) -> bytes:
        if p.name == "snapshot.json":
            raise PermissionError("staged write denied")
        return orig_atomic_json(p, payload)

    with monkeypatch.context() as mp_m3_stage:
        mp_m3_stage.setattr(hub_sync, "_atomic_write_json", _fail_staged_write)
        res_st_err = sync_hub(hub, [HubSourceSpec(logical_key="proj-a", root_path=str(src))], env={}, now=now + timedelta(seconds=49))
        assert res_st_err.published is False and res_st_err.health.last_attempt_ok is False
        assert json.loads((hub / "health.json").read_text(encoding="utf-8"))["last_attempt_ok"] is False

    # M3 (3 & 4): Final manifest read PermissionError AND active_generation.json pointer-write PermissionError
    # BOTH publish sanitized `last_attempt_ok=False` health while retaining generation 2!
    final_m_calls = 0

    def _fail_final_manifest(p: Path) -> tuple[int, str]:
        nonlocal final_m_calls
        final_m_calls += 1
        if p == hub.resolve() and final_m_calls >= 4:
            raise PermissionError("final manifest denied")
        return orig_manifest_fn(p)

    with monkeypatch.context() as mp_m3_final:
        mp_m3_final.setattr(hub_sync, "_dolt_manifest_evidence", _fail_final_manifest)
        res_fm = sync_hub(hub, [HubSourceSpec(logical_key="proj-a", root_path=str(src))], env={}, now=now + timedelta(seconds=49, microseconds=100))
        assert res_fm.published is False and res_fm.health.last_attempt_ok is False

    orig_atomic_bytes = hub_sync._atomic_write_bytes

    def _fail_pointer_write(p: Path, data: bytes) -> None:
        if p.name == "active_generation.json":
            raise PermissionError("pointer write denied")
        orig_atomic_bytes(p, data)

    with monkeypatch.context() as mp_m3_ptr:
        mp_m3_ptr.setattr(hub_sync, "_atomic_write_bytes", _fail_pointer_write)
        res_ptr_err = sync_hub(hub, [HubSourceSpec(logical_key="proj-a", root_path=str(src))], env={}, now=now + timedelta(seconds=49, microseconds=200))
        assert res_ptr_err.published is False and res_ptr_err.health.last_attempt_ok is False
        assert json.loads((hub / "health.json").read_text(encoding="utf-8"))["last_attempt_ok"] is False
        assert query_hub(hub, now=now + timedelta(seconds=49)).generation == 2

    # M5 exact token match & child close_reason validation (root explicitly names m-1-bad-child so ONLY child regex rejects!)
    from cos.hub_query import _is_bd_mol_squash_pair

    fake_rows: dict[str, dict[str, Any]] = {
        "m-1": {"id": "m-1", "status": "closed", "issue_type": "molecule", "close_reason": "Squashed: 1 steps -> digest a-10"},
        "m-2": {"id": "m-2", "status": "closed", "issue_type": "molecule", "close_reason": "Squashed: 1 steps -> digest m-1-bad-child"},
        "a-1": {"id": "a-1", "status": "closed", "issue_type": "task", "close_reason": "Squashed from 1 wisps", "dependencies": [{"depends_on_id": "m-1", "type": "parent-child"}]},
        "a-10": {"id": "a-10", "status": "closed", "issue_type": "task", "close_reason": "Squashed from 1 wisps", "dependencies": [{"depends_on_id": "m-1", "type": "parent-child"}]},
        "m-1-bad-child": {"id": "m-1-bad-child", "status": "closed", "issue_type": "task", "close_reason": "Squashed from m-10", "dependencies": [{"depends_on_id": "m-2", "type": "parent-child"}]},
    }
    assert _is_bd_mol_squash_pair("a-10", fake_rows["a-10"], fake_rows) is True
    assert _is_bd_mol_squash_pair("a-1", fake_rows["a-1"], fake_rows) is False
    assert _is_bd_mol_squash_pair("m-1-bad-child", fake_rows["m-1-bad-child"], fake_rows) is False

    # M9a: Corrupt provenance (moving row to unenrolled/wrong owner or dangling alias) rejected by BOTH reader AND writer!
    import hashlib

    snap_ptr = json.loads((hub / "active_generation.json").read_text(encoding="utf-8"))
    snap_path = hub / snap_ptr["snapshot_rel"]
    snap_orig = snap_path.read_bytes()
    for bad_label in (
        "bad_owner",
        "dangling_alias",
        "mismatched_alias_store",
        "bad_observed_at",
        "numeric_observed_at",
        "numeric_str_observed_at",
        "mismatched_alias_observed_at",
    ):
        bad_obj = json.loads(snap_orig.decode("utf-8"))
        if bad_label == "bad_owner":
            bad_obj["provenance"]["src-1"] = "other-proj"
        elif bad_label == "dangling_alias":
            bad_obj["sources"].append(
                {
                    "logical_key": "wt-dangling",
                    "root_path": "/tmp/x",
                    "physical_store": "/tmp/x/.beads",
                    "observed_at": now.isoformat(),
                    "manifest_sha": "a" * 64,
                    "row_count": 2,
                    "is_worktree_alias_of": "absent-primary",
                }
            )
        elif bad_label == "mismatched_alias_store":
            bad_obj["sources"].append(
                {
                    "logical_key": "wt-wrong-store",
                    "root_path": "/tmp/other",
                    "physical_store": "/tmp/other/.beads",  # differs from proj-a's physical_store!
                    "observed_at": bad_obj["sources"][0]["observed_at"],
                    "manifest_sha": "a" * 64,
                    "row_count": 2,
                    "is_worktree_alias_of": "proj-a",
                }
            )
        elif bad_label == "numeric_observed_at":
            bad_obj["sources"][0]["observed_at"] = 1700000000
        elif bad_label == "numeric_str_observed_at":
            bad_obj["sources"][0]["observed_at"] = "1700000000"
        elif bad_label == "mismatched_alias_observed_at":
            bad_obj["sources"].append(
                {
                    "logical_key": "wt-skewed-ts",
                    "root_path": str(src),
                    "physical_store": bad_obj["sources"][0]["physical_store"],
                    "observed_at": (now + timedelta(hours=3)).isoformat(),  # differs from primary!
                    "manifest_sha": "a" * 64,
                    "row_count": 2,
                    "is_worktree_alias_of": "proj-a",
                }
            )
        else:
            bad_obj["sources"][0]["observed_at"] = "NOT-A-DATE"
        b_bytes = json.dumps(bad_obj).encode("utf-8")
        snap_path.write_bytes(b_bytes)
        bad_ptr = dict(snap_ptr)
        bad_ptr["snapshot_sha256"] = hashlib.sha256(b_bytes).hexdigest()
        (hub / "active_generation.json").write_text(json.dumps(bad_ptr), encoding="utf-8")
        with pytest.raises(HubQueryError):
            query_hub(hub, now=now + timedelta(seconds=49))
        with pytest.raises(HubStoreSafetyError, match="inconsistent prior hub state"):
            sync_hub(hub, [HubSourceSpec(logical_key="proj-a", root_path=str(src))], env={}, now=now + timedelta(seconds=49))

    # Restore clean snapshot/pointer for N1 & M9 row-key tests
    snap_path.write_bytes(snap_orig)
    (hub / "active_generation.json").write_text(json.dumps(snap_ptr), encoding="utf-8")
    snap_obj = json.loads(snap_orig.decode("utf-8"))
    snap_obj["rows"]["src-1"]["status"] = "in_progress"
    snap_obj["rows"]["src-1"]["started_at"] = (now + timedelta(seconds=40)).strftime("%Y-%m-%dT%H:%M:%SZ")
    snap_obj["rows"]["src-1"]["lease_expires_at"] = (now + timedelta(seconds=42)).strftime("%Y-%m-%dT%H:%M:%SZ")
    patched_bytes = json.dumps(snap_obj).encode("utf-8")
    snap_path.write_bytes(patched_bytes)
    snap_ptr["snapshot_sha256"] = hashlib.sha256(patched_bytes).hexdigest()
    (hub / "active_generation.json").write_text(json.dumps(snap_ptr), encoding="utf-8")
    q_early_exp = query_hub(hub, now=now + timedelta(seconds=45))
    assert "src-1" in q_early_exp.projects["proj-a"].lease_unknown_or_expired_ids

    # Mismatched row-map key (`PROSE KEY` != `src-1`) fails HubQueryError!
    snap_obj["rows"]["PROSE KEY"] = snap_obj["rows"].pop("src-1")
    bad_key_bytes = json.dumps(snap_obj).encode("utf-8")
    snap_path.write_bytes(bad_key_bytes)
    snap_ptr["snapshot_sha256"] = hashlib.sha256(bad_key_bytes).hexdigest()
    (hub / "active_generation.json").write_text(json.dumps(snap_ptr), encoding="utf-8")
    with pytest.raises(HubQueryError, match="mismatches embedded bead id"):
        query_hub(hub, now=now + timedelta(seconds=45))

    # M3: Deleting active_generation.json while health reports gen > 0 fails BOTH reader AND writer (never resets gen to 0/1!)
    (hub / "active_generation.json").unlink()
    with pytest.raises(HubQueryError, match="missing despite health"):
        query_hub(hub, now=now + timedelta(seconds=50))
    with pytest.raises(HubStoreSafetyError, match="inconsistent prior hub state"):
        sync_hub(hub, [HubSourceSpec(logical_key="proj-a", root_path=str(src))], env={}, now=now + timedelta(seconds=50))
    assert json.loads((hub / "health.json").read_text(encoding="utf-8"))["last_verified_generation"] == 2
