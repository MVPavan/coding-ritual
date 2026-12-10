"""GUIDE.md rule digests, for eval suspect lists that cite GUIDE rules.

Ported from the retired trait policy (cr-r2pa.3.33). A suspect list stores a
cited rule's digest so a later run can tell the rule changed since it was
listed. No caller yet."""

from __future__ import annotations

import hashlib
import re
from pathlib import Path

_RULE_LINE_RE = re.compile(r"^- \*\*([A-Z]+-\d+)\*\*(.*)$", re.MULTILINE)
_CITATIONS_RE = re.compile(r"(\s*\[[^\]]*\])+\s*$")
_RETIRED_RE = re.compile(r"^Retired \d{4}-\d{2}-\d{2}; see [A-Z]+-\d+\.$")


def rule_digest(text: str) -> str:
    """First 12 hex chars of the sha256 of a rule's text."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]


def guide_rules(path: Path) -> dict[str, tuple[str, str, bool]]:
    """GUIDE.md rule ID → (text, digest, retired). The text follows `**ID**`,
    trailing bracketed citations removed and whitespace collapsed; a rule
    reading `Retired <date>; see <ID>.` is retired. A missing file has none."""
    if not path.is_file():
        return {}
    out: dict[str, tuple[str, str, bool]] = {}
    for rule, rest in _RULE_LINE_RE.findall(path.read_text(encoding="utf-8")):
        text = " ".join(_CITATIONS_RE.sub("", rest).split())
        out[rule] = (text, rule_digest(text), bool(_RETIRED_RE.fullmatch(text)))
    return out
