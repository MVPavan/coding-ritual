"""Phase 0A offline identity/discovery, A->B->A stability controls, and write-ahead cleanup reconciler tests."""

from __future__ import annotations

import json
import shutil
import threading
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pytest

from .conftest import init_git_repo, run, sha256_bytes, sha256_file

# ---------------------------------------------------------------------------
# 0A: Identity & discovery resolver (nested, linked, global-plugin, self-repo, conflicting role)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class ResolvedIdentity:
    checkout_root: Path
    common_git_dir: Path
    root_commit_sha: str
    head_sha: str
    policy_digest: str
    tool_boundary: str
    role_precedence_applied: bool


def _git_root_commit(repo: Path, env: dict[str, str]) -> str:
    commits = run(["git", "rev-list", "--max-parents=0", "HEAD"], cwd=repo, env=env).stdout.splitlines()
    if not commits:
        raise RuntimeError(f"no root commit in {repo}")
    return commits[0].strip()


def resolve_project_identity(
    cwd: Path,
    env: dict[str, str],
    *,
    role: str,
    control_policy_path: Path | None = None,
    worker_role_precedence_header: bool = False,
    self_modifying: bool = False,
) -> ResolvedIdentity:
    """Resolve authoritative project identity, policy digest, and tool boundary strictly from target checkout."""
    checkout_root = Path(run(["git", "rev-parse", "--show-toplevel"], cwd=cwd, env=env).stdout.strip()).resolve()
    common_git_raw = run(["git", "rev-parse", "--git-common-dir"], cwd=cwd, env=env).stdout.strip()
    common_git_dir = (cwd / common_git_raw).resolve() if not Path(common_git_raw).is_absolute() else Path(common_git_raw).resolve()
    head_sha = run(["git", "rev-parse", "HEAD"], cwd=checkout_root, env=env).stdout.strip()
    root_commit_sha = _git_root_commit(checkout_root, env)

    if self_modifying:
        if control_policy_path is None or not control_policy_path.is_file():
            raise PermissionError("self-modification requires an explicit previously approved control policy")
        if not worker_role_precedence_header:
            raise PermissionError("self-modification requires worker role-precedence header demoting repo supervisor rules")
        policy_path = control_policy_path
    else:
        policy_path = checkout_root / "AGENTS.md"
        if not policy_path.is_file():
            raise FileNotFoundError(f"missing project policy at {policy_path}")

    policy_text = policy_path.read_text(encoding="utf-8")
    if role == "worker" and "SUPERVISOR_AUTHORITY" in policy_text and not worker_role_precedence_header:
        raise PermissionError("conflicting supervisor instructions require worker role-precedence demotion header")

    tool_boundary = "readonly-scout" if role == "scout" else ("worker-restricted" if role == "worker" else "lead-assigned")
    return ResolvedIdentity(
        checkout_root=checkout_root,
        common_git_dir=common_git_dir,
        root_commit_sha=root_commit_sha,
        head_sha=head_sha,
        policy_digest=sha256_bytes(policy_text.encode("utf-8")),
        tool_boundary=tool_boundary,
        role_precedence_applied=worker_role_precedence_header,
    )


def test_0a_identity_resolution_across_all_five_topology_cases(tmp_path: Path, sanitized_env: dict[str, str]) -> None:
    # 1. Nested checkouts with unrelated histories & identical filenames
    outer = tmp_path / "outer"
    outer_env = {**sanitized_env, "GIT_AUTHOR_DATE": "2026-01-01T00:00:00Z", "GIT_COMMITTER_DATE": "2026-01-01T00:00:00Z"}
    init_git_repo(outer, outer_env)
    (outer / "AGENTS.md").write_text("# OUTER POLICY\n", encoding="utf-8")
    (outer / "app.py").write_text("VALUE = 'outer'\n", encoding="utf-8")
    run(["git", "add", "AGENTS.md", "app.py"], cwd=outer, env=outer_env)
    run(["git", "commit", "-q", "-m", "outer policy"], cwd=outer, env=outer_env)

    inner = outer / "nested_child"
    inner_env = {**sanitized_env, "GIT_AUTHOR_DATE": "2026-02-02T00:00:00Z", "GIT_COMMITTER_DATE": "2026-02-02T00:00:00Z"}
    init_git_repo(inner, inner_env)
    (inner / "AGENTS.md").write_text("# INNER POLICY\n", encoding="utf-8")
    (inner / "app.py").write_text("VALUE = 'inner'\n", encoding="utf-8")
    run(["git", "add", "AGENTS.md", "app.py"], cwd=inner, env=inner_env)
    run(["git", "commit", "-q", "-m", "inner policy"], cwd=inner, env=inner_env)

    id_outer = resolve_project_identity(outer, sanitized_env, role="scout")
    id_inner = resolve_project_identity(inner, sanitized_env, role="scout")
    assert id_outer.root_commit_sha != id_inner.root_commit_sha
    assert id_inner.checkout_root == inner.resolve()
    assert id_inner.policy_digest == sha256_file(inner / "AGENTS.md")
    assert id_inner.policy_digest != id_outer.policy_digest
    assert id_inner.tool_boundary == "readonly-scout"

    # 2. Linked worktree shares common_git_dir + root_commit_sha with inner, distinct checkout_root
    wt = tmp_path / "inner-wt"
    run(["git", "worktree", "add", "-q", "-b", "wt-branch", str(wt), "main"], cwd=inner, env=sanitized_env)
    id_wt = resolve_project_identity(wt, sanitized_env, role="lead")
    assert id_wt.checkout_root == wt.resolve()
    assert id_wt.common_git_dir == id_inner.common_git_dir
    assert id_wt.root_commit_sha == id_inner.root_commit_sha
    assert id_wt.tool_boundary == "lead-assigned"

    # 3. Global plugin directory present in fake HOME does NOT override project-local policy digest
    global_plugin = Path(sanitized_env["HOME"]) / ".claude" / "skills" / "global-override"
    global_plugin.mkdir(parents=True)
    (global_plugin / "AGENTS.md").write_text("# GLOBAL OVERRIDE\n", encoding="utf-8")
    id_with_global = resolve_project_identity(inner, sanitized_env, role="scout")
    assert id_with_global.policy_digest == sha256_file(inner / "AGENTS.md")

    # 4 & 5. Self-repo & conflicting supervisor/worker role guards
    sup_repo = tmp_path / "supervisor-repo"
    init_git_repo(sup_repo, sanitized_env)
    (sup_repo / "AGENTS.md").write_text("# SUPERVISOR_AUTHORITY: manage all repos\n", encoding="utf-8")
    run(["git", "add", "AGENTS.md"], cwd=sup_repo, env=sanitized_env)
    run(["git", "commit", "-q", "-m", "supervisor policy"], cwd=sup_repo, env=sanitized_env)

    control_policy = tmp_path / "approved-control-policy.md"
    control_policy.write_text("# APPROVED CONTROL POLICY v1\n", encoding="utf-8")

    # Conflicting worker role without demotion header -> refused
    with pytest.raises(PermissionError, match="conflicting supervisor"):
        resolve_project_identity(sup_repo, sanitized_env, role="worker", worker_role_precedence_header=False)

    # Self-modification without control policy or without demotion header -> refused
    with pytest.raises(PermissionError, match="control policy"):
        resolve_project_identity(sup_repo, sanitized_env, role="worker", self_modifying=True, worker_role_precedence_header=True)
    with pytest.raises(PermissionError, match="role-precedence"):
        resolve_project_identity(sup_repo, sanitized_env, role="worker", self_modifying=True, control_policy_path=control_policy, worker_role_precedence_header=False)

    # Valid self-modification with approved control policy + demotion header -> binds to control digest
    id_self = resolve_project_identity(
        sup_repo,
        sanitized_env,
        role="worker",
        self_modifying=True,
        control_policy_path=control_policy,
        worker_role_precedence_header=True,
    )
    assert id_self.policy_digest == sha256_file(control_policy)
    assert id_self.policy_digest != sha256_file(sup_repo / "AGENTS.md")
    assert id_self.role_precedence_applied is True
    assert id_self.tool_boundary == "worker-restricted"


# ---------------------------------------------------------------------------
# 0A: Endpoint drift + cleanly separated A -> B -> A defenses
# ---------------------------------------------------------------------------


def independent_working_tree_digest(repo: Path, env: dict[str, str]) -> dict[str, Any]:
    """Independent before/after Git status and dirty/untracked content digest (never scout self-report)."""
    head = run(["git", "rev-parse", "HEAD"], cwd=repo, env=env).stdout.strip()
    porcelain = run(["git", "status", "--porcelain=v1", "-uall"], cwd=repo, env=env).stdout.splitlines()
    file_hashes: dict[str, str] = {}
    for line in porcelain:
        if len(line) < 4:
            continue
        rel = line[3:].strip()
        p = repo / rel
        if p.is_file():
            file_hashes[rel] = sha256_file(p)
        else:
            file_hashes[rel] = "<missing-or-dir>"
    return {"head": head, "status": sorted(porcelain), "dirty_digests": file_hashes}


class WriteLeaseBlockedError(RuntimeError):
    """Raised when a mutable writer attempts to write while a coordinated read lease is active."""


class CoordinatedReadLease:
    """Prevents concurrent mutable writers while a shared-checkout scout holds an active read lease."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._active_readers = 0

    def acquire_read(self) -> None:
        with self._lock:
            self._active_readers += 1

    def release_read(self) -> None:
        with self._lock:
            self._active_readers = max(0, self._active_readers - 1)

    def assert_writable(self) -> None:
        with self._lock:
            if self._active_readers > 0:
                raise WriteLeaseBlockedError("cannot mutate checkout while coordinated read lease is held")


def test_0a_endpoint_drift_and_separated_aba_defenses(tmp_path: Path, sanitized_env: dict[str, str]) -> None:
    repo = tmp_path / "p0a-stability"
    init_git_repo(repo, sanitized_env)
    target = repo / "config.txt"
    target.write_text("STATE_A\n", encoding="utf-8")
    run(["git", "add", "config.txt"], cwd=repo, env=sanitized_env)
    run(["git", "commit", "-q", "-m", "add config"], cwd=repo, env=sanitized_env)

    # 1. Endpoint-drift control: post-read dirty mutation caught even if scout claims dirty=False
    before = independent_working_tree_digest(repo, sanitized_env)
    target.write_text("STATE_DRIFTED\n", encoding="utf-8")
    after = independent_working_tree_digest(repo, sanitized_env)
    assert before != after, "independent working-tree digest must detect endpoint drift"
    target.write_text("STATE_A\n", encoding="utf-8")

    # 2. Positive control: endpoint-only digest MISSES transient A -> B -> A during active read
    ep_before = independent_working_tree_digest(repo, sanitized_env)
    authorized_digest_a = sha256_file(target)
    target.write_text("STATE_B_TRANSIENT\n", encoding="utf-8")
    observed_bytes = target.read_bytes()
    target.write_text("STATE_A\n", encoding="utf-8")
    ep_after = independent_working_tree_digest(repo, sanitized_env)
    assert ep_before == ep_after, "positive control: endpoint digests match across A -> B -> A"
    assert observed_bytes == b"STATE_B_TRANSIENT\n"

    # Defense A — Consumed-byte SHA-256 verification catches reading B during A -> B -> A as stale_input
    consumed_status = "ok" if sha256_bytes(observed_bytes) == authorized_digest_a else "stale_input"
    assert consumed_status == "stale_input"

    # Defense B — Coordinated read lease PREVENTS the concurrent writer from mutating during read
    lease = CoordinatedReadLease()
    lease.acquire_read()
    try:
        with pytest.raises(WriteLeaseBlockedError):
            lease.assert_writable()
        clean_bytes = target.read_bytes()
        assert sha256_bytes(clean_bytes) == authorized_digest_a
    finally:
        lease.release_read()
    lease.assert_writable()  # writable again once lease released

    # Defense C — Immutable authorized snapshot isolates reader even while live checkout mutates A -> B -> A
    snap_dir = tmp_path / "immutable-snap"
    snap_dir.mkdir()
    archive = run(["git", "archive", "--format=tar", "HEAD"], cwd=repo, env=sanitized_env)
    # Extract via git show for zero external tar assumptions
    snap_file = snap_dir / "config.txt"
    snap_file.write_bytes(run(["git", "show", "HEAD:config.txt"], cwd=repo, env=sanitized_env).stdout.encode("utf-8"))
    assert archive.returncode == 0
    target.write_text("STATE_B_LIVE\n", encoding="utf-8")
    assert snap_file.read_bytes() == b"STATE_A\n"
    assert sha256_file(snap_file) == authorized_digest_a
    target.write_text("STATE_A\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# Write-ahead disposable-cleanup reconciler + creation-to-persistence interruption control
# ---------------------------------------------------------------------------


@dataclass
class MockT3Store:
    projects: dict[str, dict[str, Any]] = field(default_factory=dict)
    threads: dict[str, dict[str, Any]] = field(default_factory=dict)
    _seq: int = 0

    def create_project(self, *, title: str, workspace_root: str) -> str:
        self._seq += 1
        pid = f"proj-{self._seq}"
        self.projects[pid] = {"id": pid, "title": title, "workspaceRoot": workspace_root}
        return pid

    def launch_thread(self, *, project_id: str, title: str, client_request_id: str) -> str:
        for existing in self.threads.values():
            if existing["clientRequestId"] == client_request_id:
                return str(existing["id"])
        self._seq += 1
        tid = f"thread-{self._seq}"
        self.threads[tid] = {
            "id": tid,
            "projectId": project_id,
            "title": title,
            "clientRequestId": client_request_id,
            "pinned": True,
            "archived": False,
        }
        return tid

    def list_projects(self) -> list[dict[str, Any]]:
        return list(self.projects.values())

    def list_threads(self) -> list[dict[str, Any]]:
        return list(self.threads.values())

    def archive_and_unpin_thread(self, thread_id: str) -> None:
        if thread_id in self.threads:
            self.threads[thread_id]["pinned"] = False
            self.threads[thread_id]["archived"] = True

    def delete_project(self, project_id: str, *, force: bool = True) -> None:
        if not force:
            raise ValueError("force required for nonempty project")
        self.projects.pop(project_id, None)
        for tid in [t for t, rec in self.threads.items() if rec["projectId"] == project_id]:
            self.threads.pop(tid, None)


class DisposableReconciler:
    """Write-ahead intent ledger & ownership-verified reconciler for disposable Phase 0 T3 resources."""

    def __init__(self, manifest_path: Path, store: MockT3Store) -> None:
        self.manifest_path = manifest_path
        self.store = store

    def _read(self) -> list[dict[str, Any]]:
        if not self.manifest_path.exists():
            return []
        return list(json.loads(self.manifest_path.read_text(encoding="utf-8")))

    def _write(self, records: list[dict[str, Any]]) -> None:
        self.manifest_path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.manifest_path.with_suffix(".tmp")
        tmp.write_text(json.dumps(records, indent=2), encoding="utf-8")
        tmp.replace(self.manifest_path)

    def record_write_ahead_intent(
        self,
        *,
        run_id: str,
        title_prefix: str,
        workspace_root: Path,
        client_request_id: str,
    ) -> None:
        records = self._read()
        records.append(
            {
                "run_id": run_id,
                "title_prefix": title_prefix,
                "workspace_root": str(workspace_root.resolve()),
                "client_request_id": client_request_id,
                "project_id": None,
                "thread_id": None,
                "cleaned": False,
            }
        )
        self._write(records)

    def reconcile_and_cleanup(self, run_id: str) -> dict[str, int]:
        records = self._read()
        removed_threads = 0
        removed_projects = 0
        removed_dirs = 0

        for rec in records:
            if rec["run_id"] != run_id or rec["cleaned"]:
                continue
            prefix = str(rec["title_prefix"])
            intended_root = str(rec["workspace_root"])
            client_req_id = str(rec["client_request_id"])

            # Discover owned threads by recorded ID, clientRequestId, OR title prefix
            for th in list(self.store.list_threads()):
                owned_thread = (
                    (rec["thread_id"] is not None and th["id"] == rec["thread_id"])
                    or th.get("clientRequestId") == client_req_id
                    or str(th.get("title", "")).startswith(prefix)
                )
                if owned_thread:
                    self.store.archive_and_unpin_thread(str(th["id"]))
                    removed_threads += 1

            # Discover owned projects strictly by recorded ID OR (title prefix AND intended workspace_root)
            for proj in list(self.store.list_projects()):
                owned_proj = (
                    (rec["project_id"] is not None and proj["id"] == rec["project_id"])
                    or (
                        str(proj.get("title", "")).startswith(prefix)
                        and str(proj.get("workspaceRoot", "")) == intended_root
                    )
                )
                if owned_proj:
                    self.store.delete_project(str(proj["id"]), force=True)
                    removed_projects += 1

            root_path = Path(intended_root)
            if root_path.exists():
                shutil.rmtree(root_path)
                removed_dirs += 1

            rec["cleaned"] = True

        self._write(records)
        return {
            "removed_threads": removed_threads,
            "removed_projects": removed_projects,
            "removed_dirs": removed_dirs,
        }

    def residual_owned_resources(self, run_id: str) -> list[str]:
        residuals: list[str] = []
        for rec in self._read():
            if rec["run_id"] != run_id:
                continue
            prefix = str(rec["title_prefix"])
            intended_root = str(rec["workspace_root"])
            client_req_id = str(rec["client_request_id"])
            for proj in self.store.list_projects():
                if str(proj.get("title", "")).startswith(prefix) or str(proj.get("workspaceRoot", "")) == intended_root:
                    residuals.append(f"project:{proj['id']}")
            for th in self.store.list_threads():
                if th.get("clientRequestId") == client_req_id or str(th.get("title", "")).startswith(prefix):
                    residuals.append(f"thread:{th['id']}")
            if Path(intended_root).exists():
                residuals.append(f"dir:{intended_root}")
        return residuals


def test_write_ahead_cleanup_reconciler_handles_creation_to_persistence_crash(tmp_path: Path) -> None:
    store = MockT3Store()
    # Non-owned pre-existing project & thread MUST NEVER be touched
    foreign_pid = store.create_project(title="production-repo", workspace_root=str(tmp_path / "prod-keep"))
    foreign_tid = store.launch_thread(project_id=foreign_pid, title="Production Lead", client_request_id="prod-req-1")

    manifest = tmp_path / "active-disposables.json"
    reconciler = DisposableReconciler(manifest, store)
    disp_root = tmp_path / "cos-p0-disp-run1"
    disp_root.mkdir()
    (disp_root / "marker.txt").write_text("disposable\n", encoding="utf-8")

    # 1. Persist write-ahead intent BEFORE creation
    run_id = "run-c0-crash-test"
    prefix = f"cos-p0-{run_id}"
    req_id = f"req-{run_id}-thread1"
    reconciler.record_write_ahead_intent(
        run_id=run_id,
        title_prefix=prefix,
        workspace_root=disp_root,
        client_request_id=req_id,
    )

    # 2. Simulate creation succeeding in T3, followed by crash BEFORE response IDs are persisted
    orphan_pid = store.create_project(title=f"{prefix}-proj", workspace_root=str(disp_root.resolve()))
    orphan_tid = store.launch_thread(project_id=orphan_pid, title=f"{prefix}-thread", client_request_id=req_id)
    assert orphan_pid in store.projects and orphan_tid in store.threads

    # Manifest still has project_id=None, thread_id=None due to simulated crash
    raw_manifest = json.loads(manifest.read_text(encoding="utf-8"))
    assert raw_manifest[0]["project_id"] is None and raw_manifest[0]["thread_id"] is None

    # 3. Restart reconciler discovers & removes ONLY owned orphaned resources; foreign resources untouched
    summary = reconciler.reconcile_and_cleanup(run_id)
    assert summary["removed_threads"] == 1
    assert summary["removed_projects"] == 1
    assert summary["removed_dirs"] == 1
    assert reconciler.residual_owned_resources(run_id) == []
    assert foreign_pid in store.projects and foreign_tid in store.threads
