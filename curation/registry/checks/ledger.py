"""Ledger checks: immutability, supersession, structure, carry-over, withdrawals."""

from __future__ import annotations

import json
import posixpath
import re
from datetime import date as date_cls
from pathlib import Path

from curation.registry.config import RegistryConfig
from curation.registry.ledger import (
    _is_trait_subject,
    _manifest_rounds,
    _round_of,
    _sha256,
    live_events,
    resolve_skill,
    superseded_ids,
    tracks_adoption,
)
from curation.registry.loaders import _round_files
from curation.registry.models import Event, RoundHeader
from curation.registry.vocab import (
    ADD_ALTERNATIVE_FROM,
    PLAYBOOK_KINDS,
    PRINCIPLE_PREFIX,
)

# The real copy of the skills tree, which `.claude/skills` links to.
AGENTS_SKILLS = ".agents/skills"


def check_immutable(cfg: RegistryConfig) -> list[str]:
    recorded = _manifest_rounds(cfg)
    present = {p.name: _sha256(p) for p in _round_files(cfg)}
    errors: list[str] = []
    for name, digest in recorded.items():
        if name not in present:
            errors.append(
                f"{name}: sealed round file has been DELETED — the ledger is append-only"
            )
        elif present[name] != digest:
            errors.append(
                f"{name}: sealed round file has been MODIFIED — the ledger is append-only"
            )
    return errors


def _check_supersession(events: list[Event], seen: set[str]) -> list[str]:
    """Targets exist, come earlier in ledger order, belong to the same subject,
    are superseded at most once, and chains are acyclic within a subject."""
    errors: list[str] = []
    by_id = {e.id: e for e in events}
    position = {e.id: i for i, e in enumerate(events)}
    superseded_by: dict[str, str] = {}
    for event in events:
        for target in event.supersedes:
            if target not in seen:
                errors.append(f"{event.id}: supersedes unknown event {target!r}")
                continue
            if target == event.id:
                errors.append(f"{event.id}: supersedes itself")
            elif position[target] > position[event.id]:
                errors.append(
                    f"{event.id}: supersedes {target}, which comes later in ledger order"
                )
            tgt = by_id[target]
            if tgt.subject != event.subject:
                errors.append(
                    f"{event.id}: supersedes {target} across subjects "
                    f"({event.subject} vs {tgt.subject})"
                )
            if target in superseded_by:
                errors.append(
                    f"{target}: superseded twice ({superseded_by[target]} and {event.id})"
                )
            superseded_by[target] = event.id
    # Acyclicity over the full supersedes graph (every edge, not just the first).
    WHITE, GREY, BLACK = 0, 1, 2
    color: dict[str, int] = {}
    cyclic: set[str] = set()

    def visit(node: str, stack: list[str]) -> None:
        color[node] = GREY
        stack.append(node)
        for nxt in by_id.get(node).supersedes if node in by_id else []:  # type: ignore[union-attr]
            if nxt not in by_id:
                continue
            if color.get(nxt, WHITE) == GREY:
                cyclic.update(stack[stack.index(nxt) :] + [nxt])
            elif color.get(nxt, WHITE) == WHITE:
                visit(nxt, stack)
        stack.pop()
        color[node] = BLACK

    for node in by_id:
        if color.get(node, WHITE) == WHITE:
            visit(node, [])
    for node in sorted(cyclic):
        errors.append(f"{node}: supersession chain is cyclic")
    return errors


def _check_structure(cfg: RegistryConfig) -> list[str]:
    """Each round file: exactly one header on line 1, round_id == filename stem,
    every event id belongs to that round."""
    errors: list[str] = []
    for path in _round_files(cfg):
        stem = path.stem
        lines = path.read_text(encoding="utf-8").splitlines()
        if not lines:
            errors.append(f"{path.name}: empty round file")
            continue
        # Physical lines: the header must be line 1, with no blank lines anywhere.
        for lineno, line in enumerate(lines, 1):
            if not line.strip():
                errors.append(
                    f"{path.name}:{lineno}: blank line (one JSON record per line)"
                )
                continue
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                continue
            is_header = rec.get("type") == "round"
            if lineno == 1:
                if not is_header:
                    errors.append(
                        f"{path.name}: physical first line must be a round header"
                    )
                elif rec.get("round_id") != stem:
                    errors.append(
                        f"{path.name}: header round_id {rec.get('round_id')!r} != filename"
                    )
            elif is_header:
                errors.append(f"{path.name}:{lineno}: a second round header")
            elif not str(rec.get("id", "")).startswith(f"{stem}:"):
                errors.append(
                    f"{path.name}:{lineno}: event {rec.get('id')!r} does not belong to {stem}"
                )
    return errors


def _check_carried_from(events: list[Event]) -> list[str]:
    """Each carried_from must name an *earlier* trait subject — not itself, not a
    capability subject, and not one introduced only later (§5, review #18)."""
    errors: list[str] = []
    seen_before: set[str] = set()
    for event in events:
        for carried in event.carried_from:
            if carried == event.subject:
                errors.append(f"{event.id}: carried_from {carried!r} is itself")
            elif not _is_trait_subject(carried):
                errors.append(
                    f"{event.id}: carried_from {carried!r} is not a trait subject"
                )
            elif carried not in seen_before:
                errors.append(
                    f"{event.id}: carried_from {carried!r} is not an earlier trait subject"
                )
        seen_before.add(event.subject)
    return errors


def _check_withdraws(events: list[Event], forward: dict[str, str]) -> list[str]:
    """An ours-side `update` withdraws only traits adopted into this skill or
    playbook (§5). A superseded `update` has no effect (§5b), so it is skipped.
    Reads raw adoptions: one superseded by an upstream reject is still a live
    obligation and remains withdrawable (review r3)."""
    errors: list[str] = []
    dead = superseded_ids(events)
    for event in events:
        if event.kind != "update" or not event.withdraws or event.id in dead:
            continue
        skill = resolve_skill(event.skill or "", forward)
        for subject in event.withdraws:
            adopted_here = any(
                e.kind == "adopt"
                and e.subject == subject
                and e.skill
                and tracks_adoption(e.skill)
                and resolve_skill(e.skill, forward) == skill
                for e in events
            )
            if not adopted_here:
                errors.append(
                    f"{event.id}: withdraws {subject!r} but no adopt event targets "
                    f"{event.skill!r}"
                )
    return errors


def _check_adopt_merged_adaptation(
    headers: list[RoundHeader], events: list[Event]
) -> list[str]:
    """An `adopt-merged` capability event outside a trait-level round must carry
    `adaptation` (README §5, review #4); inside one it is optional."""
    trait_rounds = {h.round_id for h in headers if h.trait_level}
    errors: list[str] = []
    for event in events:
        if (
            event.kind == "adopt-merged"
            and not _is_trait_subject(event.subject)
            and event.adaptation is None
            and _round_of(event) not in trait_rounds
        ):
            errors.append(
                f"{event.id}: adopt-merged needs `adaptation` outside a trait-level round"
            )
    return errors


def reuse_errors(events: list[Event]) -> list[str]:
    """An `add` may not reintroduce a name an earlier live `rename`/`merge`
    forwards: lifecycle resolution is one timeless name map, so the new skill's
    events would land in the survivor's record, and a renamed-away playbook
    path would forward its adoptions to the new one. A skill is tracked by its
    plain name, a playbook by its `doc:` path; for a playbook an `update` is
    refused too, since it would make the old path a hashed holder again. A
    retired playbook comes back only through an `add`, never an `update`. A
    playbook `retire` follows an effective `add` or `update` on its path, so a
    path never tracked, already retired or renamed away cannot be retired;
    `record` and `check` both apply this. A superseded lifecycle event retires
    nothing."""
    errors: list[str] = []
    retiring: dict[str, Event] = {}
    removed: dict[str, Event] = {}  # retired playbooks, until a later `add`
    last: dict[str, Event] = {}  # each `doc:` subject's effective event so far
    for event in live_events(events):
        if event.subject.startswith("ours:"):
            name = event.subject[len("ours:") :]
        elif event.subject.startswith("doc:"):
            name = event.subject
            prior = last.get(name)
            last[name] = event
            if event.kind == "retire" and (
                prior is None or prior.kind not in PLAYBOOK_KINDS
            ):
                errors.append(
                    f"{event.id}: {name} has no effective `add` or `update` to retire"
                )
        else:
            continue
        if event.kind in {"rename", "merge"} and event.skill:
            retiring.setdefault(name, event)
        elif name.startswith("doc:") and event.kind == "retire":
            removed[name] = event
        elif name.startswith("doc:") and event.kind == "add":
            removed.pop(name, None)
        if name in removed and event.kind == "update":
            by = removed[name]
            errors.append(
                f"{event.id}: update on {name!r}, retired by {by.id}; "
                f"`add` brings a retired playbook back"
            )
        elif name in retiring and (
            event.kind == "add" or (event.kind == "update" and name.startswith("doc:"))
        ):
            by = retiring[name]
            errors.append(
                f"{event.id}: {event.kind} reintroduces {name!r}, "
                f"retired by {by.kind} {by.id}"
            )
    return errors


_PATH_LINE_RE = re.compile(r"^(.+):(\d+)$")


def _own_paths(cfg: RegistryConfig, subject: str) -> tuple[list[str], list[Path]]:
    """The files and folders of the unit an `add` creates, so it cannot cite
    itself: as normalised repository paths in every spelling of the skills
    tree (checked before resolution, so a symlink cannot hide one), and
    resolved, primary file included (checked after)."""
    root = cfg.repo_root
    view = cfg.skills_dir.relative_to(root).as_posix()
    if subject.startswith("doc:"):
        rel = subject[len("doc:") :]
        own = [rel, rel.removesuffix(".md")]
    else:
        name = subject[len("ours:") :]
        if name.startswith(PRINCIPLE_PREFIX):
            stem = name.removeprefix(PRINCIPLE_PREFIX)
            own = [(cfg.principles_dir / f"{stem}.md").relative_to(root).as_posix()]
        else:
            own = [f"{view}/{name}", f"{view}/{name}/SKILL.md"]
    spellings = {view, AGENTS_SKILLS}
    lexical = sorted(
        {
            posixpath.normpath(other + p[len(view) :])
            if p.startswith(view + "/")
            else p
            for p in own
            for other in spellings
        }
    )
    return lexical, [(root / p).resolve() for p in lexical]


def _qualifies(
    cfg: RegistryConfig, entry: str, own: tuple[list[str], list[Path]]
) -> bool:
    """`entry` is `<repo-relative path>:<line>` naming an existing line of a
    readable text file inside the repository and outside the added unit.
    Whether that unit is the nearest alternative is the reviewer's call. Any
    malformed, unresolvable or unreadable candidate is non-qualifying."""
    lexical, resolved = own
    try:
        found = _PATH_LINE_RE.match(entry)
        if found is None:
            return False
        rel, line = found.group(1).strip(), int(found.group(2))
        if not rel or rel.startswith("/"):
            return False
        named = posixpath.normpath(rel)
        if any(named == o or named.startswith(o + "/") for o in lexical):
            return False
        root = cfg.repo_root.resolve()
        path = (cfg.repo_root / rel).resolve()
        if path == root or not path.is_relative_to(root):
            return False
        if any(path == o or path.is_relative_to(o) for o in resolved):
            return False
        lines = path.read_text(encoding="utf-8").splitlines()
    except (ValueError, OSError, OverflowError, RuntimeError):
        return False  # UnicodeDecodeError is a ValueError
    return 1 <= line <= len(lines)


def add_alternative_errors(cfg: RegistryConfig, events: list[Event]) -> list[str]:
    """An ours-side `add` dated on or after `ADD_ALTERNATIVE_FROM` cites the
    nearest existing alternative to the new unit in `evidence` as a resolvable
    repository `path:line` outside the unit itself (README §5). Callers pass
    only events not yet sealed: a sealed citation is never re-failed by a
    later edit or retirement."""
    cutoff = date_cls.fromisoformat(ADD_ALTERNATIVE_FROM)
    errors: list[str] = []
    for event in events:
        if (
            event.kind != "add"
            or date_cls.fromisoformat(event.date) < cutoff
            or not event.subject.startswith(("ours:", "doc:"))
        ):
            continue
        own = _own_paths(cfg, event.subject)
        if not any(_qualifies(cfg, e, own) for e in event.evidence):
            errors.append(
                f"{event.id}: an `add` cites its nearest existing alternative as a "
                f"repository `path:line` in `evidence` (README §5)"
            )
    return errors


def unsealed_events(cfg: RegistryConfig, events: list[Event]) -> list[Event]:
    """The events of rounds `MANIFEST.json` has not sealed."""
    sealed = {name.removesuffix(".jsonl") for name in _manifest_rounds(cfg)}
    return [e for e in events if _round_of(e) not in sealed]
