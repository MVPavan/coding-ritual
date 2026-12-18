<!-- Citation excerpt, not a verbatim capture. Source: https://claude.dev/blog/building-effective-agent-automations/ (site markdown: https://claude.dev/blog/building-effective-agent-automations.md) — retrieved 2026-12-18. Independent restatement; source wording only inside quotation marks. -->

---
title: "Building effective agent automations"
url: "https://claude.dev/blog/building-effective-agent-automations/"
published: "2026-10-08"
retrieved: "2026-12-18"
section: "best-practices"
tags: [scheduled-agents, managed-agents, bookmarks, idempotency, ledger, failed-reads, guardrails, budgets, prompt-injection]
harness_surfaces: [cos, memory, tooling, hooks]
status: "captured"
---

# Building effective agent automations

## What This Article Is About
A walkthrough of a reference "daily brief" automation on Claude Managed Agents that reads Slack channels and GitHub PRs on a schedule, tracks what changed since the last run, and posts what the reader needs to know to Slack. Its value is a set of correctness rules for unattended, recurring agents: bookmarks instead of fixed windows, failed reads reported as failures, pre-post re-verification, confirmed-post bookkeeping, fresh preference reads, and read-only/budget guardrails.

## Detailed Summary & Key Patterns

**Problem.** Simple scheduled automations silently lose access to sources or drift from preferences. Reference implementation in `claude-quickstarts/managed-agents/daily-brief`, configurable via `/claude-api managed-agents-onboard <url>`. Files: `agent.md` (model, tools, instructions), `deployment.md` (schedule, timezone, budget, first message), `environment.yaml` (network allowlist), two memory-store definitions (preferences; state = bookmarks, ledger, notes, run records), `vault.yaml`, `claude-lock.json` (resource IDs written by `ant apply`), Slack manifest. Runs on Anthropic infrastructure; nothing stays running locally.

**Six components:** sources, destination, agent, schedule, memory, guardrails.

**Sources.** Slack + GitHub by default (listed in preferences). **Scoped credentials in a vault outside the sandbox:** MCP calls go through an external proxy that attaches the vault credential matching the server URL; shell calls (curl to Slack) see only an opaque placeholder `$SLACK_BOT_TOKEN` that the platform swaps for the real token on allowed hosts as the request leaves the sandbox.
- **Read from where you left off:** don't use a fixed window ("last 24 hours") — late runs leave gaps, early runs repeat. Keep a per-source bookmark (timestamp of newest item read) in `bookmarks.json` in the persistent `state` store (mounted at `/mnt/memory/`).
- **Don't mistake a failed read for a quiet day:** if an MCP server is down or a token expired, the run starts without those tools and the agent would report "nothing new". Rules: keep that source's bookmark unchanged, write the brief from other sources, end with one line naming what couldn't be read.

**Destination.** One Slack channel, dated post per run, via curl with the same bot token (bash runs without approval by default; slack.com allowlisted). **Confirm before recording:** recording an unlanded post skips items forever; reposting on uncertainty duplicates. Rules: check recent channel messages for today's title and skip if present; count as sent only on `"ok": true` plus a message ts; update ledger and bookmarks only after confirmation; if unclear, mark the run "maybe posted" and change nothing else. Run record `runs/<date>.md` moves "posting" → "posted" (with message ID) or "maybe posted".

**Agent** = versioned config (model `claude-sonnet-5-5`, GitHub MCP, agent toolset with web search/fetch disabled; GitHub toolset `always_allow` because MCP tools ask for approval by default and nobody is present — compensated by a read-only token). Eight numbered run steps. **Brevity rule (step 4 "Decide"):** an item earns a line only if the reader would act on it today or it changes an imminent decision; when unsure leave it out; most days a few items, sometimes none; counts aren't items — link the blocked ones; already-reported open items carried as one marked line ("still waiting, day 3"); closed items dropped silently; retired topics never return. **Step 5 "Verify":** re-check each item's live source just before posting — resolved → drop; changed → fix; unconfirmable → drop and log in the run record's cuts; "never hedge an item's status: assert it or drop it" (one stale "still waiting on you" costs more trust than ten missing items); copy every link from the source's own link field, never construct by hand.

**Schedule.** A deployment runs the agent (agent, environment, first message, cron schedule, vault, memory stores with access modes and per-store instructions, budget); each firing starts a fresh session. Manual test run via `ant beta:deployments run`. **Compute dates in the reader's timezone** — set both the schedule timezone and an explicit line in the first message, or the agent calls this morning "yesterday".

**Memory.** Fresh sandbox each run; without memory feedback doesn't stick, but stale memory misleads (reporting resolved items as waiting, or dropping open ones as "already reported"). Two stores: **preferences** (reader-owned, agent read-only: channels/repos, exclusions, length cap, destination, stop conditions) and **state** (agent read-write: bookmarks, ledger, run records, *proposed* preference changes, per-source behaviour notes like "returns only the newest 50 items"). **Re-read preferences every run** — a copy baked into the prompt keeps applying outdated rules; if unreadable, stop and say so rather than run on defaults. **Ledger** of reported items with date, source, stable ID (Slack ts / PR number) and last status — report the *change*, not the item again.

**Guardrails.** Sources contain other people's text that can act as instructions: limit blast radius — read-only GitHub token, read-only preferences store, environment allowlist. A planted instruction can still alter the brief (including via the agent's notes) but can't write to GitHub or change the rules; Slack is the exception (same token posts), so invite the bot only where needed. **Budget:** start at 3–5× a normal run's cost and tighten from real data; a run hitting its cap *pauses* (`budget_reached`) rather than fails, so a too-low cap looks like a quiet brief.

**Six rules summary:** bookmarks not windows; failed read ≠ quiet day; re-check before posting; sent only on confirmation, then update bookmarks/ledger; re-read preferences each run from a store the agent can't edit; read-only wherever it only reads + per-run spend cap.

## Harness Relevance (Hypothesis — Unverified Locally)
- **Directly applicable to our bead-mirror digest and any COS scheduled task:** (1) incremental digests should use per-source bookmarks (the digest already says "incremental" — verify it keeps a bookmark and doesn't use a time window); (2) a failed read (e.g., `bd` or `gh` unavailable) must be reported as such, not as "no changes"; (3) "assert or drop" status lines in owner-facing reports; (4) idempotent publishing (check-before-post, confirm, then advance state).
- **Owner preferences in a store the agent can only read; agent proposes changes separately** — a clean split for auto-memory vs owner-authored instructions (AGENTS.md is owner-owned; agents propose edits).
- **Planted instructions can still steer output via the agent's own notes** — memory poisoning risk for auto-memory fed by external content.
- **Budget caps pause rather than fail** — monitor for silent quiet outputs when using caps.
- Overlap: none with GUIDE.md / `sources/anthropic/`.

## Source
- Canonical URL: https://claude.dev/blog/building-effective-agent-automations/
