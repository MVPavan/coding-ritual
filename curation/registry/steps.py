"""Playbooks and their steps: the registry's step lists (unit-kinds St1-St3).

A playbook is `<playbooks_dir>/<name>.md`; files in its subfolders are its
references, never playbooks. The file gives the playbook's name and path; its
`doc:<path>` entry in `traits/ours.yaml` is the one source of its own traits
and its ordered steps (St2), and its router line the one source of its purpose.
The file holds only what an agent reads, so it never opens with a `---`
metadata block.
"""

from __future__ import annotations

import hashlib
import json
import posixpath
import re
import subprocess
from pathlib import Path
from typing import Literal

import yaml
from pydantic import Field, model_validator

from curation.registry.config import RegistryConfig
from curation.registry.loaders import (
    OURS_TRAITS_FILE,
    clean_routes,
    is_playbook_key,
    load_yaml,
    router_line_in,
)
from curation.registry.models import StrictModel, _check_trait_ids
from curation.registry.vocab import PLAYBOOK_PREFIX
from curation.scan.catalog import folder_files, hash_files

# A call names a unit by kind and name (St1); a reference is a load, not a call.
CALL_KINDS = ("skill", "playbook")


class Action(StrictModel):
    """One own action of a step, described by a trait (T3)."""

    trait: str

    @model_validator(mode="after")
    def _check(self) -> Action:
        _check_trait_ids([self.trait], "trait")
        return self


class Call(StrictModel):
    """One call of a step: `to` a unit, the callee traits the step relies on (`needs`; absent means all), and a condition on this call
    only (`when`)."""

    to: str
    needs: list[str] = Field(default_factory=list)
    when: str | None = None

    @model_validator(mode="after")
    def _check(self) -> Call:
        _check_trait_ids(self.needs, "needs")
        return self

    def label(self) -> str:
        out = self.to
        if self.needs:
            out += f" needs [{', '.join(self.needs)}]"
        if self.when:
            out += f" (when: {self.when})"
        return out


class Load(StrictModel):
    """One reference a step reads, by path relative to the playbook file, and
    a condition on this load only. A load is not a call (St1: B3 does not
    apply)."""

    path: str
    when: str | None = None

    def label(self) -> str:
        return f"{self.path} (when: {self.when})" if self.when else self.path


class Step(StrictModel):
    """One position in a playbook's list (St1)."""

    id: str
    when: str
    actions: list[Action] = Field(default_factory=list)
    calls: list[Call] = Field(default_factory=list)
    loads: list[Load] = Field(default_factory=list)

    @model_validator(mode="after")
    def _check(self) -> Step:
        if not (self.actions or self.calls or self.loads):
            raise ValueError(f"{self.id}: a step has an action, a call or a load")
        return self

    @property
    def traits(self) -> list[str]:
        return [a.trait for a in self.actions]

    def signature(self) -> set[str]:
        """What the step does: its action traits, calls and loads."""
        return (
            {f"trait:{t}" for t in self.traits}
            | {f"call:{c.to}" for c in self.calls}
            | {f"load:{x.path}" for x in self.loads}
        )


class Playbook(StrictModel):
    """A playbook's `traits/ours.yaml` entry, plus its name and
    repository-relative path from its file."""

    name: str
    path: str
    traits: list[str] = Field(default_factory=list)
    steps: list[Step]

    @model_validator(mode="after")
    def _check(self) -> Playbook:
        _check_trait_ids(self.traits, "traits")
        if not self.steps:
            raise ValueError("a playbook has at least one step")
        return self

    @property
    def holder(self) -> str:
        """The `doc:` key under which the playbook holds traits; ledger adopts
        target the playbook file the same way (T3)."""
        return f"doc:{self.path}"

    @property
    def references_dir(self) -> str:
        """The playbook's own reference folder, `playbooks/<name>/` (F3)."""
        return posixpath.join(posixpath.dirname(self.path), self.name)

    def load_path(self, load: Load) -> str | None:
        """A load's repository path (the registry's `doc:` identity, St1), or
        None unless it lies under the playbook's own reference folder: a
        reference belongs to one playbook (F1, F3), and a file directly in
        the playbooks folder is a playbook, which a step calls."""
        if load.path.startswith("/"):
            return None
        folder = posixpath.dirname(self.path)
        resolved = posixpath.normpath(posixpath.join(folder, load.path))
        if not resolved.startswith(self.references_dir + "/"):
            return None
        return resolved

    def unit_traits(self) -> list[str]:
        """The traits the playbook holds: its own, then each step's actions,
        first occurrence kept (T3: never a callee's)."""
        out: list[str] = []
        for tid in self.traits + [t for s in self.steps for t in s.traits]:
            if tid not in out:
                out.append(tid)
        return out


# Before cr-r2pa.3.25 the entry was the playbook file's leading `---` block;
# only `playbook_at` reads that, for a revision from before the move.
_FRONTMATTER_RE = re.compile(r"\A---\n(.*?\n)---\n", re.DOTALL)
_PLAIN_WHEN_RE = re.compile(
    r"""^[ \t]*(?:-[ \t]+)?(?:when|"when"|'when'):[ \t]+(?![ \t"'|>]).* #""",
    re.MULTILINE,
)
# A top-level key line of `ours.yaml`: a playbook entry runs from its key line
# to the next line that starts in column 0 with neither a space nor a comment.
_TOP_KEY_RE = re.compile(r"""^(?:"([^"]*)"|'([^']*)'|([^\s#"'][^\n]*?)):(?:[ \t]|$)""")
OURS_WHERE = f"traits/{OURS_TRAITS_FILE}"


def _playbook_entries_text(cfg: RegistryConfig, text: str) -> str:
    """The lines of `ours.yaml` text that belong to playbook entries, so the
    `when:` guard never reads a skill's note or another `doc:` entry."""
    out: list[str] = []
    inside = False
    for line in text.splitlines(keepends=True):
        if line[:1] not in ("", " ", "\t", "#", "\n", "\r"):
            key = _TOP_KEY_RE.match(line)
            name = next((g for g in key.groups() if g is not None), "") if key else ""
            inside = is_playbook_key(cfg, name)
        if inside:
            out.append(line)
    return "".join(out)


def _refuse_cut_when(text: str) -> None:
    """YAML ends a plain scalar at ' #', so a `when:` holding one is cut short."""
    truncated = _PLAIN_WHEN_RE.search(text)
    if truncated is not None:
        raise ValueError(
            f"YAML cuts a plain `when:` at ' #': quote it or write full step IDs: "
            f"{truncated.group(0).strip()}"
        )


def opens_with_metadata(text: str) -> bool:
    """The file's first line is `---`: a metadata block, which a playbook file
    no longer carries."""
    return text.split("\n", 1)[0].rstrip() == "---"


# Entries before cr-r2pa.3.40 held a `trigger`; the router line replaced it.
_RETIRED_ENTRY_KEYS = ("trigger",)


def parse_playbook(
    name: str, path: str, raw: object, *, historical: bool = False
) -> Playbook:
    """One playbook from its entry; raises ValueError naming the problem. A
    `historical` entry (read at a past revision) drops keys since retired."""
    if not isinstance(raw, dict):
        raise TypeError("a playbook's entry must be a mapping")
    if "name" in raw or "path" in raw:
        raise ValueError("`name` and `path` come from the file, not the entry")
    if historical:
        raw = {k: v for k, v in raw.items() if k not in _RETIRED_ENTRY_KEYS}
    return Playbook.model_validate({"name": name, "path": path, **raw})


def playbook_files(cfg: RegistryConfig) -> list[Path]:
    """The playbook files: `*.md` directly in the playbooks folder."""
    folder = cfg.playbooks_dir
    return sorted(folder.glob("*.md")) if folder.is_dir() else []


def playbook_relpath(cfg: RegistryConfig, name: str) -> str:
    return str((cfg.playbooks_dir / f"{name}.md").relative_to(cfg.repo_root))


def playbook_tree_hash(cfg: RegistryConfig, rel: str) -> str | None:
    """A playbook's identity as a ledger target (`doc:<rel>`): its file, every
    file in its reference folder `playbooks/<name>/` (F3) and its
    `traits/ours.yaml` entry, so a reference or metadata edit changes it as a
    body edit does. Files are framed like `doc:` hashes, by repository path;
    the entry is hashed as parsed (its comments are not), after them. With no
    reference folder and no entry it equals the file's own `doc:` hash. None
    when the entry does not validate: `load_playbooks` reports why, and a raw
    entry may hold values JSON cannot frame."""
    file = cfg.repo_root / rel
    refs = file.with_suffix("")
    files = [file] + (folder_files(refs) if refs.is_dir() else [])
    digest = hash_files(cfg.repo_root, files)
    try:
        entry = _entries(cfg, _ours_text(cfg)).get(rel)
    except yaml.YAMLError:
        entry = None  # `load_traits` reports it
    if entry is None:
        return digest
    try:
        parse_playbook(posixpath.splitext(posixpath.basename(rel))[0], rel, entry)
    except Exception:  # noqa: BLE001 - `load_playbooks` reports the error
        return None
    meta = json.dumps(entry, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    framed = f"{digest}\0{OURS_WHERE}:doc:{rel}\0{meta}"
    return hashlib.sha256(framed.encode("utf-8")).hexdigest()


def _entries(cfg: RegistryConfig, text: str) -> dict[str, object]:
    """The playbook entries of an `ours.yaml` text, by repository path."""
    raw = load_yaml(text) if text else None
    if not isinstance(raw, dict):
        return {}
    return {
        k[len("doc:") :]: v
        for k, v in raw.items()
        if isinstance(k, str) and is_playbook_key(cfg, k)
    }


def _ours_text(cfg: RegistryConfig) -> str:
    path = cfg.traits_dir / OURS_TRAITS_FILE
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def playbook_entry_paths(cfg: RegistryConfig) -> set[str]:
    """The repository path of every playbook entry in `traits/ours.yaml`
    (none when it does not parse; `load_traits` reports that)."""
    try:
        return set(_entries(cfg, _ours_text(cfg)))
    except yaml.YAMLError:
        return set()


def load_playbooks(cfg: RegistryConfig) -> tuple[dict[str, Playbook], list[str]]:
    """Every playbook by name, its metadata from its `traits/ours.yaml` entry;
    errors one per file: a file with no entry, a file that opens with a `---`
    block, and parse or schema errors. An entry with no file is a ledger
    question (`checks.playbooks.playbook_ledger_errors`)."""
    text = _ours_text(cfg)
    errors: list[str] = []
    try:
        _refuse_cut_when(_playbook_entries_text(cfg, text))
    except ValueError as exc:
        errors.append(f"{OURS_WHERE}: {exc}")
    try:
        entries = _entries(cfg, text)
    except yaml.YAMLError:
        return {}, [*errors, f"{OURS_WHERE}: does not parse, so no playbook was read"]
    out: dict[str, Playbook] = {}
    for file in playbook_files(cfg):
        rel = str(file.relative_to(cfg.repo_root))
        if opens_with_metadata(file.read_text(encoding="utf-8")):
            errors.append(
                f"{rel}: opens with a `---` metadata block; a playbook's "
                f"traits and steps live in its {OURS_WHERE} entry `doc:{rel}`"
            )
            continue
        if rel not in entries:
            errors.append(f"{rel}: no {OURS_WHERE} entry `doc:{rel}`")
            continue
        try:
            out[file.stem] = parse_playbook(file.stem, rel, entries[rel])
        except Exception as exc:  # noqa: BLE001 - surfaced as a validation error
            errors.append(f"{rel}: {exc}")
    return out, errors


# --- per-step changes between two revisions (St3) ------------------------------

ChangeKind = Literal[
    "added",
    "removed",
    "moved",
    "condition",
    "traits",
    "calls",
    "loads",
    "purpose",
    "playbook-traits",
]


class StepChange(StrictModel):
    kind: ChangeKind
    step: str
    detail: str = ""


def _pair(old: list[Step], new: list[Step]) -> list[tuple[int, int]]:
    """(old index, new index) pairs, one to one. Steps pair by what they do,
    not by number, so renumbering is no change: first identical signatures,
    preferring the same condition, then the nearest position (so repeated
    signatures still pair by condition); then the most shared traits, calls
    and loads, then the same condition, then the nearest position. A step
    sharing nothing with any other stays unpaired, and a split pairs one part
    and adds the other."""
    pairs: list[tuple[int, int]] = []
    free_old = set(range(len(old)))
    free_new = set(range(len(new)))

    def take(candidates: list[tuple[int, ...]]) -> None:
        for *_, i, j in sorted(candidates):
            if i in free_old and j in free_new:
                pairs.append((i, j))
                free_old.discard(i)
                free_new.discard(j)

    take(
        [
            (-int(old[i].when == new[j].when), abs(i - j), i, j)
            for i in free_old
            for j in free_new
            if old[i].signature() == new[j].signature()
        ]
    )
    candidates: list[tuple[int, ...]] = []
    for i in free_old:
        for j in free_new:
            shared = len(old[i].signature() & new[j].signature())
            same_when = int(old[i].when == new[j].when)
            if shared or same_when:
                candidates.append((-shared, -same_when, abs(i - j), i, j))
    take(candidates)
    return sorted(pairs, key=lambda p: p[1])


def _kept_order(olds: list[int]) -> set[int]:
    """The longest increasing subsequence of old positions (taken in new
    order); ties keep earlier old positions. Old positions outside it moved."""
    n = len(olds)
    longest = [1] * n  # longest increasing run starting at each index
    for i in range(n - 1, -1, -1):
        for j in range(i + 1, n):
            if olds[j] > olds[i]:
                longest[i] = max(longest[i], longest[j] + 1)
    kept: set[int] = set()
    need = max(longest, default=0)
    last, start = -1, 0
    while need:
        options = [k for k in range(start, n) if longest[k] == need and olds[k] > last]
        k = min(options, key=lambda x: olds[x])
        kept.add(olds[k])
        last, start, need = olds[k], k + 1, need - 1
    return kept


def _diff_list(before: list[str], after: list[str]) -> str:
    gone = [f"-{x}" for x in before if x not in after]
    came = [f"+{x}" for x in after if x not in before]
    return " ".join(gone + came)


def step_changes(
    old: Playbook | None,
    new: Playbook | None,
    purposes: tuple[str, str] = ("", ""),
) -> list[StepChange]:
    """Per-step changes from `old` to `new` (St3): added, removed, moved,
    condition, traits, calls and loads changed, plus the playbook's purpose
    (its router line at each side, `purposes`) and own traits. A wording edit
    outside these fields is no change."""
    if old is None and new is None:
        return []
    if old is None or new is None:
        kind: ChangeKind = "added" if old is None else "removed"
        book = new if old is None else old
        assert book is not None
        return [StepChange(kind=kind, step=s.id, detail=s.when) for s in book.steps]
    changes: list[StepChange] = []
    if purposes[0] != purposes[1]:
        changes.append(StepChange(kind="purpose", step=new.name, detail=purposes[1]))
    if set(old.traits) != set(new.traits):
        changes.append(
            StepChange(
                kind="playbook-traits",
                step=new.name,
                detail=_diff_list(old.traits, new.traits),
            )
        )
    pairs = _pair(old.steps, new.steps)
    kept = _kept_order([i for i, _ in pairs])
    paired_old = {i for i, _ in pairs}
    paired_new = {j for _, j in pairs}
    for i, step in enumerate(old.steps):
        if i not in paired_old:
            changes.append(StepChange(kind="removed", step=step.id, detail=step.when))
    for j, step in enumerate(new.steps):
        if j not in paired_new:
            changes.append(StepChange(kind="added", step=step.id, detail=step.when))
    for i, j in pairs:
        a, b = old.steps[i], new.steps[j]
        name = a.id if a.id == b.id else f"{a.id} → {b.id}"
        if i not in kept:
            changes.append(StepChange(kind="moved", step=name))
        if a.when != b.when:
            changes.append(
                StepChange(kind="condition", step=name, detail=f"{a.when} → {b.when}")
            )
        if set(a.traits) != set(b.traits):
            changes.append(
                StepChange(
                    kind="traits", step=name, detail=_diff_list(a.traits, b.traits)
                )
            )
        for kind, before, after in (
            ("calls", [c.label() for c in a.calls], [c.label() for c in b.calls]),
            ("loads", [x.label() for x in a.loads], [x.label() for x in b.loads]),
        ):
            if set(before) != set(after):
                changes.append(
                    StepChange(kind=kind, step=name, detail=_diff_list(before, after))
                )
    return changes


GIT_TIMEOUT = 15


AGENTS_SKILLS = ".agents/skills"


def _paths_at_revision(cfg: RegistryConfig, rel: str) -> list[str]:
    """Where `rel` (a path under the `.claude/skills` view) is stored in a
    commit: git reads the tree, never through the view's links, so the real
    copy `.agents/skills/...` first, then the pre-migration `.claude/skills/...`."""
    view = cfg.skills_dir.relative_to(cfg.repo_root).as_posix()
    if view != AGENTS_SKILLS and rel.startswith(view + "/"):
        return [AGENTS_SKILLS + rel[len(view) :], rel]
    return [rel]


def _git_show(cfg: RegistryConfig, rev: str, paths: list[str]) -> str | None:
    """The first of `paths` present in commit `rev`, or None."""
    root = str(cfg.repo_root)
    try:
        for path in paths:
            shown = subprocess.run(
                ["git", "-C", root, "show", f"{rev}:{path}"],
                capture_output=True,
                timeout=GIT_TIMEOUT,
                check=False,
            )
            if shown.returncode == 0:
                return shown.stdout.decode("utf-8")
    except (OSError, subprocess.SubprocessError) as exc:
        raise SystemExit(f"git failed: {exc}") from exc
    return None


def _verify_commit(cfg: RegistryConfig, rev: str) -> None:
    try:
        check = subprocess.run(
            [
                "git",
                "-C",
                str(cfg.repo_root),
                "rev-parse",
                "--verify",
                "--quiet",
                f"{rev}^{{commit}}",
            ],
            capture_output=True,
            timeout=GIT_TIMEOUT,
            check=False,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        raise SystemExit(f"git failed: {exc}") from exc
    if check.returncode != 0:
        raise SystemExit(f"{rev!r} is not a commit")


def playbook_at(cfg: RegistryConfig, name: str, rev: str | None) -> Playbook | None:
    """The playbook at git revision `rev` (the working tree when None); None
    when the file is absent there. Its metadata is its `traits/ours.yaml`
    entry at that revision, or, at a revision from before the move, the
    file's own `---` block. Raises SystemExit on a bad revision or an
    unparseable playbook."""
    rel = playbook_relpath(cfg, name)
    ours_rel = (cfg.traits_dir / OURS_TRAITS_FILE).relative_to(cfg.repo_root)
    if rev is None:
        file = cfg.repo_root / rel
        if not file.is_file():
            return None
        text = file.read_text(encoding="utf-8")
        ours = _ours_text(cfg)
    else:
        _verify_commit(cfg, rev)
        shown = _git_show(cfg, rev, _paths_at_revision(cfg, rel))
        if shown is None:
            return None
        text = shown
        ours = _git_show(cfg, rev, [ours_rel.as_posix()]) or ""
    raw: object
    try:
        legacy = _FRONTMATTER_RE.match(text) if rev is not None else None
        try:
            entries = _entries(cfg, ours)
        except yaml.YAMLError:
            if legacy is None:
                raise
            entries = {}
        if rel in entries:
            # A migrated revision: the entry is the one source, as in the
            # working tree, whatever block the file carries.
            if opens_with_metadata(text):
                raise ValueError("opens with a `---` metadata block")
            _refuse_cut_when(_playbook_entries_text(cfg, ours))
            raw = entries[rel]
        elif legacy is not None:
            # A revision from before the move: the file's own block.
            _refuse_cut_when(legacy.group(1))
            raw = load_yaml(legacy.group(1))
        else:
            if opens_with_metadata(text):
                raise ValueError("opens with a `---` metadata block")
            raise ValueError(f"no {OURS_WHERE} entry `doc:{rel}`")
        return parse_playbook(name, rel, raw, historical=rev is not None)
    except Exception as exc:
        raise SystemExit(f"{rel} at {rev or 'the working tree'}: {exc}") from exc


def purpose_at(cfg: RegistryConfig, name: str, rev: str | None) -> str:
    """The playbook's router line at git revision `rev` (the working tree when
    None): its one purpose text; empty when it has none there."""
    unit = f"{PLAYBOOK_PREFIX}{name}"
    router_rel = cfg.router_path.relative_to(cfg.repo_root).as_posix()
    routes_rel = posixpath.join(posixpath.dirname(router_rel), "routes.md")
    if rev is None:
        router_file = cfg.repo_root / router_rel
        routes_file = cfg.repo_root / routes_rel
        router = (
            router_file.read_text(encoding="utf-8") if router_file.is_file() else ""
        )
        routes = (
            routes_file.read_text(encoding="utf-8") if routes_file.is_file() else ""
        )
    else:
        _verify_commit(cfg, rev)
        router = _git_show(cfg, rev, _paths_at_revision(cfg, router_rel)) or ""
        routes = _git_show(cfg, rev, _paths_at_revision(cfg, routes_rel)) or ""
    return router_line_in(router, clean_routes(routes) if routes else "", unit)
