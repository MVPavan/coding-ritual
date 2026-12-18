"""Regression tests for harness_lifecycle/beads/bd-cli-reference.py error exits and bd 1.3.0 parsing."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

from tests.cos.probes.conftest import make_sanitized_env, resolve_verified_bd_130
from tests.cos.test_public_hygiene import scan_paths

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT_PATH = REPO_ROOT / "harness_lifecycle" / "beads" / "bd-cli-reference.py"


def _write_fake_bd(tmp_path: Path, body: str) -> Path:
    fake = tmp_path / "fake-bd"
    fake.write_text(f"#!{sys.executable}\n{body}\n", encoding="utf-8")
    fake.chmod(0o755)
    return fake


def _run_generator(bd_bin: Path | str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT_PATH), str(bd_bin)],
        capture_output=True,
        text=True,
        check=False,
    )


def test_root_help_failure_exits_nonzero_with_diagnostic(tmp_path: Path) -> None:
    fake_bd = _write_fake_bd(
        tmp_path,
        """
import sys
sys.stderr.write("fatal: broken root help\\n")
sys.exit(1)
""",
    )
    proc = _run_generator(fake_bd)
    assert proc.returncode != 0
    assert "Traceback" not in proc.stderr
    assert "--help" in proc.stderr and "rc=1" in proc.stderr


def test_partial_crawl_second_child_failure_exits_nonzero_with_diagnostic(tmp_path: Path) -> None:
    fake_bd = _write_fake_bd(
        tmp_path,
        """
import sys
args = sys.argv[1:]
if args == ["--help"]:
    print("Root desc\\n\\nUsage:\\n  bd [command]\\n\\nAvailable Commands:\\n  good   Healthy child\\n  bad    Broken child\\n")
    sys.exit(0)
if args == ["good", "--help"]:
    print("Good child\\n\\nUsage:\\n  bd good [flags]\\n\\nGlobal Flags:\\n  -v, --verbose   Verbose output\\n")
    sys.exit(0)
if args == ["bad", "--help"]:
    sys.stderr.write("child boom\\n")
    sys.exit(2)
if args == ["version"]:
    print("bd version 1.3.0 (fake)")
    sys.exit(0)
sys.exit(1)
""",
    )
    proc = _run_generator(fake_bd)
    assert proc.returncode != 0
    assert "Traceback" not in proc.stderr
    assert "bad" in proc.stderr and "rc=2" in proc.stderr


def test_version_failure_exits_nonzero_with_diagnostic(tmp_path: Path) -> None:
    fake_bd = _write_fake_bd(
        tmp_path,
        """
import sys
args = sys.argv[1:]
if args == ["--help"]:
    print("Root desc\\n\\nUsage:\\n  bd [command]\\n\\nAvailable Commands:\\n  good   Healthy child\\n")
    sys.exit(0)
if args == ["good", "--help"]:
    print("Good child\\n\\nUsage:\\n  bd good [flags]\\n\\nGlobal Flags:\\n  -v, --verbose   Verbose output\\n")
    sys.exit(0)
if args == ["version"]:
    sys.stderr.write("version lookup crashed\\n")
    sys.exit(3)
sys.exit(1)
""",
    )
    proc = _run_generator(fake_bd)
    assert proc.returncode != 0
    assert "Traceback" not in proc.stderr
    assert "version" in proc.stderr and "rc=3" in proc.stderr


@pytest.mark.bd
def test_real_bd_130_cli_reference_generates_clean_markdown(tmp_path: Path) -> None:
    fake_home = tmp_path / "home"
    fake_home.mkdir()
    env = make_sanitized_env(fake_home)
    bd_bin = resolve_verified_bd_130(env)
    proc = subprocess.run(
        [sys.executable, str(SCRIPT_PATH), bd_bin],
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, f"generator failed: {proc.stderr}"
    assert proc.stdout.startswith("# bd CLI reference — bd version 1.3.0")
    assert "## Command tree" in proc.stdout
    assert "## Global flags" in proc.stdout
    assert "## Commands" in proc.stdout


def test_bd_cli_reference_script_passes_public_hygiene() -> None:
    beads_dir = REPO_ROOT / "harness_lifecycle" / "beads"
    targets = [
        SCRIPT_PATH,
        beads_dir / "capabilities-1.3.0.md",
        beads_dir / "upgrades.md",
    ]
    violations = scan_paths(targets, base_dir=REPO_ROOT)
    assert violations == [], f"hygiene violations in harness_lifecycle/beads/: {violations}"
    forbidden = ("vi" + "p-agent", "vi" + "p-8fw")
    for path in targets:
        text = path.read_text(encoding="utf-8")
        for token in forbidden:
            assert token not in text, f"private token leaked in {path.name}"
