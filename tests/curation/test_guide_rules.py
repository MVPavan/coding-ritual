"""GUIDE.md rule digests (harness_lifecycle/evals/guide_rules.py)."""

from __future__ import annotations

from pathlib import Path

from harness_lifecycle.evals.guide_rules import guide_rules, rule_digest


def test_guide_rule_text_is_normalized_before_digest(tmp_path: Path) -> None:
    """Collapsed whitespace and stripped trailing citations, so cosmetic guide
    edits keep the digest."""
    guide = tmp_path / "GUIDE.md"
    guide.write_text("- **U-01** State  the outcome and scope. [a.md:1-2] [b.md:3]\n")
    text = "State the outcome and scope."
    assert guide_rules(guide)["U-01"] == (text, rule_digest(text), False)
