"""Shared sanitized-environment, git, Beads 1.3.0, and fake-gh fixtures for COS Phase 0 probes."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
from pathlib import Path
from typing import Any

import pytest

REPO_ROOT = Path(__file__).resolve().parents[3]


class CollisionError(RuntimeError):
    """Raised when two source Beads databases emit the same bead ID."""


def resolve_binary(name: str) -> str:
    found = shutil.which(name)
    if found is None:
        raise RuntimeError(f"required binary not found on PATH: {name}")
    return found


def make_sanitized_env(
    fake_home: Path,
    *,
    path_override: str | None = None,
    actor: str | None = None,
) -> dict[str, str]:
    """Construct a clean environment stripped of ambient Beads/Git/GitHub overrides."""
    base_path = path_override if path_override is not None else os.environ.get("PATH", "/usr/bin:/bin")
    env: dict[str, str] = {
        "PATH": base_path,
        "HOME": str(fake_home),
        "TMPDIR": str(fake_home),
        "LANG": os.environ.get("LANG", "C.UTF-8"),
        "LC_ALL": os.environ.get("LC_ALL", "C.UTF-8"),
        "USER": "phase0",
        "BD_NO_REMOTE_ADOPT": "1",
        "NO_COLOR": "1",
        "GIT_AUTHOR_NAME": "Phase0 Probe",
        "GIT_AUTHOR_EMAIL": "phase0@example.invalid",
        "GIT_COMMITTER_NAME": "Phase0 Probe",
        "GIT_COMMITTER_EMAIL": "phase0@example.invalid",
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_GLOBAL": str(fake_home / ".gitconfig"),
    }
    if actor is not None:
        env["BEADS_ACTOR"] = actor
    return env


def run(
    cmd: list[str],
    *,
    cwd: Path,
    env: dict[str, str],
    stdin: str | None = None,
    check: bool = True,
) -> subprocess.CompletedProcess[str]:
    proc = subprocess.run(
        cmd,
        cwd=str(cwd),
        env=env,
        input=stdin,
        text=True,
        capture_output=True,
        check=False,
    )
    if check and proc.returncode != 0:
        raise RuntimeError(
            f"command failed (rc={proc.returncode}): {' '.join(cmd)}\n"
            f"cwd={cwd}\nstdout:\n{proc.stdout}\nstderr:\n{proc.stderr}"
        )
    return proc


def resolve_verified_bd_130(env: dict[str, str] | None = None) -> str:
    """Resolve `bd` and verify its exact version is 1.3.0 before any fixture executes."""
    search_path = env["PATH"] if env is not None and "PATH" in env else None
    bd_bin = shutil.which("bd", path=search_path)
    if bd_bin is None:
        raise RuntimeError("required binary `bd` not found on PATH")
    proc = subprocess.run(
        [bd_bin, "version"],
        env=env,
        text=True,
        capture_output=True,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"bd version failed (rc={proc.returncode}): {proc.stderr.strip()}")
    first_line = proc.stdout.splitlines()[0].strip() if proc.stdout.strip() else ""
    if not first_line.startswith("bd version 1.3.0"):
        raise RuntimeError(f"expected bd version 1.3.0, got: {first_line!r}")
    return bd_bin


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def tree_content_fingerprint(root: Path) -> dict[str, str]:
    """Hash every regular file's bytes under root (ignores mtime/atime metadata noise)."""
    fp: dict[str, str] = {}
    for p in sorted(root.rglob("*")):
        if p.is_file() and not p.is_symlink():
            fp[str(p.relative_to(root))] = sha256_file(p)
    return fp


def dolt_manifest_evidence(repo_or_hub: Path) -> tuple[int, str]:
    """Hash all embedded Dolt noms/manifest files; require >0 manifests so empty hashes cannot silently match."""
    dolt_root = repo_or_hub / ".beads" / "embeddeddolt"
    manifests = sorted(dolt_root.glob("*/.dolt/noms/manifest")) if dolt_root.exists() else []
    h = hashlib.sha256()
    for mf in manifests:
        h.update(str(mf.relative_to(dolt_root)).encode("utf-8"))
        h.update(b"\0")
        h.update(mf.read_bytes())
        h.update(b"\0")
    return len(manifests), h.hexdigest()


def source_fingerprint(repo: Path) -> dict[str, Any]:
    lt = repo / ".beads" / "last-touched"
    m_count, m_sha = dolt_manifest_evidence(repo)
    return {
        "last_touched_exists": lt.exists(),
        "last_touched_sha": sha256_file(lt) if lt.exists() else None,
        "manifest_count": m_count,
        "dolt_manifest_sha": m_sha,
    }


def init_git_repo(path: Path, env: dict[str, str]) -> None:
    path.mkdir(parents=True, exist_ok=True)
    run(["git", "init", "-q", "-b", "main"], cwd=path, env=env)
    (path / "README.md").write_text("# probe repo\n", encoding="utf-8")
    (path / ".gitignore").write_text("*.gate.lock*\nscratchpad/\ndatasets/\nignored_out/\n", encoding="utf-8")
    run(["git", "add", "README.md", ".gitignore"], cwd=path, env=env)
    run(["git", "commit", "-q", "-m", "init"], cwd=path, env=env)


def init_beads_repo(path: Path, prefix: str, env: dict[str, str]) -> None:
    resolve_verified_bd_130(env)
    init_git_repo(path, env)
    (path / ".beads").mkdir(parents=True, exist_ok=True)
    (path / ".beads" / "config.yaml").write_text(
        f"issue-prefix: {prefix}\nexport:\n  auto: true\n  git-add: false\n",
        encoding="utf-8",
    )
    run(
        ["bd", "init", "--non-interactive", "--prefix", prefix, "--skip-hooks", "--skip-agents"],
        cwd=path,
        env=env,
    )
    run(["bd", "config", "set", "status.custom", "review:wip"], cwd=path, env=env)


def build_isolated_shim_bin(shim_bin: Path, fake_gh_log: Path) -> Path:
    """Create a minimal PATH directory with real tools and a recording fake `gh` (no real gh)."""
    shim_bin.mkdir(parents=True, exist_ok=True)
    needed = [
        "bash",
        "sh",
        "python3",
        "git",
        "bd",
        "env",
        "dirname",
        "basename",
        "cat",
        "head",
        "tail",
        "rm",
        "mkdir",
        "tr",
        "sed",
        "awk",
        "sleep",
        "nohup",
    ]
    for tool in needed:
        real = shutil.which(tool)
        if real is not None:
            dst = shim_bin / tool
            if not dst.exists():
                os.symlink(real, dst)

    fake_gh = shim_bin / "gh"
    fake_gh.write_text(
        f"""#!{resolve_binary("python3")}
import json, os, sys
from pathlib import Path

log_path = Path({str(fake_gh_log)!r})
with log_path.open("a", encoding="utf-8") as fh:
    fh.write(json.dumps({{"argv": sys.argv[1:], "cwd": os.getcwd()}}) + "\\n")

args = sys.argv[1:]
joined = " ".join(args)
if "api" in args and "user" in joined:
    print(json.dumps({{"login": "phase0-bot"}}))
    sys.exit(0)
if "api" in args and "graphql" in args:
    print(json.dumps({{"data": {{"repository": {{"id": "R_PHASE0_NODE", "issues": {{"nodes": [], "pageInfo": {{"hasNextPage": False}}}}, "pullRequests": {{"nodes": [], "pageInfo": {{"hasNextPage": False}}}}}}, "viewer": {{"login": "phase0-bot"}}}}}}))
    sys.exit(0)
print(json.dumps({{"login": "phase0-bot", "id": "R_PHASE0_NODE"}}))
sys.exit(0)
""",
        encoding="utf-8",
    )
    fake_gh.chmod(0o755)
    return shim_bin


def parse_jsonl(path: Path) -> dict[str, dict[str, Any]]:
    return {
        row["id"]: row
        for row in (
            json.loads(line)
            for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip()
        )
    }


def export_beads_rows(db_root: Path, env: dict[str, str], *, readonly: bool = True) -> dict[str, dict[str, Any]]:
    args = ["bd"] + (["--readonly"] if readonly else []) + ["--directory", str(db_root), "export"]
    out = run(args, cwd=db_root, env=env).stdout
    return {r["id"]: r for r in (json.loads(line) for line in out.splitlines() if line.strip())}


@pytest.fixture
def fake_home(tmp_path: Path) -> Path:
    home = tmp_path / "home"
    home.mkdir()
    return home


@pytest.fixture
def sanitized_env(fake_home: Path) -> dict[str, str]:
    return make_sanitized_env(fake_home)
