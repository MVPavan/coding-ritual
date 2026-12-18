#!/usr/bin/env python3
"""Generate a Markdown reference of the full bd CLI from its own --help output.

Walks every command and subcommand recursively and records usage, aliases,
examples, local flags and global flags. `--help` never opens a database.

    python3 harness_lifecycle/beads/bd-cli-reference.py > harness_lifecycle/beads/cli-<version>.md
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
from typing import Any

BD = sys.argv[1] if len(sys.argv) > 1 else "bd"
# Headings in cobra help that are not command groups.
NON_COMMAND = {"Usage", "Aliases", "Examples", "Flags", "Global Flags"}
FLAG_RE = re.compile(r"^\s+(?:(-\w), )?(--[\w-]+)(?: (\S+))?\s{2,}(.*)$")
ENTRY_RE = re.compile(r"^  ([a-z][\w-]*)\s{2,}(.*)$")
GLOBAL_NAMES: set[str] = set()


class CommandError(RuntimeError):
    """Raised when invoking `bd` returns a non-zero exit code or empty output."""


def help_text(path: list[str]) -> str:
    cmd = [BD, *path, "--help"]
    out = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        env={**os.environ, "NO_COLOR": "1", "TERM": "dumb"},
        check=False,
    )
    if out.returncode != 0:
        detail = (out.stderr or out.stdout).strip()
        cmd_str = " ".join(["bd", *path, "--help"])
        raise CommandError(f"command failed (rc={out.returncode}): {cmd_str}: {detail}")
    return out.stdout + (out.stderr if not out.stdout else "")


def split_sections(text: str) -> tuple[str, list[tuple[str, list[str]]]]:
    """Return (description, [(heading, [lines])]) using cobra's layout."""
    desc: list[str] = []
    sections: list[tuple[str, list[str]]] = []
    cur: tuple[str, list[str]] | None = None
    for line in text.splitlines():
        m = re.match(r"^([A-Z][\w &/-]*):\s*$", line)
        if m:
            cur = (m.group(1), [])
            sections.append(cur)
        elif cur is None:
            desc.append(line)
        else:
            cur[1].append(line)
    return "\n".join(desc).strip(), sections


def parse_flags(lines: list[str]) -> list[dict[str, str]]:
    flags: list[dict[str, str]] = []
    last: dict[str, str] | None = None
    for line in lines:
        m = FLAG_RE.match(line)
        if m:
            short, long_, typ, text = m.groups()
            last = {"short": short or "", "long": long_, "type": typ or "", "desc": text.strip()}
            flags.append(last)
        elif last and line.strip():
            last["desc"] += " " + line.strip()
    return flags


def crawl(path: list[str], seen: set[str]) -> dict[str, Any] | None:
    text = help_text(path)
    desc, sections = split_sections(text)
    raw_usage: list[str] = next((s for h, s in sections if h == "Usage"), [])
    usage = [u.strip() for u in raw_usage if u.strip()]
    # The help really belongs to this path only if its usage line names it.
    if path and not any(u.startswith(" ".join(["bd", *path])) for u in usage):
        return None
    raw_groups: list[tuple[str, list[tuple[str, str]], list[str]]] = []
    node: dict[str, Any] = {
        "path": path,
        "desc": desc,
        "usage": usage,
        "groups": [],
        "children": [],
        "aliases": "",
        "examples": "",
        "flags": [],
        "global": [],
    }
    for heading, lines in sections:
        if heading == "Aliases":
            node["aliases"] = " ".join(ln.strip() for ln in lines if ln.strip())
        elif heading == "Examples":
            node["examples"] = "\n".join(lines).strip("\n")
        elif heading == "Flags":
            node["flags"] = parse_flags(lines)
        elif heading == "Global Flags":
            node["global"] = parse_flags(lines)
        elif heading not in NON_COMMAND:
            entries = [
                (m.group(1), m.group(2).strip())
                for m in (ENTRY_RE.match(ln) for ln in lines)
                if m is not None
            ]
            raw_groups.append((heading, entries, lines))
    groups: list[tuple[str, list[tuple[str, str]]]] = []
    for heading, entries, lines in raw_groups:
        kept: list[tuple[str, str]] = []
        for name, summary in entries:
            child = [*path, name]
            key = " ".join(child)
            if name == "help":
                kept.append((name, summary))
                continue
            if key in seen:
                continue
            seen.add(key)
            sub = crawl(child, seen)
            if sub:
                node["children"].append(sub)
                kept.append((name, summary))
        if kept:
            groups.append((heading, kept))
        else:  # a field or value list in the long description, not commands
            node["desc"] += f"\n\n{heading}:\n" + "\n".join(lines).rstrip()
    node["groups"] = groups
    return node


def md_escape(s: str) -> str:
    return s.replace("|", "\\|")


def flag_table(flags: list[dict[str, str]]) -> str:
    rows = ["| Flag | Short | Type | Description |", "|---|---|---|---|"]
    for f in flags:
        short = f"`{f['short']}`" if f["short"] else ""
        rows.append(f"| `{f['long']}` | {short} | {f['type']} | {md_escape(f['desc'])} |")
    return "\n".join(rows)


def slug(path: list[str]) -> str:
    return "bd-" + "-".join(path) if path else "bd"


def toc(node: dict[str, Any], depth: int = 0, out: list[str] | None = None) -> list[str]:
    result = [] if out is None else out
    for c in node["children"]:
        summary = next((d for _, es in node["groups"] for n, d in es if n == c["path"][-1]), "")
        result.append(f"{'  ' * depth}- [`bd {' '.join(c['path'])}`](#{slug(c['path'])}) — {md_escape(summary)}")
        toc(c, depth + 1, result)
    return result


def render(node: dict[str, Any], out: list[str]) -> None:
    name = " ".join(["bd", *node["path"]])
    level = min(2 + len(node["path"]) - 1, 6) if node["path"] else 2
    out.append(f'<a id="{slug(node["path"])}"></a>\n\n{"#" * level} `{name}`\n')
    if node["desc"]:
        out.append("```text\n" + node["desc"] + "\n```\n")
    if node["usage"]:
        out.append("**Usage**\n\n```text\n" + "\n".join(node["usage"]) + "\n```\n")
    if node["aliases"]:
        out.append(f"**Aliases:** `{node['aliases']}`\n")
    for heading, entries in node["groups"]:
        out.append(
            f"**{heading}**\n\n"
            + "\n".join(
                f"- [`{n}`](#{slug([*node['path'], n])}) — {md_escape(d)}" if n != "help" else f"- `help` — {md_escape(d)}"
                for n, d in entries
            )
            + "\n"
        )
    if node["examples"]:
        out.append("**Examples**\n\n```text\n" + node["examples"] + "\n```\n")
    if node["flags"]:
        out.append("**Flags**\n\n" + flag_table(node["flags"]) + "\n")
    shadowed = [f["long"] for f in node["flags"] if f["long"] in GLOBAL_NAMES and node["path"]]
    if shadowed:
        out.append(
            "Local definitions override the global flags "
            + ", ".join(f"`{x}`" for x in shadowed)
            + " for this command.\n"
        )
    for c in node["children"]:
        render(c, out)


def count(node: dict[str, Any]) -> int:
    return 1 + sum(count(c) for c in node["children"])


def main() -> int:
    try:
        root = crawl([], set())
        if root is None or not root["children"]:
            raise CommandError("command failed (rc=1): bd --help: no subcommands discovered")
        # Children print the root's persistent flags under "Global Flags".
        globals_: list[dict[str, str]] = root["children"][0]["global"]
        global_names = {f["long"] for f in globals_}
        GLOBAL_NAMES.update(global_names)
        ver_proc = subprocess.run([BD, "version"], capture_output=True, text=True, check=False)
        if ver_proc.returncode != 0 or not ver_proc.stdout.strip():
            detail = (ver_proc.stderr or ver_proc.stdout).strip()
            raise CommandError(f"command failed (rc={ver_proc.returncode}): bd version: {detail}")
        version = ver_proc.stdout.split("\n")[0].strip()
    except CommandError as exc:
        sys.stderr.write(f"bd-cli-reference: {exc}\n")
        return 1

    intro = (
        f"Generated from `bd --help` output by `harness_lifecycle/beads/bd-cli-reference.py`; "
        f"{count(root) - 1} commands. Regenerate after every bd upgrade and keep the "
        f"version in the file name. Global flags apply to every command and are "
        f"listed once below; each command lists only its own flags. Hidden internal "
        f"commands in 1.3.0 (not shown by `--help`, so not covered here): `db-proxy-child`, "
        f"`cursor-hook`, `codex-hook` and the metrics sender.\n"
    )
    out = [
        f"# bd CLI reference — {version}\n",
        intro,
        "## Command tree\n",
        "\n".join(toc(root)) + "\n",
        "## Global flags\n",
        flag_table(globals_) + "\n",
        "## Commands\n",
    ]
    render(dict(root, flags=[f for f in root["flags"] if f["long"] not in global_names]), out)
    sys.stdout.write("\n".join(out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
