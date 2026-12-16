"""Antigravity hooks: `.agents/hooks.json` and the `.agents/hooks/ag-hook.py` adapter.

The adapter is run as Antigravity runs it: from `.agents/`, with a camelCase
payload on stdin. It must always exit 0. PreToolUse hooks print `{"decision": "allow"}` or a
deny object (Antigravity denies a PreToolUse response without `decision`);
SessionStart hooks and unknown subcommands print `{}` or an inject object.
"""

from __future__ import annotations

import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[2]
AGENTS = ROOT / ".agents"
ADAPTER = AGENTS / "hooks" / "ag-hook.py"
DANGEROUS_HOOK = ROOT / ".claude" / "hooks" / "block-dangerous-commands.sh"
GENERATED_HOOK = ROOT / ".claude" / "hooks" / "block-generated-edits.sh"
GIT_ENV = {
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_CONFIG_SYSTEM": os.devnull,
    "GIT_CONFIG_NOSYSTEM": "1",
    "GIT_TEMPLATE_DIR": "",
    "GIT_AUTHOR_NAME": "t",
    "GIT_AUTHOR_EMAIL": "t@t",
    "GIT_COMMITTER_NAME": "t",
    "GIT_COMMITTER_EMAIL": "t@t",
}
EDIT_MATCHER = (
    "write_file|edit_file|write_to_file|replace_file_content|multi_replace_file_content"
)
# Built at runtime so this file's own text never trips the shell guard.
FORCE_PUSH = "git push " + "--force"
NO_JQ_TOOLS = ["bash", "cat", "grep", "sed", "python3"]


def _base_env(extra: dict[str, str] | None = None) -> dict[str, str]:
    """The test process's environment without any inherited `GIT_*` variable."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    return {**env, **GIT_ENV, **(extra or {})}


def load_adapter() -> ModuleType:
    spec = importlib.util.spec_from_file_location("ag_hook", ADAPTER)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    # Registered first: dataclasses look their module up in sys.modules.
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def run(
    sub: str,
    stdin: str,
    *,
    adapter: Path = ADAPTER,
    cwd: Path = AGENTS,
    env: dict[str, str] | None = None,
) -> tuple[int, dict[str, Any]]:
    done = subprocess.run(
        [sys.executable, str(adapter), sub],
        input=stdin,
        cwd=cwd,
        env=_base_env(env),
        capture_output=True,
        text=True,
        check=False,
        timeout=30,
    )
    assert done.stderr == "", done.stderr
    return done.returncode, json.loads(done.stdout)


def run_shell_hook(
    hook: Path, stdin: str, bindir: Path
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["bash", str(hook)],
        input=stdin,
        env=_base_env({"PATH": str(bindir)}),
        capture_output=True,
        text=True,
        check=False,
        timeout=30,
    )


def tool_payload(name: str, args: dict[str, str], cwd: str | None = None) -> str:
    payload: dict[str, Any] = {"toolCall": {"id": "1", "name": name, "args": args}}
    if cwd is not None:
        payload["cwd"] = cwd
    return json.dumps(payload)


def tool_bin(tmp: Path, names: list[str]) -> Path:
    """A directory holding only links to the named tools, for a controlled PATH."""
    bindir = tmp / "bin"
    bindir.mkdir(exist_ok=True)
    for name in names:
        found = shutil.which(name)
        assert found, name
        (bindir / name).symlink_to(found)
    return bindir


def assert_denied(rc: int, data: dict[str, Any]) -> None:
    assert rc == 0
    assert data["decision"] == "deny"
    assert "BLOCKED" in data["reason"]


def assert_passed(rc: int, data: dict[str, Any]) -> None:
    """A PreToolUse pass: an explicit allow, never `{}` (a deny on Antigravity)."""
    assert (rc, data) == (0, {"decision": "allow"})


# ---- hooks.json ----


def test_hooks_json_shape_and_scripts() -> None:
    config = json.loads((AGENTS / "hooks.json").read_text())
    assert list(config) == ["mvp-harness"]
    events = config["mvp-harness"]
    commands: list[str] = []
    for handler in events["SessionStart"]:
        assert "matcher" not in handler and "hooks" not in handler
        assert handler["type"] == "command"
        commands.append(handler["command"])
    matchers = []
    for group in events["PreToolUse"]:
        matchers.append(group["matcher"])
        for handler in group["hooks"]:
            assert handler["type"] == "command"
            commands.append(handler["command"])
    assert matchers == ["run_command", EDIT_MATCHER]
    subs = []
    for command in commands:
        interpreter, script, sub = command.split()
        assert interpreter == "python3"
        assert (AGENTS / script).is_file()
        subs.append(sub)
    assert subs == [
        "bd-prime",
        "bead-mirror-session",
        "block-dangerous-commands",
        "block-generated-edits",
        "autopilot-branch-guard",
    ]
    assert not (AGENTS / "settings.json").exists()


def session_start_command(sub: str) -> str:
    config = json.loads((AGENTS / "hooks.json").read_text())
    for handler in config["mvp-harness"]["SessionStart"]:
        if handler["command"].endswith(" " + sub):
            return str(handler["command"])
    raise AssertionError(sub)


def configured_command(event_matcher: str, sub: str) -> str:
    config = json.loads((AGENTS / "hooks.json").read_text())
    for group in config["mvp-harness"]["PreToolUse"]:
        if group["matcher"] == event_matcher:
            for handler in group["hooks"]:
                if handler["command"].endswith(" " + sub):
                    return str(handler["command"])
    raise AssertionError((event_matcher, sub))


def run_configured(
    command: str,
    stdin: str,
    *,
    cwd: Path = AGENTS,
    env: dict[str, str] | None = None,
) -> tuple[int, dict[str, Any]]:
    """Run a configured command exactly as Antigravity does: `sh -c` from `.agents/`."""
    done = subprocess.run(
        ["sh", "-c", command],
        input=stdin,
        cwd=cwd,
        env=_base_env(env),
        capture_output=True,
        text=True,
        check=False,
        timeout=30,
    )
    assert done.stderr == "", done.stderr
    return done.returncode, json.loads(done.stdout)


def test_configured_commands_block_and_pass(tmp_path: Path) -> None:
    command = configured_command("run_command", "block-dangerous-commands")
    run_payload = tool_payload("run_command", {"CommandLine": FORCE_PUSH})
    assert_denied(*run_configured(command, run_payload))
    ok_payload = tool_payload("run_command", {"CommandLine": "git status"})
    assert_passed(*run_configured(command, ok_payload))

    command = configured_command(EDIT_MATCHER, "block-generated-edits")
    mirror = tool_payload("write_file", {"Path": "docs/workstreams/status.md"})
    assert_denied(*run_configured(command, mirror))
    roadmap = tool_payload("write_file", {"Path": "docs/workstreams/foo/roadmap.md"})
    assert_passed(*run_configured(command, roadmap))

    command = configured_command(EDIT_MATCHER, "autopilot-branch-guard")
    marked, unmarked = make_repo(tmp_path / "marked"), make_repo(tmp_path / "plain")
    start_run(marked)
    edit = tool_payload("write_file", {"Path": "a.txt"}, cwd=str(marked))
    assert_denied(*run_configured(command, edit))
    edit = tool_payload("write_file", {"Path": "a.txt"}, cwd=str(unmarked))
    assert_passed(*run_configured(command, edit))


def test_stdin_cap_counts_utf8_bytes(monkeypatch: pytest.MonkeyPatch) -> None:
    adapter = load_adapter()
    raw = '{"k":"\u00e9"}'.encode()  # {"k":"é"}: 9 characters, 10 UTF-8 bytes
    assert len(raw) == 10
    for cap, expected in ((9, None), (10, {"k": "\u00e9"})):
        monkeypatch.setattr(adapter, "MAX_STDIN_BYTES", cap)
        monkeypatch.setattr(sys, "stdin", io.TextIOWrapper(io.BytesIO(raw)))
        assert adapter.read_payload() == expected


@pytest.fixture
def synthetic(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> ModuleType:
    """The adapter with HOOKS_DIR at tmp_path and small output and time limits."""
    adapter = load_adapter()
    monkeypatch.setattr(adapter, "HOOKS_DIR", tmp_path)
    monkeypatch.setattr(adapter, "MAX_OUTPUT_BYTES", 1024)
    return adapter


def test_oversized_denial_is_kept(synthetic: ModuleType, tmp_path: Path) -> None:
    (tmp_path / "flood.sh").write_text(
        "printf BLOCKED >&2; head -c 5000 /dev/zero | tr '\\0' x >&2\nexit 2\n"
    )
    res = synthetic.run_hook("flood")
    assert (res.returncode, res.truncated, len(res.stderr)) == (2, True, 1024)
    data = synthetic.decide("flood", {})
    assert data["decision"] == "deny"
    assert data["reason"].startswith("BLOCKED" + "x" * 100)
    assert data["reason"].endswith(" [truncated]")
    # A torrent far past the cap is drained to the hook's own exit, not killed.
    (tmp_path / "torrent.sh").write_text("head -c 50000000 /dev/zero\nexit 2\n")
    res = synthetic.run_hook("torrent")
    assert (res.returncode, res.truncated, res.timed_out) == (2, True, False)


def test_oversized_allow_is_kept(synthetic: ModuleType, tmp_path: Path) -> None:
    (tmp_path / "chatty.sh").write_text(
        "head -c 5000 /dev/zero; head -c 5000 /dev/zero >&2\nexit 0\n"
    )
    assert synthetic.decide("chatty", {}) == {"decision": "allow"}
    (tmp_path / "small.sh").write_text("cat; echo BLOCKED >&2\nexit 2\n")
    res = synthetic.run_hook("small", "in")
    assert (res.returncode, res.stdout, res.stderr) == (2, "in", "BLOCKED\n")
    assert not (res.truncated or res.timed_out)


def test_overflow_then_hang_denies(
    synthetic: ModuleType, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(synthetic, "TIMEOUT_SECONDS", 0.2)
    (tmp_path / "hang.sh").write_text("head -c 5000 /dev/zero\nsleep 5\nexit 0\n")
    started = time.monotonic()
    data = synthetic.decide("hang", {})
    assert time.monotonic() - started < 0.5
    assert data["decision"] == "deny"
    assert "exceeded limit" in data["reason"]


def test_leaked_writer_does_not_hold_the_adapter(
    synthetic: ModuleType, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A process outside the hook's group keeping stdout open cannot stall it."""
    monkeypatch.setattr(synthetic, "TIMEOUT_SECONDS", 0.15)
    pidfile = tmp_path / "leak.pid"
    spawn = (
        "import subprocess, sys; "
        'p = subprocess.Popen(["sleep", "1"], start_new_session=True); '
        'open(sys.argv[1], "a").write(f"{p.pid}\\n")'
    )
    (tmp_path / "leak.sh").write_text(
        f'"{sys.executable}" -c \'{spawn}\' "{pidfile}"\nexit 0\n'
    )
    started = time.monotonic()
    try:
        res = synthetic.run_hook("leak")
        assert time.monotonic() - started < 0.5
        assert (res.returncode, res.timed_out) == (0, True)
        assert synthetic.decide("leak", {}) == {"decision": "allow"}
    finally:
        if pidfile.exists():
            for line in pidfile.read_text().split():
                try:
                    os.kill(int(line), 9)
                except OSError:
                    pass


def test_early_exit_with_large_stdin(synthetic: ModuleType, tmp_path: Path) -> None:
    (tmp_path / "quick.sh").write_text("exit 0\n")
    res = synthetic.run_hook("quick", "x" * 256 * 1024)
    assert (res.returncode, res.timed_out, res.truncated) == (0, False, False)


def test_unknown_subcommand_passes() -> None:
    assert run("nope", "{}") == (0, {})


# ---- block-dangerous-commands ----


@pytest.mark.parametrize(
    "command",
    [
        FORCE_PUSH,
        "git -C /x reset --hard HEAD",
        "rm -rf /etc/foo",
        "bd init --force",
        "echo x > docs/workstreams/status.md",
    ],
)
def test_dangerous_commands_are_denied(command: str) -> None:
    assert_denied(
        *run(
            "block-dangerous-commands",
            tool_payload("run_command", {"CommandLine": command}),
        )
    )


@pytest.mark.parametrize("command", ["git status", "rm -rf /tmp/foo", "echo hi"])
def test_safe_commands_pass(command: str) -> None:
    assert_passed(
        *run(
            "block-dangerous-commands",
            tool_payload("run_command", {"CommandLine": command}),
        )
    )


@pytest.mark.parametrize("key", ["command", "cmd"])
def test_fallback_command_keys(key: str) -> None:
    assert_denied(
        *run("block-dangerous-commands", tool_payload("run_command", {key: FORCE_PUSH}))
    )


@pytest.mark.parametrize("command", [FORCE_PUSH, 'echo "a\\"b"; ' + FORCE_PUSH])
def test_dangerous_command_denied_without_jq(tmp_path: Path, command: str) -> None:
    bindir = tool_bin(tmp_path, NO_JQ_TOOLS)
    payload = tool_payload("run_command", {"CommandLine": command})
    assert_denied(*run("block-dangerous-commands", payload, env={"PATH": str(bindir)}))


def test_unicode_escaped_flag_denied_without_jq(tmp_path: Path) -> None:
    """The shared hook decodes JSON escapes itself, as jq would."""
    bindir = tool_bin(tmp_path, NO_JQ_TOOLS)
    raw = '{"tool_input": {"command": "git push \\u002d\\u002dforce"}}'
    done = run_shell_hook(DANGEROUS_HOOK, raw, bindir)
    assert done.returncode == 2 and "BLOCKED" in done.stderr


@pytest.mark.parametrize(
    "stdin",
    [
        "",
        "not json",
        "[]",
        tool_payload("run_command", {}),
        '{"toolCall": {"args": "x"}}',
    ],
)
def test_unreadable_command_payload_passes(stdin: str) -> None:
    assert_passed(*run("block-dangerous-commands", stdin))


# ---- block-generated-edits ----


@pytest.mark.parametrize("key", ["Path", "TargetFile"])
@pytest.mark.parametrize(
    "path", ["docs/workstreams/status.md", "docs/workstreams/foo/tracking/checklist.md"]
)
def test_generated_mirror_edits_are_denied(key: str, path: str) -> None:
    payload = tool_payload("write_file", {key: str(ROOT / path)})
    assert_denied(*run("block-generated-edits", payload))


@pytest.mark.parametrize(
    ("path", "cwd"),
    [
        ("status.md", "docs/workstreams"),
        ("docs/workstreams/foo/../status.md", None),
        ("./docs/workstreams/bar/tracking/../tracking/status.md", None),
        ("tracking/checklist.md", "docs/workstreams/my-ws"),
    ],
)
def test_relative_mirror_edits_are_denied(path: str, cwd: str | None) -> None:
    payload = tool_payload(
        "write_file", {"Path": path}, cwd=str(ROOT / cwd) if cwd else None
    )
    assert_denied(*run("block-generated-edits", payload))


def test_symlink_to_mirror_is_denied(tmp_path: Path) -> None:
    link = tmp_path / "innocent.md"
    link.symlink_to(ROOT / "docs" / "workstreams" / "status.md")
    payload = tool_payload("write_file", {"Path": str(link)})
    assert_denied(*run("block-generated-edits", payload))


def test_symlink_before_dotdot_is_denied(tmp_path: Path) -> None:
    """`jump/..` is the symlink target's parent, which `..`-first collapsing loses."""
    sub = tmp_path / "repo" / "docs" / "workstreams" / "sub"
    sub.mkdir(parents=True)
    (tmp_path / "jump").symlink_to(sub)
    for path, cwd in (
        ("jump/../status.md", str(tmp_path)),
        (str(tmp_path / "jump/../status.md"), None),
        ("status.md", str(tmp_path / "jump/..")),
    ):
        payload = tool_payload("write_file", {"Path": path}, cwd=cwd)
        assert_denied(*run("block-generated-edits", payload))


def test_relative_hand_authored_edit_passes() -> None:
    cwd = str(ROOT / "docs" / "workstreams" / "my-ws")
    payload = tool_payload("write_file", {"Path": "roadmap.md"}, cwd=cwd)
    assert_passed(*run("block-generated-edits", payload))


def test_escaped_mirror_path_denied_without_jq(tmp_path: Path) -> None:
    bindir = tool_bin(tmp_path, NO_JQ_TOOLS)
    path = str(ROOT / 'docs/workstreams/a"b/tracking/status.md')
    payload = tool_payload("write_file", {"Path": path})
    assert_denied(*run("block-generated-edits", payload, env={"PATH": str(bindir)}))
    raw = '{"tool_input": {"file_path": "docs/workstreams/\\u0073tatus.md"}}'
    done = run_shell_hook(GENERATED_HOOK, raw, bindir)
    assert done.returncode == 2 and "BLOCKED" in done.stderr


@pytest.mark.parametrize("path", ["docs/workstreams/foo/roadmap.md", "README.md"])
def test_hand_authored_edits_pass(path: str) -> None:
    assert_passed(
        *run("block-generated-edits", tool_payload("edit_file", {"Path": path}))
    )


@pytest.mark.parametrize("sub", ["block-generated-edits", "autopilot-branch-guard"])
@pytest.mark.parametrize(
    "stdin", ["", "nope", "[]", tool_payload("edit_file", {"TargetContent": "x"})]
)
def test_unreadable_edit_payload_passes(sub: str, stdin: str) -> None:
    assert_passed(*run(sub, stdin))


# ---- autopilot-branch-guard ----


def git(cwd: Path, *args: str) -> str:
    done = subprocess.run(
        ["git", "-C", str(cwd), *args],
        env=_base_env(),
        capture_output=True,
        text=True,
        check=True,
    )
    return done.stdout.strip()


def make_repo(root: Path, branch: str = "main") -> Path:
    root.mkdir(parents=True)
    git(root, "init", "-q", "-b", branch)
    # Never stage or commit into a checkout outside this test's directory.
    base = root.parent.resolve()
    assert (
        Path(git(root, "rev-parse", "--show-toplevel")).resolve().is_relative_to(base)
    )
    index = git(root, "rev-parse", "--path-format=absolute", "--git-path", "index")
    assert Path(index).resolve().is_relative_to(base)
    (root / "a.txt").write_text("a\n")
    git(root, "add", "a.txt")
    git(root, "commit", "-qm", "init")
    return root


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    return make_repo(tmp_path / "repo")


def start_run(repo: Path) -> Path:
    common = git(repo, "rev-parse", "--path-format=absolute", "--git-common-dir")
    marker = Path(common) / "autopilot-run"
    marker.write_text("run\n")
    return marker


def guard(path: str, cwd: Path) -> tuple[int, dict[str, Any]]:
    payload = tool_payload("replace_file_content", {"Path": path}, cwd=str(cwd))
    return run("autopilot-branch-guard", payload)


def test_no_marker_allows_default_branch_edit(repo: Path) -> None:
    assert_passed(*guard(str(repo / "a.txt"), repo))


@pytest.mark.parametrize("relative", [False, True])
def test_marker_denies_default_branch_edit(repo: Path, relative: bool) -> None:
    marker = start_run(repo)
    rc, data = guard("a.txt" if relative else str(repo / "a.txt"), repo)
    assert_denied(rc, data)
    assert str(marker) in data["reason"]


def test_marker_allows_feature_branch_edit(repo: Path) -> None:
    start_run(repo)
    git(repo, "switch", "-qc", "feature")
    assert_passed(*guard(str(repo / "a.txt"), repo))


def test_marker_allows_feature_worktree_edit(repo: Path, tmp_path: Path) -> None:
    start_run(repo)
    wt = tmp_path / "wt"
    git(repo, "worktree", "add", "-q", "-b", "feature", str(wt))
    assert_passed(*guard(str(wt / "a.txt"), repo))


def test_inherited_git_selectors_do_not_redirect_guard(
    repo: Path, tmp_path: Path
) -> None:
    """GIT_DIR/GIT_WORK_TREE naming an unmarked feature repo must not hide the run."""
    start_run(repo)
    other = make_repo(tmp_path / "other", branch="feature")
    payload = tool_payload("replace_file_content", {"Path": "a.txt"}, cwd=str(repo))
    env = {"GIT_DIR": str(other / ".git"), "GIT_WORK_TREE": str(other)}
    assert_denied(*run("autopilot-branch-guard", payload, env=env))


@pytest.mark.parametrize("ceiling", ["repo", "repo/sub"])
def test_inherited_git_ceiling_does_not_hide_run(
    repo: Path, tmp_path: Path, ceiling: str
) -> None:
    start_run(repo)
    nested = repo / "sub" / "nested"
    nested.mkdir(parents=True)
    (nested / "a.txt").write_text("a\n")
    env = {"GIT_CEILING_DIRECTORIES": str(tmp_path / ceiling)}
    payload = tool_payload(
        "replace_file_content", {"Path": str(nested / "a.txt")}, cwd=str(repo)
    )
    assert_denied(*run("autopilot-branch-guard", payload, env=env))


# ---- bd-prime ----


def bd_env(tmp_path: Path, stub: str | None) -> dict[str, str]:
    bindir = tool_bin(tmp_path, ["bash", "cat"])
    if stub is not None:
        bd = bindir / "bd"
        bd.write_text(f"#!/bin/sh\ncat <<'OUT'\n{stub}\nOUT\n")
        bd.chmod(0o755)
    empty = tmp_path / "nvm"
    empty.mkdir()
    return {
        "PATH": str(bindir),
        "HOME": str(tmp_path),
        "NVM_DIR": str(empty),
        "BD_PRIME_EXTRA_DIRS": (
            f"{tmp_path}/.local/bin:{tmp_path}/bin:{tmp_path}/.cargo/bin:{tmp_path}/go/bin"
        ),
    }


def test_bd_prime_unwraps_hook_json(tmp_path: Path) -> None:
    stub = json.dumps(
        {
            "hookSpecificOutput": {
                "hookEventName": "SessionStart",
                "additionalContext": "# Beads rules",
            }
        }
    )
    rc, data = run("bd-prime", "{}", env=bd_env(tmp_path, stub))
    assert rc == 0
    assert data == {
        "injectSteps": [{"systemMessage": {"systemMessage": "# Beads rules"}}]
    }


def test_bd_prime_wraps_plain_text(tmp_path: Path) -> None:
    rc, data = run("bd-prime", "{}", env=bd_env(tmp_path, "plain rules"))
    assert rc == 0
    assert data == {
        "injectSteps": [{"systemMessage": {"systemMessage": "plain rules"}}]
    }


def test_bd_prime_without_bd_injects_the_note(tmp_path: Path) -> None:
    rc, data = run("bd-prime", "{}", env=bd_env(tmp_path, None))
    assert rc == 0
    text = data["injectSteps"][0]["systemMessage"]["systemMessage"]
    assert text.startswith("[beads] bd not found") and "\n" not in text


@pytest.mark.parametrize(
    "spec",
    [
        {"hookEventName": "SessionStart", "additionalContext": ""},
        {"hookEventName": "SessionStart", "additionalContext": 3},
        {"hookEventName": "SessionStart"},
        "text",
    ],
)
def test_bd_prime_empty_envelope_is_empty(tmp_path: Path, spec: Any) -> None:
    stub = json.dumps({"hookSpecificOutput": spec})
    assert run("bd-prime", "{}", env=bd_env(tmp_path, stub)) == (0, {})


def test_bd_prime_runs_in_repo_root(tmp_path: Path) -> None:
    """A session cwd in another workspace must not prime that workspace's Beads."""
    env = bd_env(tmp_path, None)
    bd = Path(env["PATH"]) / "bd"
    bd.write_text("#!/bin/sh\npwd -P\n")
    bd.chmod(0o755)
    other = tmp_path / "other"
    other.mkdir()
    rc, data = run("bd-prime", json.dumps({"cwd": str(other)}), env=env)
    assert rc == 0
    text = data["injectSteps"][0]["systemMessage"]["systemMessage"]
    assert text == str(ROOT)


# ---- bead-mirror-session ----


@pytest.mark.parametrize("digest", ["digest: 1 row", ""])
def test_bead_mirror_session_wraps_digest(tmp_path: Path, digest: str) -> None:
    """A copy of the adapter in a fake repository runs that repository's hook."""
    adapter = tmp_path / ".agents" / "hooks" / "ag-hook.py"
    adapter.parent.mkdir(parents=True)
    shutil.copy(ADAPTER, adapter)
    hook = tmp_path / ".claude" / "hooks" / "bead-mirror-session.sh"
    hook.parent.mkdir(parents=True)
    hook.write_text(f"#!/bin/bash\nprintf '%s' '{digest}'\n")
    rc, data = run(
        "bead-mirror-session", "{}", adapter=adapter, cwd=tmp_path / ".agents"
    )
    assert rc == 0
    expected = (
        {"injectSteps": [{"systemMessage": {"systemMessage": digest}}]}
        if digest
        else {}
    )
    assert data == expected


def test_configured_session_start_commands(tmp_path: Path) -> None:
    """The SessionStart commands in hooks.json, run through `sh -c` from `.agents/`."""
    stub = json.dumps({"hookSpecificOutput": {"additionalContext": "# stub rules"}})
    env = bd_env(tmp_path, stub)
    tool_bin(tmp_path, ["sh"])  # the same bin directory bd_env put on PATH
    env["PATH"] += os.pathsep + os.path.dirname(sys.executable)
    rc, data = run_configured(session_start_command("bd-prime"), "{}", env=env)
    assert (rc, data) == (
        0,
        {"injectSteps": [{"systemMessage": {"systemMessage": "# stub rules"}}]},
    )

    # bead-mirror-session in a fake repository, so the real mirror is untouched.
    fake = tmp_path / "fake"
    (fake / ".agents" / "hooks").mkdir(parents=True)
    shutil.copy(AGENTS / "hooks.json", fake / ".agents" / "hooks.json")
    shutil.copy(ADAPTER, fake / ".agents" / "hooks" / "ag-hook.py")
    hook = fake / ".claude" / "hooks" / "bead-mirror-session.sh"
    hook.parent.mkdir(parents=True)
    hook.write_text("#!/bin/bash\nprintf '%s' 'stub digest'\n")
    rc, data = run_configured(
        session_start_command("bead-mirror-session"), "{}", cwd=fake / ".agents"
    )
    assert (rc, data) == (
        0,
        {"injectSteps": [{"systemMessage": {"systemMessage": "stub digest"}}]},
    )
