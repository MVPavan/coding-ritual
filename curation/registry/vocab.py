"""Shared vocabulary: lifecycle coordinates, event kinds and ID patterns."""

from __future__ import annotations

import re

SUBSTAGES: dict[str, frozenset[str]] = {
    "Discovery": frozenset({"Research", "Charting"}),
    "Intake": frozenset({"Triage", "Clarification"}),
    "Design": frozenset(
        {"Grounding", "Specification", "Architecture", "Decomposition"}
    ),
    "Building": frozenset({"Implementation", "Diagnosis"}),
    "Verification": frozenset({"Testing", "Review", "Validation"}),
    "Delivery": frozenset({"Integration", "Release", "Closure"}),
    "Operations": frozenset({"Monitoring", "Response", "Maintenance"}),
    "Improvement": frozenset({"Retrospective", "Codification", "Evaluation"}),
    "X": frozenset({"Coordination", "Continuity", "Governance", "Communication"}),
    "U": frozenset({"Tooling", "Tutoring"}),
}


STAGE_ORDER = list(SUBSTAGES)


ALL_SUBSTAGES = frozenset().union(*SUBSTAGES.values())


# Trait placements use only these domains (GUIDE.md §1; traits-design §1).
TRAIT_DOMAINS = frozenset({"core", "engineering"})


DOMAIN_ORDER = ["core", "engineering", "design", "marketing", "sales", "media"]


# Stubs with no target (README §2 rule 5); the in-progress drafts folder.
STUB_SKILLS = frozenset({"cost-estimate", "verification-before-completion"})


IN_PROGRESS_DIR = "in-progress"
# `principle-<name>` is a unit's name in `skills.yaml` and the ledger; its file is
# `<principles_dir>/<name>.md`, not a skill folder (unit-kinds P5, P7).
PRINCIPLE_PREFIX = "principle-"
# `playbook-<name>` is a playbook's name in `skills.yaml`; its file is
# `<playbooks_dir>/<name>.md` and its ledger subject stays `doc:<path>` (README §4b).
PLAYBOOK_PREFIX = "playbook-"


def unit_kind(name: str) -> str:
    """A `skills.yaml` entry's kind, from its name: principle, playbook or skill."""
    if name.startswith(PRINCIPLE_PREFIX):
        return "principle"
    if name.startswith(PLAYBOOK_PREFIX):
        return "playbook"
    return "skill"


# An ours-side `add` dated on or after this cites its nearest existing
# alternative as a repo-local `path:line` in `evidence` (README §5); sealed
# rounds before it stay valid.
ADD_ALTERNATIVE_FROM = "2026-12-11"


REFERENCE_KINDS = frozenset(
    {"adopt", "adopt-merged", "reject", "defer", "out-of-scope"}
)


OURS_KINDS = frozenset({"add", "update", "merge", "split", "rename", "retire"})
# The kinds a playbook subject (`doc:<path>`) may take (README §4b).
PLAYBOOK_KINDS = frozenset({"add", "update"})


EVENT_KINDS = REFERENCE_KINDS | OURS_KINDS


# Trait subjects (<repo>:<logical_id>#<trait_id>) may only carry these kinds (§5);
# `adopt-merged` is a capability-checkpoint kind, never a trait kind (review #16).
TRAIT_KINDS = frozenset({"adopt", "reject", "defer", "out-of-scope"})


_SLUG_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")


# Trait IDs in the two trait files are kebab slugs (traits-design Terms).
_TRAIT_ID_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
