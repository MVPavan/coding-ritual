# `mvp-minimal` Plugin — Draft Scope & Design Notes

Status: Draft (open questions noted at end; deferred for later implementation)
Date: 2026-12-16

## Goal

Create a lighter companion plugin (`mvp-minimal`) for team members who want the essential day-to-day engineering harness—including **Beads (`bd`)**, **Tracker**, **Delegation (`.delegation/roster.toml`)**, **Model Council**, core safety hooks, and the spec-to-implementation workflow—without the autonomous/overnight orchestration stack, TLA+/Java formal verification, or legacy compatibility aliases.

## Footprint Comparison (Measured 2026-12-16)

Token estimates use `chars / 4`.

| Metric | Full `mvp-plugin` | Draft `mvp-minimal` | Reduction |
|---|---:|---:|---:|
| Total skills | 65 (35 MI / 30 slash) | 30 (20 MI / 10 slash) | -54% |
| Always-on skill stubs / turn | 12,249 chars (~3,062 tok) | 7,725 chars (~1,931 tok) | -37% |
| Full `SKILL.md` bodies (on-demand) | 281,259 chars (~70,315 tok) | 148,878 chars (~37,219 tok) | -47% |
| Playbooks | 20 | 8 | -60% |
| `.repo-context/` stubs | 11 | 6 | -45% |
| Hooks | 5 | 4 | -1 |

*(Optional: flipping `model-council` to slash-only drops always-on stubs to 7,503 chars / ~1,875 tok.)*

## 1. Skills Included (30)

### Model-Invocable (20 skills — 7,725 chars / ~1,931 tok every turn)

| Skill | Always-on stub (chars) | Role |
|---|---:|---|
| `mvp-mode` | 261 | Slim router covering the 8 core playbooks and core principles |
| `how` | 832 | Explain how code/config works now with citations |
| `why` | 898 | Explain why something has its shape from git/beads/docs |
| `settle-open-questions` | 429 | Settle open scope/approach questions before coding |
| `to-spec` | 278 | Write settled decisions up as a durable spec |
| `to-roadmap` | 344 | Turn an approved multi-phase spec into phases + order |
| `to-plan` | 551 | Write durable implementation plan for a phase or change |
| `research` | 416 | Cited external API/library/doc lookup |
| `codebase-design` | 265 | Module boundaries, types, and interfaces before coding |
| `tdd` | 248 | Red-green proofs and behavior-pinning tests |
| `systematic-debugging` | 343 | Root-cause diagnosis before editing production code |
| `review` | 283 | Code/plan review and acting on review findings |
| `security` | 272 | Trust boundaries, auth, secrets, untrusted inputs |
| `delegation` | 229 | `.delegation/roster.toml` model choice, briefing, verification |
| `model-council` | 389 | Multi-model council with judge (`.delegation/councils.toml`) |
| `beads` | 334 | `bd` workflows beyond `bd prime` |
| `tracker` | 514 | Seeds Beads epics/stages/plan beads + renders mirrors |
| `land` | 263 | Splits, orders, and titles clean commits |
| `pr` | 205 | Concise, evidence-backed PR bodies |
| `authoring-for-agents` | 371 | Editing `AGENTS.md`, repo skills, or instructions cleanly |

### Slash-Only (10 skills — 0 always-on tokens)

| Skill | Origin / Mode Change | Role |
|---|---|---|
| `implement` | Slash-only (existing) | `/implement` entry point for `playbooks/implement.md` (bead / plan / phase / spec) |
| `grilling` | Flipped to slash-only (was MI, 168c) | Explicit `/grilling` decision interview |
| `unslop` | Flipped to slash-only (was MI, 209c) | Explicit `/unslop` human-prose polish (or playbook step) |
| `triage` | Slash-only (existing) | `/triage` untriaged beads |
| `recall` | Slash-only (existing) | `/recall` project status from Beads + git |
| `reflect` | Slash-only (existing) | `/reflect` session retrospective into checks / `.repo-context/learnings.md` |
| `show-me` | Slash-only (existing) | `/show-me` inline visual explanations |
| `adopt` | Slash-only (plugin-owned) | Installs Minimal (`bd init`, `.delegation/roster.toml`, hooks, `.repo-context/` stubs) |
| `doctor` | Slash-only (plugin-owned) | Read-only health check + `--reproducer` |
| `update` | Slash-only (plugin-owned) | Pulls Minimal updates cleanly without clobbering local edits |

## 2. Playbooks Included (8)

- `feature`
- `bug-fix`
- `plan`
- `implement` (and subfiles)
- `refactoring`
- `investigation`
- `shipping`
- `session-pickup`

*(Strip references to dropped skills such as `interrogate`, `perspective-council`, and `create-verification-skill` so `skill-catalog.py --pointers-only` passes cleanly.)*

## 3. Principles Included (12 core — 0 always-on tokens)

- `fix-root-causes`
- `test-behavior-not-implementation`
- `boundary-discipline`
- `type-system-discipline`
- `minimize-reader-load`
- `subtract-before-you-add`
- `model-the-domain`
- `sequence-verifiable-units`
- `attack-the-premise`
- `experience-first`
- `explain-the-number`
- `no-comments`

*(Optional principles to confirm later: `make-operations-idempotent`, `migrate-without-shims`, `redesign-from-first-principles`, `separate-before-serializing-shared-state`.)*

## 4. Hooks, Config & `.repo-context/`

- **Slimmed `AGENTS.md` + `CLAUDE.md`:** Authority, verification, safety, Beads, and `delegation` rules; strips autonomous/away-mode prose.
- **Hooks (4):**
  - `block-dangerous-commands` (Claude + Codex + `ag-hook.py`)
  - `block-generated-edits` (Claude + Codex + `ag-hook.py`)
  - `bd-prime.sh` (SessionStart)
  - `bead-mirror.py` + `bead-mirror-session.sh` (opt-in via switch, silent when off)
  - Dropped: `autopilot-branch-guard`
- **Delegation & Codex config:** `.delegation/roster.toml`, optional `.delegation/councils.toml` validation in `doctor.sh`, `.codex/rules/default.rules`.
- **`.repo-context/` stubs (6):** `repo-map.md`, `verification.md`, `coding-style.md`, `invariants.md`, `GLOSSARY.md`, `learnings.md`.

## 5. Excluded from `mvp-minimal` (38 skills, 13 playbooks)

- **Autonomous / unattended / adversarial:** `control-loop`, `wake`, `decision-trail`, `interrogate`, `perspective-council`; playbooks `autonomous-run`, `autopilot-full`, `babysit`, `hillclimb`, `pause-safely`, `figure-it-out`, `eval`, `runtime-forensics`, `trace-forensics`; hook `autopilot-branch-guard`.
- **TLA+/Java & verification-skill authoring:** `statechart`, `create-formal-verification-skill`, `maintain-formal-verification-skill`, `create-verification-skill`, `maintain-verification-skill`.
- **Heavy / niche / personal:** `codebase-research`, `improve-codebase-architecture`, `prototype`, `performance-optimization`, `domain-modeling`, `design-evolve`, `build-a-lever`, `html-artifact`, `wayfinder`, `check-invariants`, `no-comments`, `restate`, `sharpen`, `teach`, `socratic-tutor`, `brief-me`; playbooks `perf-issue`, `visual-parity`, `worktree-cleanup`.
- **Migration & legacy/retired aliases:** `migrate-claude-to-codex`, `receiving-code-review`, `verification-before-completion`, `document-review`, `grill-me`, `grill-with-docs`, `teach-session`, `cost-estimate`.
- **Workshop-only:** `harness-evaluate`, `harness-scan`, `harness-skill-compare`, `harness-publish`, `playbooks/skill-curation*`.

## 6. Open Questions to Settle Before Implementation

1. **Paired slash-only skills:** Since `.repo-context/invariants.md` and `.repo-context/GLOSSARY.md` are kept, include `/check-invariants` and/or `domain-modeling` (both slash-only, 0 always-on tokens)?
2. **Packaging architecture:** Publish `mvp-minimal` as a second plugin (`mvp-harness/plugins/mvp-minimal/`) built from the same `coding-ritual` source via a publish profile (single source of truth for shared skills, with Minimal-specific playbook trimming/pointer checks and flip-to-slash-only frontmatter overrides)?
3. **`model-council` invocation mode:** Keep model-invocable (389 chars) or flip to slash-only?
4. **Optional principles:** Keep only the 12 core principles or include any of the 4 optional ones (`make-operations-idempotent`, `migrate-without-shims`, `redesign-from-first-principles`, `separate-before-serializing-shared-state`)?
