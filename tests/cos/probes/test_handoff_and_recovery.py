"""Phase 0D handoff, candidate tree reconstruction, owner correction, and crash/ambiguous-outcome recovery tests."""

from __future__ import annotations

import os
import stat
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pytest

from .conftest import init_beads_repo, init_git_repo, make_sanitized_env, run

# ---------------------------------------------------------------------------
# 1. Candidate tree reconstruction (modes, additions, deletions -> identical reviewer/integrator tree)
# ---------------------------------------------------------------------------


def snapshot_candidate_tree(repo: Path, env: dict[str, str]) -> str:
    """Write a detached temporary git index reflecting working tree (modes, additions, deletions) -> tree SHA."""
    tmp_index = repo / ".git" / "cos-candidate-index.tmp"
    idx_env = {**env, "GIT_INDEX_FILE": str(tmp_index)}
    try:
        if tmp_index.exists():
            tmp_index.unlink()
        run(["git", "read-tree", "HEAD"], cwd=repo, env=idx_env)
        run(["git", "add", "-A"], cwd=repo, env=idx_env)
        return run(["git", "write-tree"], cwd=repo, env=idx_env).stdout.strip()
    finally:
        if tmp_index.exists():
            tmp_index.unlink()


def test_0d_candidate_tree_reconstruction_preserves_modes_and_matches_integrator(
    tmp_path: Path, sanitized_env: dict[str, str]
) -> None:
    repo = tmp_path / "p0d-tree"
    init_git_repo(repo, sanitized_env)
    (repo / "obsolete.txt").write_text("old\n", encoding="utf-8")
    run(["git", "add", "obsolete.txt"], cwd=repo, env=sanitized_env)
    run(["git", "commit", "-q", "-m", "add obsolete"], cwd=repo, env=sanitized_env)

    # Candidate edits: executable script addition + file deletion + README update
    script = repo / "tool.sh"
    script.write_text("#!/usr/bin/env bash\necho ok\n", encoding="utf-8")
    script.chmod(0o755)
    (repo / "obsolete.txt").unlink()
    (repo / "README.md").write_text("# updated\n", encoding="utf-8")

    reviewer_tree = snapshot_candidate_tree(repo, sanitized_env)

    # Reconstruct candidate in an isolated integrator checkout from the exact Git tree object
    integrator_dir = tmp_path / "p0d-integrator"
    integrator_dir.mkdir()
    run(["git", "clone", "-q", str(repo), str(integrator_dir)], cwd=tmp_path, env=sanitized_env)
    # Fetch tree object via git archive from source repo into integrator working tree
    run(["git", "fetch", "-q", str(repo), reviewer_tree], cwd=integrator_dir, env=sanitized_env, check=False)
    # Use git ls-tree on source to assert executable mode 100755 & deletion are faithfully captured
    ls_tree = run(["git", "ls-tree", "-r", reviewer_tree], cwd=repo, env=sanitized_env).stdout
    assert "100755 blob" in ls_tree and "\ttool.sh" in ls_tree
    assert "obsolete.txt" not in ls_tree

    # Re-computing tree in integrator after applying exact git commit/checkout yields byte-identical tree SHA
    commit_sha = run(
        ["git", "commit-tree", reviewer_tree, "-p", "HEAD", "-m", "candidate"],
        cwd=repo,
        env=sanitized_env,
    ).stdout.strip()
    run(["git", "fetch", "-q", str(repo), commit_sha], cwd=integrator_dir, env=sanitized_env)
    run(["git", "checkout", "-q", "FETCH_HEAD"], cwd=integrator_dir, env=sanitized_env)
    integrator_tree = run(["git", "rev-parse", "HEAD^{tree}"], cwd=integrator_dir, env=sanitized_env).stdout.strip()
    assert integrator_tree == reviewer_tree
    assert bool((integrator_dir / "tool.sh").stat().st_mode & stat.S_IXUSR)
    assert not (integrator_dir / "obsolete.txt").exists()


# ---------------------------------------------------------------------------
# 2. Concurrent claimant refusal via Beads compare-and-swap guard
# ---------------------------------------------------------------------------


@pytest.mark.bd
def test_0d_concurrent_claimant_refused_by_cas_guard(tmp_path: Path, fake_home: Path) -> None:
    env_a = make_sanitized_env(fake_home, actor="lead:alpha")
    env_b = make_sanitized_env(fake_home, actor="lead:beta")
    repo = tmp_path / "p0d-cas"
    init_beads_repo(repo, "p0d", env_a)

    bid = run(["bd", "create", "Shared task", "-t", "task", "--silent"], cwd=repo, env=env_a).stdout.strip()
    assert bid
    run(["bd", "update", bid, "--claim"], cwd=repo, env=env_a)

    # Second claimant attempts CAS claim expecting unassigned/open -> MUST fail non-zero without stealing claim
    r_steal = run(["bd", "update", bid, "--claim", "--if-status", "open"], cwd=repo, env=env_b, check=False)
    assert r_steal.returncode != 0
    r_cas_assignee = run(
        ["bd", "update", bid, "--assignee", "lead:beta", "--if-assignee", "lead:nobody"],
        cwd=repo,
        env=env_b,
        check=False,
    )
    assert r_cas_assignee.returncode != 0


# ---------------------------------------------------------------------------
# 3. Owner mid-flight correction, delegate cancellation & late-receipt rejection
# ---------------------------------------------------------------------------


@dataclass
class AttemptController:
    revision: int = 1
    acked_correction_rev: int = 1
    effects_frozen: bool = False
    active_delegates: dict[str, int] = field(default_factory=dict)  # delegate_id -> revision
    cancelled_delegates: list[str] = field(default_factory=list)
    accepted_receipts: list[dict[str, Any]] = field(default_factory=list)

    def spawn_delegate(self, delegate_id: str) -> None:
        if self.effects_frozen:
            raise PermissionError("effects frozen pending correction ack")
        self.active_delegates[delegate_id] = self.revision

    def apply_owner_correction(self) -> int:
        self.effects_frozen = True
        self.revision += 1
        for did in list(self.active_delegates):
            self.cancelled_delegates.append(did)
            self.active_delegates.pop(did)
        return self.revision

    def ack_correction(self, rev: int) -> None:
        if rev != self.revision:
            raise ValueError(f"cannot ack stale revision {rev}, current is {self.revision}")
        self.acked_correction_rev = rev
        self.effects_frozen = False

    def submit_receipt(self, receipt: dict[str, Any]) -> bool:
        if self.effects_frozen:
            return False
        if receipt.get("revision") != self.revision:
            return False
        if receipt.get("acked_correction_rev") != self.revision:
            return False
        self.accepted_receipts.append(receipt)
        return True


def test_0d_owner_correction_freezes_cancels_and_rejects_late_receipts() -> None:
    ctrl = AttemptController()
    ctrl.spawn_delegate("worker-r1")

    new_rev = ctrl.apply_owner_correction()
    assert new_rev == 2
    assert ctrl.effects_frozen is True
    assert ctrl.cancelled_delegates == ["worker-r1"]
    assert ctrl.active_delegates == {}

    # Cannot spawn new work or accept receipts while frozen
    with pytest.raises(PermissionError):
        ctrl.spawn_delegate("worker-during-freeze")
    assert ctrl.submit_receipt({"revision": 1, "acked_correction_rev": 1}) is False
    assert ctrl.submit_receipt({"revision": 2, "acked_correction_rev": 2}) is False

    # Acknowledge correction revision 2 -> unfreezes, still rejects late rev-1 receipts
    ctrl.ack_correction(2)
    assert ctrl.submit_receipt({"revision": 1, "acked_correction_rev": 1}) is False
    assert ctrl.submit_receipt({"revision": 2, "acked_correction_rev": 1}) is False
    assert ctrl.submit_receipt({"revision": 2, "acked_correction_rev": 2}) is True
    assert len(ctrl.accepted_receipts) == 1


# ---------------------------------------------------------------------------
# 4 & 5. Crash before/after durable effect, lost receipt, and ambiguous-outcome `uncertain` hold
# ---------------------------------------------------------------------------


class TargetUnreadableError(RuntimeError):
    """Simulated readback outage preventing outcome verification."""


@dataclass
class MockDurableTarget:
    applied_ops: list[str] = field(default_factory=list)
    readable: bool = True

    def execute(self, operation_id: str) -> None:
        self.applied_ops.append(operation_id)

    def readback_has_op(self, operation_id: str) -> bool:
        if not self.readable:
            raise TargetUnreadableError("target readback unavailable")
        return operation_id in self.applied_ops


@dataclass
class DurableEffectRunner:
    target: MockDurableTarget
    candidate_tree: str
    state: str = "ready"
    automated_integration_enabled: bool = True
    confirmed_ops: set[str] = field(default_factory=set)

    def execute_or_reconcile(
        self,
        operation_id: str,
        *,
        authorized: bool,
        crash_before_apply: bool = False,
        crash_after_apply: bool = False,
    ) -> str:
        # Never execute or retry if target state cannot be read
        try:
            present = self.target.readback_has_op(operation_id)
        except TargetUnreadableError:
            self.state = "uncertain"
            self.automated_integration_enabled = False
            return "uncertain_hold"

        if present:
            # Confirmed already present on target -> adopt success with ZERO duplicate execution
            self.confirmed_ops.add(operation_id)
            self.state = "ready"
            return "adopted_existing"

        # Proven absent: refuse retry if authorization expired or missing
        if not authorized:
            self.state = "blocked"
            return "refused_expired_authority"

        if crash_before_apply:
            self.state = "uncertain"
            return "crashed_before_apply"

        self.target.execute(operation_id)
        if crash_after_apply:
            self.state = "uncertain"
            return "crashed_after_apply"

        self.confirmed_ops.add(operation_id)
        self.state = "ready"
        return "executed"


def test_0d_crash_before_after_lost_receipt_and_ambiguous_uncertain_recovery() -> None:
    # Case A: Crash BEFORE durable effect -> restart verifies absence + active grant -> executes once
    target_a = MockDurableTarget()
    runner_a = DurableEffectRunner(target=target_a, candidate_tree="tree-a")
    assert runner_a.execute_or_reconcile("op-1", authorized=True, crash_before_apply=True) == "crashed_before_apply"
    assert target_a.applied_ops == []
    assert runner_a.execute_or_reconcile("op-1", authorized=True) == "executed"
    assert target_a.applied_ops == ["op-1"]

    # Case B: Crash AFTER durable effect / lost receipt -> restart adopts confirmed success with ZERO duplicate
    target_b = MockDurableTarget()
    runner_b = DurableEffectRunner(target=target_b, candidate_tree="tree-b")
    assert runner_b.execute_or_reconcile("op-2", authorized=True, crash_after_apply=True) == "crashed_after_apply"
    assert target_b.applied_ops == ["op-2"]
    assert runner_b.execute_or_reconcile("op-2", authorized=True) == "adopted_existing"
    assert target_b.applied_ops == ["op-2"]

    # Case C: Ambiguous outcome (unreadable target) -> `uncertain`, candidate preserved, automated integration disabled
    target_c = MockDurableTarget(readable=False)
    runner_c = DurableEffectRunner(target=target_c, candidate_tree="tree-c-preserved")
    assert runner_c.execute_or_reconcile("op-3", authorized=True) == "uncertain_hold"
    assert runner_c.state == "uncertain"
    assert runner_c.candidate_tree == "tree-c-preserved"
    assert runner_c.automated_integration_enabled is False
    assert target_c.applied_ops == []

    # Target recovers and proves absence, BUT authorization has expired -> retry MUST be refused!
    target_c.readable = True
    assert runner_c.execute_or_reconcile("op-3", authorized=False) == "refused_expired_authority"
    assert runner_c.state == "blocked"
    assert target_c.applied_ops == []

    # Renewed current authorization + proven absence -> retry succeeds exactly once
    assert runner_c.execute_or_reconcile("op-3", authorized=True) == "executed"
    assert target_c.applied_ops == ["op-3"]
    # Any subsequent duplicate retry adopts existing with zero re-execution
    assert runner_c.execute_or_reconcile("op-3", authorized=True) == "adopted_existing"
    assert target_c.applied_ops == ["op-3"]
    assert os.environ.get("COS_UNUSED_CHECK") is None
