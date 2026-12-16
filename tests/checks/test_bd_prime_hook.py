"""The `bd-prime.sh` SessionStart hooks (Claude and its Codex copy) find `bd`."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
HOOKS = [ROOT / ".claude/hooks/bd-prime.sh", ROOT / ".codex/hooks/bd-prime.sh"]
PRIME = {"hookSpecificOutput": {"hookEventName": "SessionStart"}}


def run_hook(
    hook: Path, home: Path, *, isolate_extra_dirs: bool = False
) -> subprocess.CompletedProcess[str]:
    """Run the hook with a PATH holding only the tools it needs, never `bd`."""
    bindir = home / "sysbin"
    bindir.mkdir(exist_ok=True)
    for tool in ("bash", "cat"):
        found = shutil.which(tool)
        assert found
        (bindir / tool).symlink_to(found)
    env = {"PATH": str(bindir), "HOME": str(home), "NVM_DIR": str(home / "no-nvm")}
    if isolate_extra_dirs:
        env["BD_PRIME_EXTRA_DIRS"] = (
            f"{home}/.local/bin:{home}/bin:{home}/.cargo/bin:{home}/go/bin"
        )
    return subprocess.run(
        [str(bindir / "bash"), str(hook)],
        input="{}",
        capture_output=True,
        text=True,
        env=env,
        timeout=30,
        check=False,
    )


@pytest.mark.parametrize("hook", HOOKS, ids=lambda p: p.parent.parent.name)
def test_finds_bd_in_user_local_bin(hook: Path, tmp_path: Path) -> None:
    local = tmp_path / ".local/bin"
    local.mkdir(parents=True)
    bd = local / "bd"
    bd.write_text(
        "#!/bin/sh\n"
        '[ "$1 $2" = "prime --hook-json" ] || exit 9\n'
        f"cat <<'OUT'\n{json.dumps(PRIME)}\nOUT\n"
    )
    bd.chmod(0o755)
    res = run_hook(hook, tmp_path)
    assert res.returncode == 0, res.stderr
    assert json.loads(res.stdout) == PRIME


@pytest.mark.parametrize("hook", HOOKS, ids=lambda p: p.parent.parent.name)
def test_missing_bd_prints_one_visible_line(hook: Path, tmp_path: Path) -> None:
    res = run_hook(hook, tmp_path, isolate_extra_dirs=True)
    assert res.returncode == 0, res.stderr
    lines = res.stdout.splitlines()
    assert len(lines) == 1
    assert "bd" in lines[0] and "not found" in lines[0]
