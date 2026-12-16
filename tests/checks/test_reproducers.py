"""Tests for adopter failure reproducer validation and release-gate runner (cr-q8fv)."""

from __future__ import annotations

import importlib.util
import os
import stat
import sys
from pathlib import Path
from typing import Any

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
RUNNER_PATH = REPO_ROOT / "harness_lifecycle/reproducers/run_reproducers.py"
REPRO_DIR = REPO_ROOT / "harness_lifecycle/reproducers"
PLUGIN_DIR = REPO_ROOT / "mvp-harness/plugins/mvp-plugin"


def _load_runner() -> Any:
    spec = importlib.util.spec_from_file_location("run_reproducers", RUNNER_PATH)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def _make_fake_plugin(tmp_path: Path) -> Path:
    plugin = tmp_path / "plugin"
    (plugin / "scripts").mkdir(parents=True)
    (plugin / "scripts/install-harness.sh").write_text("#!/bin/sh\nexit 0\n")
    return plugin


def _write_repro(
    root: Path,
    rec_id: str,
    data: dict[str, Any],
    check_body: str | None = None,
    executable: bool = True,
) -> Path:
    folder = root / rec_id
    folder.mkdir(parents=True)
    (folder / "reproducer.yaml").write_text(yaml.safe_dump(data, sort_keys=False))
    if check_body is not None:
        chk = folder / str(data.get("check", "check.sh"))
        chk.write_text(check_body)
        if executable:
            chk.chmod(chk.stat().st_mode | stat.S_IXUSR)
    return folder


def _base_record(rec_id: str = "2026-12-16-sample-bug") -> dict[str, Any]:
    return {
        "id": rec_id,
        "status": "open",
        "plugin_version": "2.0.1",
        "runtime": "installer",
        "kind": "deterministic",
        "request": "Run install-harness.sh on a fixture.",
        "observed": "Fails with exit 1.",
        "expected": "Exits 0.",
        "check": "check.sh",
    }


def test_worked_example_passes_against_current_plugin(
    capsys: pytest.CaptureFixture[str],
) -> None:
    runner = _load_runner()
    rc = runner.main(
        [
            "--reproducers",
            str(REPRO_DIR),
            "--plugin",
            str(PLUGIN_DIR),
            "--include-resolved",
        ]
    )
    out = capsys.readouterr().out
    assert rc == 0, out
    assert "PASS  regression 2026-12-16-nested-sync-remote (installer)" in out
    assert "0 fail" in out


def test_open_deterministic_fail_blocks_gate(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    runner = _load_runner()
    plugin = _make_fake_plugin(tmp_path)
    repros = tmp_path / "repros"
    _write_repro(
        repros,
        "2026-12-16-still-broken",
        _base_record("2026-12-16-still-broken"),
        "#!/usr/bin/env bash\necho 'still broken on candidate'\nexit 1\n",
    )
    rc = runner.main(["--reproducers", str(repros), "--plugin", str(plugin)])
    out = capsys.readouterr().out
    assert rc == 1
    assert "FAIL  open 2026-12-16-still-broken" in out
    assert "still broken on candidate" in out


def test_open_deterministic_pass_succeeds(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    runner = _load_runner()
    plugin = _make_fake_plugin(tmp_path)
    repros = tmp_path / "repros"
    _write_repro(
        repros,
        "2026-12-16-fixed-on-cand",
        _base_record("2026-12-16-fixed-on-cand"),
        '#!/usr/bin/env bash\n[ "$1" = "--plugin" ] && [ -f "$2/scripts/install-harness.sh" ]\n',
    )
    rc = runner.main(["--reproducers", str(repros), "--plugin", str(plugin)])
    out = capsys.readouterr().out
    assert rc == 0
    assert "PASS  open 2026-12-16-fixed-on-cand" in out


def test_open_behavioral_warns_without_fabricating_pass(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    runner = _load_runner()
    plugin = _make_fake_plugin(tmp_path)
    repros = tmp_path / "repros"
    rec = _base_record("2026-12-16-routing-miss")
    rec["kind"] = "behavioral"
    rec["runtime"] = "claude-code"
    rec.pop("check")
    _write_repro(repros, "2026-12-16-routing-miss", rec)

    rc = runner.main(["--reproducers", str(repros), "--plugin", str(plugin)])
    out = capsys.readouterr().out
    assert rc == 0
    assert "WARN  manual-verify 2026-12-16-routing-miss" in out
    assert "PASS  open 2026-12-16-routing-miss" not in out
    assert "1 warn (manual), 0 fail" in out

    rc_strict = runner.main(
        ["--reproducers", str(repros), "--plugin", str(plugin), "--strict-behavioral"]
    )
    out_strict = capsys.readouterr().out
    assert rc_strict == 1
    assert "FAIL  manual-verify 2026-12-16-routing-miss" in out_strict


def test_resolved_regression_only_runs_when_included(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    runner = _load_runner()
    plugin = _make_fake_plugin(tmp_path)
    repros = tmp_path / "repros"
    rec = _base_record("2026-12-16-regressed")
    rec["status"] = "resolved"
    rec["resolved_in"] = "mvp-plugin v2.0.1"
    _write_repro(repros, "2026-12-16-regressed", rec, "#!/usr/bin/env bash\nexit 1\n")

    rc_open_only = runner.main(["--reproducers", str(repros), "--plugin", str(plugin)])
    assert rc_open_only == 0
    capsys.readouterr()

    rc_all = runner.main(
        ["--reproducers", str(repros), "--plugin", str(plugin), "--include-resolved"]
    )
    out = capsys.readouterr().out
    assert rc_all == 1
    assert "FAIL  regression 2026-12-16-regressed" in out


@pytest.mark.parametrize(
    ("mutator", "expected_err"),
    [
        (lambda d: d.update(request="TODO: fill this in"), "unedited TODO"),
        (lambda d: d.update(observed="Failed under /home/alice/repo"), "/home/ path"),
        (lambda d: d.update(observed="Failed under /Users/bob/repo"), "/Users/ path"),
        (
            lambda d: d.update(notes="token sk-abcdefghijklmnopqrstuvwxyz1234"),
            "credential or token",
        ),
        (lambda d: d.update(id="2026-12-16-other-name"), "does not match directory"),
        (lambda d: d.update(status="resolved"), "resolved_in"),
        (
            lambda d: d.update(resolved_in="v2.0.1"),
            "omitted or null when status is 'open'",
        ),
        (
            lambda d: d.update(resolved_in=""),
            "omitted or null when status is 'open'",
        ),
        (lambda d: d.update(notes=[]), "field 'notes' must be a non-empty string"),
        (lambda d: d.update(notes=None), "field 'notes' must be a non-empty string"),
        (lambda d: d.update(issue={}), "field 'issue' must be a non-empty string"),
        (lambda d: d.update(issue=None), "field 'issue' must be a non-empty string"),
        (lambda d: d.update(bead=None), "field 'bead' must be a non-empty string"),
        (lambda d: d.update(environment=None), "environment must be a mapping"),
        (
            lambda d: d.update(doctor_summary=None),
            "doctor_summary must be a list of strings",
        ),
        (
            lambda d: d.update(doctor_summary=["PASS  bad"]),
            "must start with FAIL, WARN, or INCOMPLETE",
        ),
        (
            lambda d: d.update(doctor_summary=["WARN  one\nPASS  two"]),
            "must be a single line",
        ),
        (lambda d: d.update(extra_key="nope"), "unknown field"),
        (lambda d: d.update(check="../escape.sh"), "escapes"),
    ],
)
def test_validation_rejects_schema_and_sanitization_violations(
    tmp_path: Path,
    mutator: Any,
    expected_err: str,
) -> None:
    runner = _load_runner()
    repros = tmp_path / "repros"
    rec = _base_record("2026-12-16-bad-case")
    mutator(rec)
    folder = _write_repro(
        repros,
        "2026-12-16-bad-case",
        rec,
        check_body="#!/usr/bin/env bash\nexit 0\n"
        if rec.get("check") == "check.sh"
        else None,
    )
    data, errs = runner.validate_reproducer_dir(folder)
    assert data is None
    assert any(expected_err in e for e in errs), errs


def test_validation_rejects_duplicate_and_non_string_yaml_keys(tmp_path: Path) -> None:
    runner = _load_runner()
    repros = tmp_path / "repros"
    f_dup = repros / "2026-12-16-dup-status"
    f_dup.mkdir(parents=True)
    (f_dup / "reproducer.yaml").write_text(
        "id: 2026-12-16-dup-status\n"
        "status: open\n"
        "status: resolved\n"
        "resolved_in: v2.0.1\n"
        "plugin_version: '2.0.1'\n"
        "runtime: claude-code\n"
        "kind: behavioral\n"
        "request: req\n"
        "observed: obs\n"
        "expected: exp\n"
    )
    data, errs = runner.validate_reproducer_dir(f_dup)
    assert data is None
    assert any("duplicate mapping key" in e for e in errs), errs

    f_bool = repros / "2026-12-16-bool-key"
    f_bool.mkdir(parents=True)
    (f_bool / "reproducer.yaml").write_text("true: nope\n")
    data2, errs2 = runner.validate_reproducer_dir(f_bool)
    assert data2 is None
    assert any("non-string mapping key" in e for e in errs2), errs2


def test_sanitization_scans_yaml_comments_keys_and_check_scripts(
    tmp_path: Path,
) -> None:
    runner = _load_runner()
    repros = tmp_path / "repros"

    f_cmt = _write_repro(
        repros,
        "2026-12-16-comment-leak",
        _base_record("2026-12-16-comment-leak"),
        "#!/usr/bin/env bash\nexit 0\n",
    )
    (f_cmt / "reproducer.yaml").write_text(
        "# leaked /home/example/src\n" + (f_cmt / "reproducer.yaml").read_text()
    )
    _, errs_cmt = runner.validate_reproducer_dir(f_cmt)
    assert any("/home/ path" in e for e in errs_cmt), errs_cmt

    rec_key = _base_record("2026-12-16-envkey-leak")
    rec_key["environment"] = {"/home/example/src": "1"}
    f_key = _write_repro(
        repros,
        "2026-12-16-envkey-leak",
        rec_key,
        "#!/usr/bin/env bash\nexit 0\n",
    )
    _, errs_key = runner.validate_reproducer_dir(f_key)
    assert any("/home/ path" in e for e in errs_key), errs_key

    f_sh = _write_repro(
        repros,
        "2026-12-16-script-leak",
        _base_record("2026-12-16-script-leak"),
        "#!/usr/bin/env bash\n# /home/example/src\nexit 0\n",
    )
    _, errs_sh = runner.validate_reproducer_dir(f_sh)
    assert any("/home/ path" in e for e in errs_sh), errs_sh


def test_discovery_rejects_underscore_dir_dangling_link_and_linked_root(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    runner = _load_runner()
    plugin = _make_fake_plugin(tmp_path)
    repros = tmp_path / "repros"
    repros.mkdir()

    (repros / "_hidden-repro").mkdir()
    rc1 = runner.main(["--reproducers", str(repros), "--plugin", str(plugin)])
    out1 = capsys.readouterr().out
    assert rc1 == 1
    assert "FAIL  validate _hidden-repro" in out1

    (repros / "_hidden-repro").rmdir()
    (repros / "2026-12-16-dangling").symlink_to(tmp_path / "no-such-dir")
    rc2 = runner.main(["--reproducers", str(repros), "--plugin", str(plugin)])
    out2 = capsys.readouterr().out
    assert rc2 == 1
    assert "FAIL  validate 2026-12-16-dangling: symlink refused" in out2

    linked_root = tmp_path / "linked-repros"
    linked_root.symlink_to(repros)
    rc3 = runner.main(["--reproducers", str(linked_root), "--plugin", str(plugin)])
    err3 = capsys.readouterr().err
    assert rc3 == 2
    assert "symlinked root refused" in err3


def test_validate_only_does_not_execute_failing_check(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    runner = _load_runner()
    repros = tmp_path / "repros"
    _write_repro(
        repros,
        "2026-12-16-unfixed",
        _base_record("2026-12-16-unfixed"),
        "#!/usr/bin/env bash\nexit 1\n",
    )
    rc = runner.main(["--reproducers", str(repros), "--validate-only"])
    out = capsys.readouterr().out
    assert rc == 0
    assert "PASS  validate 2026-12-16-unfixed (open, deterministic)" in out


def test_isolated_env_clears_xdg_state_and_extra_xdg(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    runner = _load_runner()
    monkeypatch.setenv("XDG_STATE_HOME", "/tmp/leaked-state")
    monkeypatch.setenv("XDG_RUNTIME_DIR", "/tmp/leaked-runtime")
    env = runner._isolated_env(tmp_path)
    assert env["XDG_STATE_HOME"] == str(tmp_path / "home/.local/state")
    assert "XDG_RUNTIME_DIR" not in env


def test_validation_rejects_unreadable_subdir_fifo_and_invalid_date(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    runner = _load_runner()
    repros = tmp_path / "repros"

    # FIFO inside reproducer directory must fail promptly without blocking
    f_fifo = _write_repro(
        repros,
        "2026-12-16-fifo-case",
        _base_record("2026-12-16-fifo-case"),
        "#!/usr/bin/env bash\nexit 0\n",
    )
    os.mkfifo(f_fifo / "pipe")
    data_fifo, errs_fifo = runner.validate_reproducer_dir(f_fifo)
    assert data_fifo is None
    assert any("non-regular file refused" in e for e in errs_fifo), errs_fifo

    # Unreadable subdirectory must fail traversal instead of silently passing
    if os.geteuid() != 0:
        f_perm = _write_repro(
            repros,
            "2026-12-16-perm-case",
            _base_record("2026-12-16-perm-case"),
            "#!/usr/bin/env bash\nexit 0\n",
        )
        sub = f_perm / "hidden"
        sub.mkdir()
        (sub / "leak.txt").write_text("/home/example/src\n")
        sub.chmod(0)
        try:
            data_perm, errs_perm = runner.validate_reproducer_dir(f_perm)
            assert data_perm is None
            assert any("cannot traverse" in e for e in errs_perm), errs_perm
        finally:
            sub.chmod(0o755)

    # Invalid YAML date (ValueError in PyYAML constructor) reported cleanly, runner continues
    f_date = repros / "2026-12-16-bad-date"
    f_date.mkdir(parents=True)
    (f_date / "reproducer.yaml").write_text(
        "id: 2026-12-16-bad-date\n"
        "status: open\n"
        "plugin_version: '2.0.1'\n"
        "runtime: installer\n"
        "kind: behavioral\n"
        "issue: 2026-02-30\n"
        "request: req\n"
        "observed: obs\n"
        "expected: exp\n"
    )
    rc = runner.main(["--reproducers", str(repros), "--validate-only"])
    out = capsys.readouterr().out
    assert rc == 1
    assert "FAIL  validate 2026-12-16-bad-date: invalid YAML" in out
    assert "==== reproducers:" in out


def test_validation_rejects_symlinks_and_non_executable_check(tmp_path: Path) -> None:
    runner = _load_runner()
    repros = tmp_path / "repros"
    f1 = _write_repro(
        repros,
        "2026-12-16-nonexec",
        _base_record("2026-12-16-nonexec"),
        "#!/usr/bin/env bash\nexit 0\n",
        executable=False,
    )
    _, errs1 = runner.validate_reproducer_dir(f1)
    assert any("not executable" in e for e in errs1), errs1

    outside = tmp_path / "outside.sh"
    outside.write_text("#!/usr/bin/env bash\nexit 0\n")
    outside.chmod(0o755)
    f2 = _write_repro(repros, "2026-12-16-symlink", _base_record("2026-12-16-symlink"))
    (f2 / "check.sh").symlink_to(outside)
    _, errs2 = runner.validate_reproducer_dir(f2)
    assert any("symlink refused" in e for e in errs2), errs2


def test_timeout_kills_process_group(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    runner = _load_runner()
    plugin = _make_fake_plugin(tmp_path)
    repros = tmp_path / "repros"
    _write_repro(
        repros,
        "2026-12-16-hang",
        _base_record("2026-12-16-hang"),
        "#!/usr/bin/env bash\nsleep 30 &\nwait\n",
    )
    rc = runner.main(
        ["--reproducers", str(repros), "--plugin", str(plugin), "--timeout", "1"]
    )
    out = capsys.readouterr().out
    assert rc == 1
    assert "timed out after 1s" in out
