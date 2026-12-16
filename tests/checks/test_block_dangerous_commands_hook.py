"""`.claude/hooks/block-dangerous-commands.sh` run on JSON payloads, asserting its exit codes."""

from __future__ import annotations

import json
import os
import shlex
import shutil
import subprocess
import time
from pathlib import Path

import pytest

BASH = shutil.which("bash") or "/bin/bash"
HOOK = Path(__file__).resolve().parents[2] / ".claude/hooks/block-dangerous-commands.sh"

BLOCKED_FORMS = [
    "push --force origin main",
    "push -f",
    "reset --hard HEAD",
    "clean -fd",
    "clean -f",
    "branch -D topic",
    "checkout .",
    "restore .",
]
GLOBAL_PREFIXES = [
    "-C /x",
    "-C '/a b'",
    "-c core.x=1",
    '-c "user.name=A B"',
    "--git-dir=/x/gd",
    "--git-dir /x/gd",
    "--work-tree=/x",
    "--work-tree /x",
    "--namespace=ns",
    "--namespace ns",
    "--no-pager",
    "--bare",
    "--literal-pathspecs",
    "-p",
    "-C /x -c a=b --no-pager --git-dir=/x/gd",
    "--no-optional-locks -C /x --work-tree /x -c a.b=c",
    "--shallow-file /dev/null",
    "--shallow-file /dev/null -C /tmp -c a.b=c",
    '-c user.name="A B"',
    "-C /a\\ b",
    '-C /a/"b c"',
    "-C '/a\nb'",
]
ALLOWED = [
    "git push origin main",
    "git -C /x push origin main",
    "git reset --soft HEAD~1",
    "git reset --mixed HEAD~1",
    "git -c core.x=1 reset --soft HEAD~1",
    "git -C /x status",
    "git -C /x log --oneline -5",
    "git --no-pager log",
    'git commit -m "use git -C to change directory"',
    'echo "git -c pins config for one command"',
    "git -C /x branch -d topic",
    "git -c alias.note='!echo reset --hard' status",
    'git commit -m "document git -C /x reset --hard HEAD"',
    "rg -n 'git --no-pager reset --hard HEAD' README.md",
    'echo "git -C /x push --force origin main"',
    "git --exec-path reset --hard HEAD",
    "git status -- 'git reset' '--hard'",
    "git -C /x status -- 'git reset' '--hard'",
    "git -C /x status -- 'git' 'reset --hard'",
    "git -C /x add -- 'git push' '--force'",
]


def hook_result(
    command: str, env: dict[str, str] | None = None
) -> subprocess.CompletedProcess[str]:
    payload = json.dumps({"tool_input": {"command": command}}, separators=(",", ":"))
    return run_payload(payload, env)


def run_payload(
    payload: str, env: dict[str, str] | None = None
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [BASH, str(HOOK)],
        input=payload,
        text=True,
        capture_output=True,
        env=env,
        check=False,
    )


def run_hook(command: str, env: dict[str, str] | None = None) -> int:
    return hook_result(command, env).returncode


@pytest.mark.parametrize("form", BLOCKED_FORMS)
def test_blocks_without_global_options(form: str) -> None:
    assert run_hook(f"git {form}") == 2


@pytest.mark.parametrize("prefix", GLOBAL_PREFIXES)
@pytest.mark.parametrize("form", BLOCKED_FORMS)
def test_blocks_after_global_options(prefix: str, form: str) -> None:
    assert run_hook(f"git {prefix} {form}") == 2


def test_blocks_after_global_options_in_a_compound_command() -> None:
    assert run_hook("cd /x && /usr/bin/git -C /y push --force") == 2


@pytest.mark.parametrize("form", BLOCKED_FORMS)
def test_blocks_before_a_separate_command_full_of_git_words(form: str) -> None:
    assert run_hook(f"git {form}; echo " + "git " * 500) == 2


def test_many_git_words_finish_fast_and_block() -> None:
    started = time.perf_counter()
    assert run_hook("git reset --hard HEAD; echo " + "git " * 4000) == 2
    assert time.perf_counter() - started < 2


def test_many_global_options_finish_fast_and_block_in_the_tokenizer() -> None:
    started = time.perf_counter()
    result = hook_result("git" + " -C git" * 4000 + " -C /x reset --hard HEAD")
    assert time.perf_counter() - started < 2
    assert result.returncode == 2
    assert "after git global options" in result.stderr


def test_one_huge_word_is_still_parsed() -> None:
    command = "echo " + "x" * 2_000_000 + "; git -C /x "
    assert run_hook(command + "status") == 0
    assert run_hook(command + "reset --hard") == 2


# Each heredoc lacks its delimiter line, so every one is searched for to the end of the text.
SLOW_TO_PARSE = "git -C /x status\n" + "cat <<E\n" * 20_000


def test_a_parse_over_the_time_budget_blocks() -> None:
    started = time.perf_counter()
    result = hook_result(SLOW_TO_PARSE)
    assert time.perf_counter() - started < 4
    assert result.returncode == 2
    assert "too large to check" in result.stderr


def test_a_slow_parse_does_not_delay_the_other_checks() -> None:
    started = time.perf_counter()
    result = hook_result(SLOW_TO_PARSE + "bd init " + "--" + "force")
    assert time.perf_counter() - started < 1
    assert result.returncode == 2
    assert "beads store" in result.stderr


@pytest.mark.parametrize(
    "command",
    [
        "bd init " + "--" + "force\n: " + "x" * 1_000_000,
        "printf x > " + "docs/" + "workstreams/" + "status.md\n: " + "x" * 1_000_000,
    ],
    ids=["bd-init", "mirror-write"],
)
def test_other_checks_block_before_a_large_later_line(command: str) -> None:
    assert run_hook(command) == 2


@pytest.mark.parametrize(
    "command",
    [
        "git -C /x reset --hard HEAD # don't",
        "# don't\ngit -C /x reset --hard HEAD",
        "echo x#y; git -C /x reset --hard HEAD",
        "echo '#'; git -C /x reset --hard HEAD",
        "# comment \\\ngit -C /x reset --hard",
        ": \r#...; git -C /x reset --hard HEAD",
        "echo '#\\\n'; git -C /x reset --hard",
        "git -C /x \\\n  reset --hard",
    ],
)
def test_comments_are_read_as_the_shell_reads_them(command: str) -> None:
    assert run_hook(command) == 2


def test_a_comment_is_not_checked() -> None:
    assert run_hook("echo ok # don't git -C /x push " + "--" + "force") == 0


@pytest.mark.parametrize(
    "command",
    [
        '"git" -C /x reset --hard',
        "'git' -C /x push --force",
        "\\git -C /x reset --hard",
        '"/usr/bin/git" -C /x reset --hard',
        "$'git' -C /x reset --hard",
        'cd /x && "git" -C /x reset --hard',
        'A=1 B="2 3" "git" -C /x reset --hard',
        'env -u HOME A=1 "git" -C /x reset --hard',
        "command 'git' -C /x reset --hard",
        "exec \\git -C /x reset --hard",
        'sudo -u root "git" -C /x reset --hard',
        'timeout -k 5 10 "git" -C /x reset --hard',
        'if true; then "git" -C /x reset --hard; fi',
        '2>/dev/null "git" -C /x reset --hard',
        "git -C /x reset 2>&1 --hard",
    ],
)
def test_blocks_a_quoted_git_in_command_position(command: str) -> None:
    assert run_hook(command) == 2


@pytest.mark.parametrize(
    "command",
    [
        'echo "$(git -C /x reset --hard)"',
        'echo "`git -C /x push --force`"',
        'echo "a $(echo "b $(git -C /x reset --hard)")"',
        "echo `echo \\`git -C /x reset --hard\\``",
        'echo "${x:-$(git -C /x reset --hard)}"',
        "cat <(git -C /x reset --hard)",
        'echo "$("git" -C /x reset --hard)"',
        'echo "$(case a in a) git -C /x reset --hard;; esac)"',
        "git -C $(pwd) reset --hard",
        'git -C "$(pwd)" reset --hard',
    ],
)
def test_blocks_inside_and_around_substitutions(command: str) -> None:
    assert run_hook(command) == 2


@pytest.mark.parametrize(
    "command",
    [
        "cat <<'EOF'\nit's fine\nEOF\ngit -C /x reset --hard",
        "cat <<-EOF\n\tit's fine\n\tEOF\ngit -C /x reset --hard",
        "cat <<EOF; git -C /x reset --hard\nit's fine\nEOF",
        "git -C /x reset --hard; cat <<\\EOF\nit's fine\nEOF",
        "cat <<A <<'B'\nit's\nA\nit's\nB\ngit -C /x reset --hard",
        "cat <<EOF\nit's $(git -C /x reset --hard)\nEOF",
        'echo "$(cat <<EOF\nit\'s\nEOF)"; git -C /x reset --hard',
        "echo $((1 << 2))\ngit -C /x reset --hard\n2",
        "cat <<EOF\nno end\ngit -C /x reset --hard",
        "cat <<< EOF\ngit -C /x reset --hard\nEOF",
        "echo $'it\\'s fine'; git -C /x reset --hard",
        "git -C /x reset $'--hard'",
    ],
)
def test_blocks_around_heredocs_and_ansi_c_quoting(command: str) -> None:
    assert run_hook(command) == 2


@pytest.mark.parametrize(
    "command",
    [
        "echo '$(git -C /x reset --hard)'",
        'echo "\\$(git -C /x reset --hard)"',
        "echo $'$(git -C /x reset --hard)'",
        "echo 'git' -C /x reset --hard",
        "env rg 'git' -C 3 reset --hard",
        "cat <<'EOF'\ngit -C /x reset --hard\nEOF",
        "cat <<EOF\ngit -C /x reset --hard\nEOF",
        "cat <<'EOF'\n$(git -C /x reset --hard)\nEOF",
        "cat <<-'EOF'\n\tgit -C /x reset --hard\n\tEOF\ngit status",
        "git commit -m \"$(cat <<'EOF'\nDon't run `git -C /x reset --hard`\nEOF\n)\"",
        'git commit -m "document git reset --hard and git push --force"',
        "cat <<'EOF'\ngit reset --hard\ngit push --force\nEOF",
        "cat <<$(git -C /x reset --hard)\ntext\n$(git -C /x reset --hard)",
        "cat <<$(git reset --hard)\ntext\n$(git reset --hard)",
        "$'\\git' -C /x reset --hard",
        "echo ${x:-'$(git -C /x reset --hard)'}",
    ],
)
def test_allows_git_text_the_shell_does_not_run(command: str) -> None:
    assert run_hook(command) == 0


@pytest.mark.parametrize(
    "command",
    [
        "$'git\\0ignored' -C /x reset --hard",
        "git -C /x $'reset\\0ignored' --hard",
        "echo \"${x:-'$(git -C /x reset --hard)'}\"",
        "echo \"${x:-'$(git reset --hard)'}\"",
        "cat <<$(printf END); git -C /x reset --hard\ntext\n$(printf END)",
    ],
)
def test_blocks_ansi_c_nul_and_double_quoted_brace_substitutions(command: str) -> None:
    assert run_hook(command) == 2


def test_blocks_after_a_large_harmless_prefix() -> None:
    assert run_hook("echo " + "x" * 132_000 + "; git -C /x reset --hard HEAD") == 2


@pytest.mark.parametrize("command", ALLOWED)
def test_allows(command: str) -> None:
    assert run_hook(command) == 0


def path_with(tmp_path: Path, tools: tuple[str, ...]) -> dict[str, str]:
    for tool in tools:
        found = shutil.which(tool)
        assert found is not None
        (tmp_path / tool).symlink_to(found)
    return {**os.environ, "PATH": str(tmp_path)}


def test_blocks_after_global_options_without_jq(tmp_path: Path) -> None:
    env = path_with(tmp_path, ("cat", "grep", "sed", "python3"))
    assert run_hook("git -C /x push --force", env) == 2
    assert run_hook("git -C /x status", env) == 0


@pytest.mark.parametrize(
    "payload",
    [
        json.dumps({"tool_input": {"command": "git push --force"}}),
        json.dumps({"tool_input": {"command": "git -C /x push --force"}}, indent=2),
        '{"tool_input": {"command" : "git push --force"}}',
        json.dumps({"tool_input": {"command": 'echo "hi"; git push --force'}}),
        json.dumps({"tool_input": {"command": 'git -C "/a b" reset --hard'}}),
        json.dumps({"tool_input": {"command": "git\t-C\t/x\treset\t--hard"}}),
        r'{"tool_input": {"command": "\u0067it push \u002d-force"}}',
        '{"tool_input": {"command"\n:\n"git push --force"}}',
        r'{"tool_input": {"command": "echo \ud800; git push --force"}}',
    ],
)
def test_without_jq_the_payload_is_decoded_as_json(
    tmp_path: Path, payload: str
) -> None:
    env = path_with(tmp_path, ("cat", "grep", "sed", "python3"))
    assert run_payload(payload, env).returncode == 2


@pytest.mark.parametrize("colon", [":", ": ", " : ", "\t:\t", "\n:\n"])
def test_without_jq_and_python_fails_closed(tmp_path: Path, colon: str) -> None:
    env = path_with(tmp_path, ("cat", "grep", "sed"))
    payload = '{"tool_input": {"command"%s"git %s"}}'
    res_bad = run_payload(payload % (colon, "push --force"), env)
    res_ok = run_payload(payload % (colon, "status"), env)
    assert res_bad.returncode == 2
    assert res_ok.returncode == 2
    assert "neither jq nor python3" in res_ok.stderr


def test_without_python_only_the_original_text_is_checked(tmp_path: Path) -> None:
    env = path_with(tmp_path, ("cat", "grep", "sed", "jq"))
    assert run_hook("git push --force", env) == 2
    assert run_hook("git -C /x push --force", env) == 0


def test_lines_before_an_unbalanced_one_are_checked() -> None:
    assert run_hook("git -C /x push --force\necho 'unbalanced") == 2


def test_untokenizable_text_falls_back_to_the_original_check() -> None:
    assert run_hook("git push --force 'unbalanced") == 2
    assert run_hook("git -C /x push --force 'unbalanced") == 0


def test_a_failing_python_blocks(tmp_path: Path) -> None:
    env = path_with(tmp_path, ("cat", "grep", "sed", "jq"))
    stub = tmp_path / "python3"
    stub.write_text("#!/bin/sh\nexit 1\n")
    stub.chmod(0o755)
    result = hook_result("git -C /x status", env)
    assert result.returncode == 2
    assert "could not parse" in result.stderr


# ---- text handed to another shell (both the Claude hook and its Codex copy) ----

HOOKS = [HOOK, HOOK.parents[2] / ".codex/hooks/block-dangerous-commands.sh"]
WRAPPED_DANGEROUS = [
    'bash -c "git reset --hard"',
    '/bin/sh -c "git clean -fd"',
    'eval "git reset --hard"',
    'echo "git reset --hard" |\nbash',
    'echo "git reset --hard" | sh',
    "printf 'git push --force origin x\\n' | zsh",
    "bash <<'EOF'\necho EOF\ngit reset --hard\nEOF",
    'ls -la\neval "git reset --hard"',
    "cat > notes.md <<'EOF'\nhello\nEOF\nbash <<'EOF'\ngit reset --hard\nEOF",
    "sudo bash -c 'git clean -fdx'",
    'bash -lc "git push --force origin x"',
    "env bash -c 'git restore .'",
    "bash -euo pipefail -c 'git reset --hard'",
    "/usr/bin/dash -ec 'git branch -D x'",
    "command ksh -xc 'git checkout .'",
    "timeout 5 nohup ash -c 'git reset --hard'",
    'bash <<< "git reset --hard"',
    "cat <<'EOF' | bash\ngit reset --hard\nEOF",
    "bash -s <<'EOF'\ngit reset --hard\nEOF",
    # printf formatting into a shell (M3)
    "printf '%s\\n' 'git reset --hard' | bash",
    "printf '%s %s %s\\n' git reset --hard | bash",
    "printf '%s\\n' 'echo ok' 'git reset --hard' | bash",
    "printf '%b\\n' 'echo ok\\ngit reset --hard' | bash",
    "printf '%z' 'git reset --hard' | bash",  # unsupported specifier fails closed
    # ordered redirections where last fd-0 heredoc is dangerous (M4)
    "bash <<'A' <<'B'\necho ok\nA\ngit reset --hard\nB",
    # nested wrappers
    "bash -c \"sh -c 'git reset --hard'\"",
    "sudo env FOO=1 bash -c 'eval \"git clean -fd\"'",
    "eval 'bash -c \"echo git reset --hard | sh\"'",
    "echo \"$(bash -c 'git reset --hard')\"",
]
WRAPPED_HARMLESS = [
    'bash -c "git status"',
    "bash scripts/check.sh",
    "ls -la",
    "uv run pytest -q",
    "git log --oneline -3",
    "cat > notes.md <<EOF\ngit reset --hard\nEOF",
    "cat > notes.md <<'EOF'\ngit reset --hard\nEOF",
    'echo "git reset --hard" | cat',
    'echo "git reset --hard" > notes.md',
    "bash scripts/check.sh 'git reset --hard'",
    'eval "git status"',
    "bash -c 'echo \"git reset --hard\"'",
    'grep -c "git reset --hard" notes.md',
    # harmless formatted printf / echo into a shell (M3)
    "printf '# %s\\n' 'git reset --hard' | bash",
    "printf 'echo \"%s\"\\n' 'git reset --hard' | bash",
    "printf '%q\\n' 'git reset --hard' | bash",
    "echo 'echo \"git reset --hard\"' | bash",
    "printf '%b\\n' '\\0043 git reset --hard' | bash",
    "printf '%b\\n' '\\043 git reset --hard' | bash",
    "echo -e '\\0043 git reset --hard' | bash",
    "echo -e '\\043 git reset --hard' | bash",
    "printf 'echo git %d\\n' 010 | bash",
    "printf 'echo git %o\\n' 0755 | bash",
    # non-stdin fd redirections and superseded stdin redirections (M4)
    "bash 3<<'EOF'\ngit reset --hard\nEOF",
    'bash 3<<<"git reset --hard"',
    "bash <<'EOF' < /dev/null\ngit reset --hard\nEOF",
    "bash <<'EOF' 00</dev/null\ngit reset --hard\nEOF",
    "bash <<'EOF' 0<&-\ngit reset --hard\nEOF",
    "bash <<'EOF' 0>&-\ngit reset --hard\nEOF",
    'echo "git reset --hard" | bash < /dev/null',
    "bash <<'A' <<'B'\ngit reset --hard\nA\necho ok\nB",
    *ALLOWED,
]


@pytest.mark.parametrize("hook", HOOKS, ids=lambda p: p.parents[1].name)
@pytest.mark.parametrize("command", WRAPPED_DANGEROUS)
def test_blocks_text_handed_to_a_shell(hook: Path, command: str) -> None:
    payload = json.dumps({"tool_input": {"command": command}})
    res = subprocess.run(
        [BASH, str(hook)], input=payload, text=True, capture_output=True, check=False
    )
    assert res.returncode == 2, res.stderr


@pytest.mark.parametrize("hook", HOOKS, ids=lambda p: p.parents[1].name)
@pytest.mark.parametrize("command", WRAPPED_HARMLESS)
def test_allows_harmless_shell_and_heredoc_use(hook: Path, command: str) -> None:
    payload = json.dumps({"tool_input": {"command": command}})
    res = subprocess.run(
        [BASH, str(hook)], input=payload, text=True, capture_output=True, check=False
    )
    assert res.returncode == 0, res.stderr


def test_nesting_past_the_depth_limit_blocks() -> None:
    command = "git status"
    for _ in range(12):
        command = "eval " + shlex.quote(command)
    assert run_hook(command) == 2


@pytest.mark.parametrize("hook", HOOKS, ids=lambda p: p.parents[1].name)
def test_unsupported_printf_formatting_reports_printf_diagnostic(hook: Path) -> None:
    payload = json.dumps(
        {"tool_input": {"command": "printf '%z' 'git reset --hard' | bash"}}
    )
    res = subprocess.run(
        [BASH, str(hook)], input=payload, text=True, capture_output=True, check=False
    )
    assert res.returncode == 2
    assert (
        "unsupported or invalid printf formatting" in res.stderr
        and "ran out of time" not in res.stderr
    )
