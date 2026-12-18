"""Integrity & hygiene tests for retained Phase 0I Beads 1.4.0 rehearsal evidence (C3.3)."""

from __future__ import annotations

import re

from tests.cos.test_public_hygiene import REPO_ROOT, scan_paths

EVIDENCE_PATH = REPO_ROOT / "docs" / "workstreams" / "cos" / "bd14-rehearsal-evidence.md"
UPGRADES_PATH = REPO_ROOT / "harness_lifecycle" / "beads" / "upgrades.md"
CUTOVER_PATH = REPO_ROOT / "docs" / "workstreams" / "cos" / "cos-home-cutover.md"
ROLLOUT_PATH = REPO_ROOT / "docs" / "workstreams" / "cos" / "rollout.md"

EXPECTED_DIGESTS: dict[str, str] = {
    "tarball_sha256": "aa15ed0645ad56ccccfb152d636c88877a3b8715c5c0c4a517da72dab0b81c5d",
    "bd14_binary_sha256": "f4c1bb234927f58cb591fe581f27187999fad378a7dca11f114cb27ded5c6d06",
    "bd13_binary_sha256": "fb387d28410390eb9f0ef81f242a0c789c632f0024f58fe6a8b02d3f06ea20ef",
}

SHA256_RE = re.compile(r"\b[0-9a-f]{64}\b")


def test_bd14_evidence_exists_and_pins_verified_sha256_digests() -> None:
    assert EVIDENCE_PATH.is_file(), f"missing retained 0I evidence: {EVIDENCE_PATH}"
    text = EVIDENCE_PATH.read_text(encoding="utf-8")

    found_hashes = set(SHA256_RE.findall(text))
    for label, digest in EXPECTED_DIGESTS.items():
        assert len(digest) == 64
        assert digest in found_hashes, f"missing or corrupted {label} digest in {EVIDENCE_PATH.name}"

    assert "beads_1.4.0_linux_amd64.tar.gz" in text
    assert "2026-12-18T06:05:37Z" in text
    assert "bd version 1.3.0 (f45b249ce: HEAD@f45b249ce6b4)" in text
    assert "bd version 1.4.0 (98652e20e: HEAD@98652e20e06d)" in text


def test_bd14_evidence_records_required_parity_rollback_and_controls() -> None:
    text = EVIDENCE_PATH.read_text(encoding="utf-8")
    required_fragments = (
        "`v66` → `v74`",
        "read-only refusal on unmigrated `v66` store",
        "Canonical full-row parity after `v66` → `v74` migration",
        "Custom status `review:wip` bead survived migration",
        "`bd 1.3.0` refusal on migrated `v74` store",
        "Pre-migration `.beads` backup restore rollback parity",
        "provides:cap-ok",
        "Hub import canonical parity on `1.4.0`",
        "config.yaml",
        "`all_pass`",
    )
    for fragment in required_fragments:
        assert fragment in text, f"missing required 0I evidence assertion: {fragment!r}"


def test_upgrades_runbook_binds_retained_evidence_and_required_cutover_steps() -> None:
    assert UPGRADES_PATH.is_file(), f"missing upgrades runbook: {UPGRADES_PATH}"
    text = UPGRADES_PATH.read_text(encoding="utf-8")
    required_fragments = (
        "docs/workstreams/cos/bd14-rehearsal-evidence.md",
        "v66",
        "v74",
        "connected-remote",
        "hub",
        "recompute-blocked",
        "rollback",
        "zero live",
    )
    lowered = text.lower()
    for fragment in required_fragments:
        assert fragment.lower() in lowered, f"upgrades.md missing required C3.3 cutover topic: {fragment!r}"


def test_c32_and_c33_prep_artifacts_pass_public_hygiene() -> None:
    targets = [EVIDENCE_PATH, UPGRADES_PATH, CUTOVER_PATH, ROLLOUT_PATH]
    for path in targets:
        assert path.is_file(), f"missing C3 prep artifact: {path}"
    violations = scan_paths(targets, base_dir=REPO_ROOT)
    assert violations == [], f"public hygiene violations found: {violations}"
