<!-- Citation excerpt, not a verbatim capture. Source: https://claude.com/resources/articles/claude-tag-guide-for-startups — retrieved 2026-12-18. Independent restatement; source wording only inside quotation marks. -->

---
title: "The Claude Tag guide for startups"
url: "https://claude.com/resources/articles/claude-tag-guide-for-startups"
published: "2026-11-13"
retrieved: "2026-12-18"
section: "best-practices"
tags: [claude-tag, slack, on-call, thread-to-pr, company-brain, self-serve-data, routines, channel-instructions]
harness_surfaces: [cos, memory, prompting-guide]
status: "captured"
---

# The Claude Tag guide for startups

## What This Article Is About
A use-case guide drawn from eight startups (Kikoff, NavigateAI, Campfire, Flagler Health, Moritz, Orderful, Valence, Descript) using Claude Tag — Claude as a Slack teammate with connectors, channel memory and routines. It answers "which channels first?" with five patterns (on-call, thread-to-PR, company brain, self-serve data, reporting/handoffs), each with connectors, routines and a copyable **starter channel instruction**, plus a rollout checklist.

## Detailed Summary & Key Patterns

**Headline numbers (customer-reported):** 21 minutes from Slack mention to open PR (Campfire); 134 PRs merged from Slack threads (NavigateAI, of ~223 opened since June, median 2h open→merge); daily end-of-shift update 1h → 5 min (Moritz); under 1 hour from client ask to a no-code solution (Valence); 2 days from Slack question to production (Orderful); recurring reporting prep days → hours (Descript).

**1. Claude on call** (#on-call, #alerts-ci, #deploy-watch, #support-escalations; Sentry, Datadog, PagerDuty, GitHub, Linear…; routines like morning incident digest, on-call handoff). Starter instruction gist: triage each alert in its own thread; check for an existing ticket; **query data first, then theorise; separate verified from inferred**; if real, name likely root cause with links, tag owner, open a draft PR only if contained; say when no action is needed; add lessons to a lessons file after each incident. Kikoff: first responder across deploy, CI, Sentry, dogfooding and support channels; biggest wins came after letting Claude jump in unprompted (traced a sign-up break to a backend change, sized impact, named owning team, drafted a soft-fail PR). NavigateAI (~90 channels): found a load issue's real cause in an uninstrumented internal cron job rather than the customer who appeared responsible; root cause 8 min after a Sentry alert, fix merged in 93 min. Tip: a skills repo for Claude; Anthropic keeps on-call instructions in `oncall.md` and Claude appends to `lessons.md` after each incident.

**2. Thread to PR** (#quick-wins, #bug-bash, #ux-papercuts…). Instruction gist: one request per thread; check for ticket and read related code first; if details are missing, ask or request a real example instead of guessing; small contained change → draft PR with summary and how tested; never merge; too big/risky → explain and suggest a ticket. Orderful: unsupported EDI 753 document sitting in backlog → PM tagged Claude, which asked for real examples, opened a PR, then next morning ticketed and built the matching 754; both in production ~2 days later. Tip: give Claude something real (sample file, customer message, screenshot). Valence: Claude noticed a requested config change also lived in a second place — the expert's instruction would have been incomplete; another request turned out to need no code change.

**3. Company brain** (#ask-anything; GitHub, Notion, Drive, Linear, Confluence, Granola, Metabase). Instruction gist: answer from code, docs and past threads with source links; if sources disagree, check the code, give the current answer and flag the stale doc; if unsure, say so and tag the owner; record decisions in a docs location when threads conclude; human check before anything goes to a client. Routines: weekly stale-doc check, repeat-questions recap. Moritz (AI-native law firm, 44 countries): questions taking up to 30 min answered in under 2; Claude has no access to client documents or privileged lawyer conversations. Campfire: a CX channel lets sales validate functionality mid-prospect-call.

**4. Self-serve data** (#data-requests; dbt, BigQuery, Snowflake, Metabase…). Instruction gist: answer only from governed models and definitions in a data-skills repo, else label as unvalidated; lead with answer, number, driver, caveat; check recent incidents/releases/discussions before explaining changes; ask which metric definition is meant; share plan or SQL before running anything important; separate verified vs assumed and list data-quality warnings; draft fixes for data-team review when errors are found; suggest scheduling repeat questions. Anthropic's own data channel: Claude answered over 75% of questions, typically in a minute or two, from definitions in a versioned repo re-read every conversation. Descript: dashboards replaced by self-maintained Claude artifacts. Orderful: a semantic layer constrains SQL and CI gates builds — "without those, you get confident-looking wrong answers"; connecting Tag then took under 30 minutes. Tip: invest in documented core models and metric definitions first.

**5. Reporting and handoffs** (#sales-pipeline, #standup-summary, #qbr-prep). Instruction gist: draft each recurring report from threads/docs/data with links; lead with what changed and what needs a decision; separate verified from assumed; flag gaps instead of filling them; post a draft for a named owner; nothing goes out without human approval; **if a report keeps getting the same edits, suggest updating these instructions**. Valence: pre-QBR briefs; sales→CS handoffs built from deal history, calls and contract. Tip: "If you've asked it twice, schedule it."

**Getting-started checklist.** Prerequisites: Team/Enterprise only; org Owner + Slack admin; admin enables routines; Team plans need usage credits. Access via **bundles** (connectors, repos, instructions) attached org-wide/per workspace/per channel under Claude's own agent identity and service accounts — start narrow. Experiment in a private cross-functional channel first (nearly half did). Set boundaries: restrict to org, limit search to joined channels, Enterprise role/channel restrictions; define can/never (draft PRs yes, merges by people; Orderful keeps infra changes, audits and sensitive data in Claude Code, not Tag; second opinion for "hard calls" such as multi-service PRs). Security review early (not available with ZDR, CMEK, HIPAA; not BAA-covered). Budget: spend limits overall and per channel, model per channel, cost attribution; Orderful caps org-wide with alerts at 75% and 90%; channel owners justify spend. Deploy one clear task in an existing channel; avoid trust-breaking experiences for AI-sceptical users. Seed with trusted experts working in the open. **Tune chattiness** — too chatty is noise, too quiet sits idle. Personal connectors act with the asker's permissions (use "Allow with review" for sensitive data since answers post in-channel). **Write channel instructions like onboarding a new hire** — what to check first, when to open a PR, when to ask, and that "no action needed" is a valid answer. **Give feedback in-thread, not in DMs** (channel memory; others learn); ask Claude to update its channel memory for lasting fixes. Moritz asked Claude to propose use cases per team: 25 proposals in 15 minutes, 18 worked without further setup.

## Harness Relevance (Hypothesis — Unverified Locally)
- **Starter instructions share a reusable core**: "verify before theorising; separate verified from inferred; 'no action needed' is valid; ask for a real example instead of guessing; never merge; flag gaps rather than fill them; suggest updating instructions when the same edits recur". These are close to AGENTS.md accuracy rules; the last one is a nice self-improvement trigger for COS report templates.
- **lessons.md appended after each incident** ≈ `.repo-context/learnings.md`; their practice suggests appending at incident close rather than in batches.
- **Answer from governed definitions or label unvalidated** — a pattern for `how`/`why` skills (cite source or mark unverified), which those skills already state.
- **Bundles scoped per channel, start narrow** ≈ least-privilege tool scopes per delegate.
- Overlap: none with GUIDE.md / `sources/anthropic/`.

## Source
- Canonical URL: https://claude.com/resources/articles/claude-tag-guide-for-startups
