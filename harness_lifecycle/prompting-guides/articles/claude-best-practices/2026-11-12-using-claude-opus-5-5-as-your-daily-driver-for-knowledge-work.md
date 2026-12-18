<!-- Citation excerpt, not a verbatim capture. Source: https://claude.com/resources/articles/using-claude-opus-5-5-as-your-daily-driver-for-knowledge-work — retrieved 2026-12-18. Independent restatement; source wording only inside quotation marks. -->

---
title: "Using Claude Opus 5.5 as your daily driver for knowledge work"
url: "https://claude.com/resources/articles/using-claude-opus-5-5-as-your-daily-driver-for-knowledge-work"
published: "2026-11-12"
retrieved: "2026-12-18"
section: "best-practices"
tags: [opus-5-5, model-selection, effort, prompting-habits, knowledge-work, vision, pricing]
harness_surfaces: [prompting-guide, worker]
status: "captured"
---

# Using Claude Opus 5.5 as your daily driver for knowledge work

## What This Article Is About
Recommends Opus 5.5 (now the default on Pro/Max/Ultra/Team) as the model to leave selected for research, analysis, writing and file deliverables, arguing a more capable model often finishes by doing less work, offsetting its per-token price. Includes a model comparison, strengths with internal/customer evidence, tasks to try, and prompting habits to change.

## Detailed Summary & Key Patterns

**Model lineup (price per M tokens in/out):** Haiku 5.5 $0.10/$0.50 (fastest; quick lookups, high-volume; first Haiku with effort controls; $0.50/$2.50 above 100k-token prompts); Sonnet 5.5 $2/$10 (well-scoped tasks from a clear brief, polished docs from templates; at Extra-high/Max effort its cost per task approaches Opus — switch instead); Opus 5.5 $4/$20 (most judgement-heavy knowledge work); Fable 5.2 $8/$40 (most ambitious open-ended technical work, long-running sub-agent teams). Plan limits drain faster on pricier models; Fable 5.2 is outside standard Pro/Team seat limits (usage credits). **Escalation rule:** if output disappoints, raise effort first; if Claude had the context, clearly tried and still failed, move up a model.

**Strengths (evidence):**
- Precise instruction-following and scope discipline → files need little editing. Careful with figures/sources: in a test writing quarterly-performance reports from a saved web snapshot (earnings release hard to find), graded to fail on any invented figure or quote, 16 of 18 reports passed across effort settings.
- Clearer writing: most important information first, less jargon, follows writing rules, and on long tasks states what it did, found, and needs — easier to check (framed as a safety benefit). Ramp engineer: a design spec needed minimal edits; preferred Opus's rewrite of a prompt to their own.
- Finance: merger analysis of two fictional HR-software firms (Excel model → executive deck) in 63 min vs 93 for Opus 5, at half the cost, more thorough model, clearer deck. Walleye Capital: at higher effort it noticed the firm's own instructions had an off-by-one minute index and corrected it while noting it would cost grader points.
- Vision: best Opus for dense documents/charts/screenshots/diagrams; at lowest effort it read dense charts more accurately than Opus 5 at highest.

**Tasks to try:** ask for the finished file (not an outline) — often one pass; have it check long documents for mistakes/inconsistencies (e.g., a deck chart not matching its source data); hand it open research questions to synthesise into memo/report/deck; visual/design work (prototype UI, websites, illustrations).

**Prompting habits to change:**
- Connect files/systems via connectors so Claude fetches what it needs instead of relying on pasted context.
- **State what done looks like in the first message** — goal, finished output, and when to stop and ask — rather than drip-feeding instructions; Opus 5.5 carries long multipart work through better than Opus 5.
- **Delete "think hard"/"think carefully"** — thinking is always on and scaled by request and effort; removing them made replies start sooner with no clear quality drop.
- **Start at Medium effort** (the default): on coding and knowledge-work evals Opus 5.5 Medium matched or beat Opus 5 High; higher settings cost more without always helping — go to High when Medium stalls. Factory: first model they'd default to medium, matching Opus 5 high with 20–25% fewer output tokens.
- Attach the chart/screenshot rather than retyping values.
- **Name specific styles to avoid** (e.g., cream background, pill-shaped buttons) — a generic "avoid a generic look" just swaps one default for another.
- Provide house style (brand/writing guidelines or exemplary decks via connector); expect a few rounds.

**Demo:** retail company with slowing growth and four leadership theories; prompt stated the goal and desired output, not which file to check or "think hard". At Medium effort Claude found none of the four theories held (one not fully ruled out) and proposed a new one — new stores cannibalising nearby existing stores, visible when filtered by proximity rather than city — backed by a regression on distance; produced an interactive doc (slider for distance vs sales impact), then board slides opening with the answer; exports to Word/PDF/Google Docs and PowerPoint/PDF/Slides.

## Harness Relevance (Hypothesis — Unverified Locally)
- Already largely reflected in GUIDE.md §3 "Opus 5.5" (medium effort default, no "think hard", done-criteria up front) and `sources/anthropic/claude-opus-5-5.md`. New bits worth adding if absent: (1) **escalation rule** — raise effort before switching model, switch model only if context was present and it clearly tried; (2) **name concrete anti-patterns** rather than generic "avoid X" for style/design instructions — also relevant to `unslop`/authoring guidance; (3) Sonnet at Extra-high/Max approaches Opus cost.
- For our roster (Opus medium implementer): evidence supports medium default; test by sampling delegate tasks at medium vs high on our eval set.
- Overlap: GUIDE.md §3 Opus 5.5; `sources/anthropic/claude-opus-5-5.md`.

## Source
- Canonical URL: https://claude.com/resources/articles/using-claude-opus-5-5-as-your-daily-driver-for-knowledge-work
