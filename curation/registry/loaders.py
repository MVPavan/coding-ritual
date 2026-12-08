"""Duplicate-key-safe YAML, JSONL round files and record frontmatter → models."""

from __future__ import annotations

import copy
import functools
import json
import re
from pathlib import Path
from typing import Any

import yaml

from curation.registry.config import RegistryConfig
from curation.registry.models import (
    Event,
    Frontmatter,
    OursTraitEntry,
    PolicyEntry,
    Report,
    RoundHeader,
    SharingEntry,
    SkillEntry,
    TraitDefinition,
    UpstreamTraitEntry,
)
from curation.registry.vocab import _SLUG_RE, _TRAIT_ID_RE, PRINCIPLE_PREFIX

_FENCE_OPEN = re.compile(r"^ {0,3}(`{3,}(?=[^`]*$)|~{3,})")


class _StrictYamlLoader(yaml.SafeLoader):
    """`yaml.safe_load` that errors on a duplicate mapping key (§3): PyYAML keeps
    the last silently, which would drop a trait definition or list."""


def _no_duplicate_keys(loader: _StrictYamlLoader, node: Any) -> dict[Any, Any]:
    mapping: dict[Any, Any] = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=True)
        if key in mapping:
            raise yaml.constructor.ConstructorError(
                "while constructing a mapping",
                node.start_mark,
                f"found duplicate key {key!r}",
                key_node.start_mark,
            )
        mapping[key] = loader.construct_object(value_node, deep=True)
    return mapping


_StrictYamlLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _no_duplicate_keys
)


@functools.lru_cache(maxsize=512)
def _parse_yaml(text: str, strict: bool) -> Any:
    """Parse `text` once per distinct content with the pure-Python loader.
    libyaml is not used: it accepts input this loader rejects (a tab after
    `key:`), so the result would depend on whether it is installed."""
    return yaml.load(text, Loader=_StrictYamlLoader if strict else yaml.SafeLoader)


def load_yaml(text: str, *, strict: bool = True) -> Any:
    """`text` parsed by the strict loader (`strict=False`: `yaml.safe_load`).
    Parses are cached by content and each caller gets its own copy, so loading
    the same file again in one command costs a copy, not a parse."""
    return copy.deepcopy(_parse_yaml(text, strict))


def load_trait_definitions(
    cfg: RegistryConfig,
) -> tuple[dict[str, TraitDefinition], list[str]]:
    """Parse `trait-definitions.yaml`; absent means empty (§1)."""
    path = cfg.trait_definitions_path
    if not path.is_file():
        return {}, []
    try:
        raw = load_yaml(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        return {}, [f"trait-definitions.yaml: {exc}"]
    if raw is None:
        return {}, []
    if not isinstance(raw, dict):
        return {}, ["trait-definitions.yaml: top level must be a mapping"]
    out: dict[str, TraitDefinition] = {}
    errors: list[str] = []
    for tid, body in raw.items():
        if not isinstance(tid, str) or not _TRAIT_ID_RE.fullmatch(tid):
            errors.append(
                f"trait-definitions.yaml: {tid!r} is not a kebab-case trait ID"
            )
            continue
        try:
            out[tid] = TraitDefinition.model_validate(body)
        except Exception as exc:  # noqa: BLE001 - surfaced as a validation error
            errors.append(f"trait-definitions.yaml: {tid}: {exc}")
    return out, errors


OURS_TRAITS_FILE = "ours.yaml"


def traits_file_for(key: str) -> str:
    """The `traits/` file a key belongs in: `ours:` and `doc:` keys in
    `ours.yaml`, an upstream key in `<repo>.yaml` (stages-design §Files)."""
    if key.startswith(("ours:", "doc:")):
        return OURS_TRAITS_FILE
    return f"{key.partition(':')[0]}.yaml"


TraitEntry = OursTraitEntry | UpstreamTraitEntry


def is_playbook_key(cfg: RegistryConfig, key: str) -> bool:
    """`doc:<playbook file>`: an `ours.yaml` key holding a playbook's trigger,
    traits and steps (unit-kinds St2), not a trait entry."""
    return key.startswith("doc:") and cfg.is_playbook_path(key[len("doc:") :])


def load_traits(cfg: RegistryConfig) -> tuple[dict[str, TraitEntry], list[str]]:
    """Parse every `traits/*.yaml`; an absent folder means empty (§2). `ours:`
    and `doc:` keys are ours entries, every other key an upstream entry. Each key
    sits in exactly one file, the one matching its source; a harness file needs
    the harness's catalog (check item 8). Files are read in name order, so
    `out` keeps every file's key order. A playbook's `doc:` entry is left out:
    `steps.load_playbooks` reads it."""
    folder = cfg.traits_dir
    if not folder.is_dir():
        return {}, []
    catalogs = {p.stem for p in _catalog_files(cfg)}
    out: dict[str, TraitEntry] = {}
    where: dict[str, str] = {}
    errors: list[str] = []
    for path in sorted(folder.glob("*.yaml")):
        name = f"traits/{path.name}"
        if path.name != OURS_TRAITS_FILE and path.stem not in catalogs:
            errors.append(f"{name}: no catalog for harness {path.stem!r}")
        try:
            raw = load_yaml(path.read_text(encoding="utf-8"))
        except yaml.YAMLError as exc:
            errors.append(f"{name}: {exc}")
            continue
        if raw is None:
            continue
        if not isinstance(raw, dict):
            errors.append(f"{name}: top level must be a mapping")
            continue
        for key, body in raw.items():
            if not isinstance(key, str):
                errors.append(f"{name}: key {key!r} is not a string")
                continue
            if key in where:
                errors.append(f"{name}: {key}: also in {where[key]}")
                continue
            where[key] = name
            if traits_file_for(key) != path.name:
                errors.append(
                    f"{name}: {key}: belongs in traits/{traits_file_for(key)}"
                )
            if is_playbook_key(cfg, key):
                continue  # a playbook's entry: `steps.load_playbooks` reads it
            ours = key.startswith(("ours:", "doc:"))
            model: type[TraitEntry] = OursTraitEntry if ours else UpstreamTraitEntry
            try:
                out[key] = model.model_validate(body)
            except Exception as exc:  # noqa: BLE001 - surfaced as a validation error
                errors.append(f"{name}: {key}: {exc}")
    return out, errors


def load_skills(cfg: RegistryConfig) -> tuple[dict[str, SkillEntry], list[str]]:
    """Parse `skills.yaml`; absent means empty (stages-design §Skills file)."""
    path = cfg.skills_path
    if not path.is_file():
        return {}, []
    try:
        raw = load_yaml(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        return {}, [f"skills.yaml: {exc}"]
    if raw is None:
        return {}, []
    if not isinstance(raw, dict):
        return {}, ["skills.yaml: top level must be a mapping"]
    out: dict[str, SkillEntry] = {}
    errors: list[str] = []
    for name, body in raw.items():
        if not isinstance(name, str) or not _SLUG_RE.fullmatch(name):
            errors.append(f"skills.yaml: {name!r} is not a skill folder name")
            continue
        try:
            out[name] = SkillEntry.model_validate(body)
        except Exception as exc:  # noqa: BLE001 - surfaced as a validation error
            errors.append(f"skills.yaml: {name}: {exc}")
    return out, errors


def _load_trait_keyed[M: (PolicyEntry, SharingEntry)](
    path: Path, model: type[M]
) -> tuple[dict[str, M], list[str]]:
    """A YAML mapping of trait ID → `model`; absent or `{}` means empty."""
    name = path.name
    if not path.is_file():
        return {}, []
    try:
        raw = load_yaml(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        return {}, [f"{name}: {exc}"]
    if raw is None:
        return {}, []
    if not isinstance(raw, dict):
        return {}, [f"{name}: top level must be a mapping"]
    out: dict[str, M] = {}
    errors: list[str] = []
    for tid, body in raw.items():
        if not isinstance(tid, str) or not _TRAIT_ID_RE.fullmatch(tid):
            errors.append(f"{name}: {tid!r} is not a kebab-case trait ID")
            continue
        try:
            out[tid] = model.model_validate(body)
        except Exception as exc:  # noqa: BLE001 - surfaced as a validation error
            errors.append(f"{name}: {tid}: {exc}")
    return out, errors


def load_trait_policy(
    cfg: RegistryConfig,
) -> tuple[dict[str, PolicyEntry], list[str]]:
    """Parse `trait-policy.yaml` (stages-design §Trait policy)."""
    return _load_trait_keyed(cfg.trait_policy_path, PolicyEntry)


def load_trait_sharing(
    cfg: RegistryConfig,
) -> tuple[dict[str, SharingEntry], list[str]]:
    """Parse `trait-sharing.yaml` (stages-design §Shared traits)."""
    return _load_trait_keyed(cfg.trait_sharing_path, SharingEntry)


def principle_names(cfg: RegistryConfig) -> set[str]:
    """Each principle's unit name, from the files in `principles_dir`."""
    return {f"{PRINCIPLE_PREFIX}{p.stem}" for p in cfg.principles_dir.glob("*.md")}


def unit_file(cfg: RegistryConfig, name: str) -> Path:
    """The file that defines a `skills.yaml` entry: a principle's own file, or a
    skill's `SKILL.md`."""
    if name.startswith(PRINCIPLE_PREFIX):
        return cfg.principles_dir / f"{name.removeprefix(PRINCIPLE_PREFIX)}.md"
    return cfg.skills_dir / name / "SKILL.md"


def _unfenced_lines(text: str) -> list[str]:
    """`text`'s lines outside fenced code blocks: a fence closes only on a line
    of its own character, at least as long, as in the catalog's `routed_text`."""
    kept: list[str] = []
    fence = ""
    for line in text.splitlines():
        if fence:
            stripped = line.strip()
            if (
                len(line) - len(line.lstrip(" ")) <= 3
                and stripped.startswith(fence)
                and not stripped.strip(fence[0])
            ):
                fence = ""
        elif opened := _FENCE_OPEN.match(line):
            fence = opened.group(1)
        else:
            kept.append(line)
    return kept


def routes_text(cfg: RegistryConfig) -> str:
    """The repo's own route lines, `routes.md` beside the router, with comments
    and fenced examples removed; any remaining line there in a router entry's
    form routes, whatever its heading. Empty when absent."""
    path = cfg.router_path.parent / "routes.md"
    if not path.is_file():
        return ""
    text = re.sub(r"<!--.*?-->", "", path.read_text(encoding="utf-8"), flags=re.DOTALL)
    return "\n".join(_unfenced_lines(text)) + "\n"


def _principle_situation(cfg: RegistryConfig, name: str) -> str:
    """A principle's situation: its line in the router's live `## Principles`
    section or in `routes.md`, the only copy (unit-kinds P1). Comments and
    fenced examples route nothing, as in the catalog check. Empty when neither
    has one."""
    stem = re.escape(name.removeprefix(PRINCIPLE_PREFIX))
    entry = re.compile(rf"- `principles/{stem}\.md`:\s*(.+)")
    if cfg.router_path.is_file():
        text = re.sub(
            r"<!--.*?-->",
            "",
            cfg.router_path.read_text(encoding="utf-8"),
            flags=re.DOTALL,
        )
        in_section = False
        for line in _unfenced_lines(text):
            if line.startswith("## "):
                in_section = line[3:].strip() == "Principles"
            elif in_section and (found := entry.fullmatch(line.rstrip())):
                return " ".join(found.group(1).split())
    for line in routes_text(cfg).splitlines():
        if found := entry.fullmatch(line.rstrip()):
            return " ".join(found.group(1).split())
    return ""


def skill_description(cfg: RegistryConfig, skill: str) -> str:
    """A skill's `description` from its `SKILL.md` frontmatter, or a principle's
    situation from the router, whitespace-collapsed; empty when absent or
    unreadable."""
    if skill.startswith(PRINCIPLE_PREFIX):
        return _principle_situation(cfg, skill)
    path = unit_file(cfg, skill)
    if not path.is_file():
        return ""
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        return ""
    block, sep, _ = text[4:].partition("\n---")
    if not sep:
        return ""
    try:
        data = load_yaml(block, strict=False)
    except yaml.YAMLError:
        return ""
    desc = data.get("description") if isinstance(data, dict) else None
    return " ".join(desc.split()) if isinstance(desc, str) else ""


def read_manifest(cfg: RegistryConfig) -> dict[str, Any]:
    """`MANIFEST.json` as stored; absent means empty."""
    if not cfg.manifest_path.is_file():
        return {}
    data: dict[str, Any] = json.loads(cfg.manifest_path.read_text(encoding="utf-8"))
    return data


def _round_files(cfg: RegistryConfig) -> list[Path]:
    """Ledger order: sealed rounds in the manifest's `round_order`, which is
    recording order, then any open round by filename. A round the list does not
    name sorts with the open ones; `check` refuses such a list, and `record`,
    `build` and `round seal` refuse to run on it."""
    if not cfg.ledger_dir.is_dir():
        return []
    present = {p.name: p for p in cfg.ledger_dir.glob("*.jsonl")}
    order = read_manifest(cfg).get("round_order")
    listed = dict.fromkeys(
        name
        for name in (order if isinstance(order, list) else [])
        if isinstance(name, str) and name in present
    )
    return [present[n] for n in listed] + [
        present[n] for n in sorted(present) if n not in listed
    ]


def load_ledger(
    cfg: RegistryConfig,
) -> tuple[list[RoundHeader], list[Event], list[str]]:
    """Read every round file into validated headers and events, in order."""
    headers: list[RoundHeader] = []
    events: list[Event] = []
    errors: list[str] = []
    for path in _round_files(cfg):
        for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError as exc:
                errors.append(f"{path.name}:{lineno}: unparseable JSON ({exc})")
                continue
            kind = record.get("type")
            try:
                if kind == "round":
                    headers.append(RoundHeader.model_validate(record))
                elif kind == "event":
                    events.append(Event.model_validate(record))
                else:
                    errors.append(f"{path.name}:{lineno}: unknown record type {kind!r}")
            except Exception as exc:  # noqa: BLE001 - surfaced as a validation error
                errors.append(f"{path.name}:{lineno}: schema error ({exc})")
    return headers, events, errors


def parse_record(text: str) -> tuple[Frontmatter, str]:
    """Split a record into validated frontmatter and the body after it."""
    if not text.startswith("---\n"):
        raise ValueError("record has no frontmatter")
    _, _, rest = text.partition("---\n")
    block, sep, body = rest.partition("\n---\n")
    if not sep:
        raise ValueError("record frontmatter is not closed")
    fm = _parse_frontmatter_block(block)
    return Frontmatter.model_validate(fm), body


def _parse_frontmatter_block(block: str) -> dict[str, Any]:
    fm: dict[str, Any] = {}
    for line in block.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        key, _, raw = line.partition(":")
        key = key.strip()
        value = raw.strip()
        if value.startswith("[") and value.endswith("]"):
            inner = value[1:-1].strip()
            fm[key] = [item.strip() for item in inner.split(",") if item.strip()]
        elif value == "":
            fm[key] = None
        else:
            fm[key] = value.strip("\"'")
    return fm


def record_paths(cfg: RegistryConfig) -> list[Path]:
    if not cfg.skill_records_dir.is_dir():
        return []
    return sorted(cfg.skill_records_dir.rglob("*.md"))


def record_path(cfg: RegistryConfig, skill: str, domain: str) -> Path:
    return cfg.skill_records_dir / domain / f"{skill}.md"


def load_records(cfg: RegistryConfig) -> dict[str, Frontmatter]:
    """Every skill's record frontmatter, from `skills.yaml` (records are
    generated from it)."""
    skills, _ = load_skills(cfg)
    return {name: entry.frontmatter(name) for name, entry in skills.items()}


def _catalog_files(cfg: RegistryConfig) -> list[Path]:
    if not cfg.catalogs_dir.is_dir():
        return []
    return sorted(p for p in cfg.catalogs_dir.glob("*.json") if p.stem != "ours")


def report_key(cfg: RegistryConfig, path: Path) -> str:
    """A report's repo-relative path: its name in `supersedes` and the manifest."""
    return path.resolve().relative_to(cfg.repo_root.resolve()).as_posix()


def report_files(cfg: RegistryConfig) -> list[Path]:
    """Every `reviews/*.yaml`; older Markdown-only reviews are history."""
    if not cfg.reviews_dir.is_dir():
        return []
    return sorted(cfg.reviews_dir.glob("*.yaml"))


def load_report(path: Path) -> Report:
    """One report file, strictly; raises on a YAML or schema error."""
    raw = load_yaml(path.read_text(encoding="utf-8"))
    return Report.model_validate(raw)


def load_reports(cfg: RegistryConfig) -> tuple[dict[str, Report], list[str]]:
    """Every report, keyed by `report_key`."""
    out: dict[str, Report] = {}
    errors: list[str] = []
    for path in report_files(cfg):
        key = report_key(cfg, path)
        try:
            out[key] = load_report(path)
        except Exception as exc:  # noqa: BLE001 - surfaced as a validation error
            errors.append(f"{key}: {exc}")
    return out, errors
