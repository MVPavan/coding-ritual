"""Tests for cos.worktree 3-class asset setup, Lead pre-flight sentinel, and safe teardown."""

from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

from cos.worktree import (
    WorktreeAssetPolicy,
    WorktreePolicyError,
    safe_teardown_worktree,
    setup_worktree_assets,
    verify_worktree_preflight,
)
from tests.cos.probes.conftest import (
    init_git_repo,
    make_sanitized_env,
    run,
    sha256_file,
)


def _make_readonly_tree(root: Path) -> None:
    for p in sorted(root.rglob("*"), reverse=True):
        if p.is_file():
            p.chmod(0o444)
        elif p.is_dir():
            p.chmod(0o555)
    root.chmod(0o555)


def _make_writable_tree(root: Path) -> None:
    if root.exists():
        root.chmod(0o755)
        for p in sorted(root.rglob("*")):
            if p.is_dir():
                p.chmod(0o755)
            elif p.is_file():
                p.chmod(0o644)


def _make_repo_and_worktree(
    tmp_path: Path, *, readonly_corpus: bool = True
) -> tuple[Path, Path, dict[str, str], WorktreeAssetPolicy, Path]:
    fake_home = tmp_path / "home"
    fake_home.mkdir()
    env = make_sanitized_env(fake_home)
    main = tmp_path / "main-repo"
    init_git_repo(main, env)
    (main / ".gitignore").write_text(
        "*.gate.lock*\nscratchpad/\ndatasets/\n.cache-local/\n.env.local\n.cos-worktree-setup.json\nignored_out/\n",
        encoding="utf-8",
    )
    run(["git", "add", ".gitignore"], cwd=main, env=env)
    run(["git", "commit", "-q", "-m", "gitignore"], cwd=main, env=env)

    corpus_dir = main / "datasets" / "corpus"
    corpus_dir.mkdir(parents=True)
    corpus_file = corpus_dir / "corpus.bin"
    corpus_file.write_bytes(b"immutable-corpus-bytes-123456")
    if readonly_corpus:
        _make_readonly_tree(corpus_dir)
    (main / ".env.local").write_text("TEST_MODE=1\n", encoding="utf-8")

    wt = tmp_path / "wt-1"
    run(["git", "worktree", "add", "-q", "-b", "wt-branch", str(wt)], cwd=main, env=env)
    policy = WorktreeAssetPolicy(
        immutable_shared_links={"datasets/corpus": "datasets/corpus"},
        mutable_per_worktree=(".cache-local",),
        authorized_local_configs=(".env.local",),
        ephemeral_ignored_prefixes=("scratchpad/",),
    )
    return main, wt, env, policy, corpus_file


def test_setup_preflight_and_clean_teardown_preserves_shared_target(tmp_path: Path) -> None:
    main, wt, env, policy, corpus_file = _make_repo_and_worktree(tmp_path)
    try:
        orig_sha = sha256_file(corpus_file)

        # Before setup runs, Lead pre-flight MUST refuse (live 0W mitigation!)
        with pytest.raises(WorktreePolicyError, match="setup sentinel"):
            verify_worktree_preflight(main, wt, policy)

        setup_worktree_assets(main, wt, policy)
        data = verify_worktree_preflight(main, wt, policy)
        assert data["setup_status"] == "ok"

        assert os.stat(wt / "datasets" / "corpus" / "corpus.bin").st_ino == os.stat(corpus_file).st_ino
        assert (wt / ".cache-local").is_dir() and not (wt / ".cache-local").is_symlink()
        assert (wt / ".env.local").read_text(encoding="utf-8") == "TEST_MODE=1\n"

        (wt / "scratchpad").mkdir(exist_ok=True)
        (wt / "scratchpad" / "tmp.log").write_text("ephemeral\n", encoding="utf-8")

        safe_teardown_worktree(main, wt, policy, active_users_probe=lambda: (), base_ref="main", env=env)
        assert not wt.exists()
        assert corpus_file.exists() and sha256_file(corpus_file) == orig_sha
    finally:
        _make_writable_tree(main / "datasets" / "corpus")


def test_setup_refuses_overlap_writable_target_symlink_sentinel_and_preserves_collision(tmp_path: Path) -> None:
    main, wt, env, policy, _corpus = _make_repo_and_worktree(tmp_path, readonly_corpus=False)
    try:
        # C11-3: writable immutable target refused
        with pytest.raises(WorktreePolicyError, match="writable"):
            setup_worktree_assets(main, wt, policy)
        _make_readonly_tree(main / "datasets" / "corpus")

        # C11-3: overlapping immutable + mutable classes refused
        overlap_policy = WorktreeAssetPolicy(
            immutable_shared_links={"datasets/corpus": "datasets/corpus"},
            mutable_per_worktree=("datasets/corpus/cache",),
        )
        with pytest.raises(WorktreePolicyError, match="policy overlap"):
            setup_worktree_assets(main, wt, overlap_policy)

        # C11-2: pre-existing .env.local collision fails setup AND teardown refuses without deleting it
        preexisting = wt / ".env.local"
        preexisting.write_text("SECRET_PREEXISTING=1\n", encoding="utf-8")
        with pytest.raises(WorktreePolicyError, match="setup collision"):
            setup_worktree_assets(main, wt, policy)
        with pytest.raises(WorktreePolicyError, match="setup sentinel"):
            safe_teardown_worktree(main, wt, policy, active_users_probe=lambda: (), env=env)
        assert preexisting.read_text(encoding="utf-8") == "SECRET_PREEXISTING=1\n"
        preexisting.unlink()

        # C11-2: pre-existing symlink sentinel fails without overwriting external target
        ext_target = tmp_path / "external-sentinel.json"
        ext_target.write_text("UNTAMPERED", encoding="utf-8")
        os.symlink(str(ext_target), wt / policy.setup_sentinel_rel)
        with pytest.raises(WorktreePolicyError, match="symlink"):
            setup_worktree_assets(main, wt, policy)
        assert ext_target.read_text(encoding="utf-8") == "UNTAMPERED"
        (wt / policy.setup_sentinel_rel).unlink()

        # C11-3: forged minimal sentinel missing policy keys refused by preflight
        (wt / policy.setup_sentinel_rel).write_text(
            json.dumps({"setup_status": "ok", "main_repo": str(main.resolve())}),
            encoding="utf-8",
        )
        with pytest.raises(WorktreePolicyError, match="trusted setup manifest"):
            verify_worktree_preflight(main, wt, policy)
    finally:
        _make_writable_tree(main / "datasets" / "corpus")


def test_teardown_refuses_symlink_ancestor_escape_locked_worktree_and_dynamic_users(tmp_path: Path) -> None:
    main, wt, env, _policy, corpus_file = _make_repo_and_worktree(tmp_path)
    try:
        orig_sha = sha256_file(corpus_file)
        nested_policy = WorktreeAssetPolicy(
            immutable_shared_links={"datasets/corpus": "datasets/corpus"},
            mutable_per_worktree=("scratchpad/cache",),
            authorized_local_configs=(".env.local",),
            ephemeral_ignored_prefixes=("scratchpad/",),
        )
        setup_worktree_assets(main, wt, nested_policy)

        # C11-1 BLOCKER: replacing scratchpad with symlink to external dir MUST NOT delete external dir!
        external_dir = tmp_path / "external-precious"
        (external_dir / "cache").mkdir(parents=True)
        precious = external_dir / "cache" / "keep.txt"
        precious.write_text("DO_NOT_DELETE", encoding="utf-8")

        def swap_to_symlink() -> None:
            import shutil

            shutil.rmtree(wt / "scratchpad")
            os.symlink(str(external_dir), wt / "scratchpad")

        with pytest.raises(WorktreePolicyError, match="symlink"):
            safe_teardown_worktree(
                main,
                wt,
                nested_policy,
                active_users_probe=lambda: (),
                env=env,
                pre_remove_hook=swap_to_symlink,
            )
        assert precious.read_text(encoding="utf-8") == "DO_NOT_DELETE"
        # Restore real scratchpad/cache
        (wt / "scratchpad").unlink()
        (wt / "scratchpad" / "cache").mkdir(parents=True)

        # C11-4: git worktree lock refused BEFORE any deletion
        run(["git", "worktree", "lock", str(wt)], cwd=main, env=env)
        with pytest.raises(WorktreePolicyError, match="locked"):
            safe_teardown_worktree(main, wt, nested_policy, active_users_probe=lambda: (), env=env)
        assert (wt / "datasets" / "corpus").is_symlink()
        run(["git", "worktree", "unlock", str(wt)], cwd=main, env=env)

        # C11-4: dynamic active_users_probe returning a late user on second pass refuses
        calls = {"n": 0}

        def dynamic_probe() -> list[str]:
            calls["n"] += 1
            return [] if calls["n"] == 1 else ["late-agent"]

        with pytest.raises(WorktreePolicyError, match="active worktree users"):
            safe_teardown_worktree(main, wt, nested_policy, active_users_probe=dynamic_probe, env=env)
        assert (wt / "datasets" / "corpus").is_symlink()

        # Clean teardown succeeds and preserves immutable target
        safe_teardown_worktree(main, wt, nested_policy, active_users_probe=lambda: (), env=env)
        assert not wt.exists()
        assert sha256_file(corpus_file) == orig_sha
    finally:
        _make_writable_tree(main / "datasets" / "corpus")
