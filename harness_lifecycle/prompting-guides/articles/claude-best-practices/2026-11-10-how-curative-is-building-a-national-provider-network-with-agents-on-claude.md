<!-- Citation excerpt, not a verbatim capture. Source: https://claude.com/resources/articles/how-curative-is-building-a-national-provider-network-with-agents-on-claude — retrieved 2026-12-18. Independent restatement; source wording only inside quotation marks. -->

---
title: "How Curative is building a national provider network with agents on Claude"
url: "https://claude.com/resources/articles/how-curative-is-building-a-national-provider-network-with-agents-on-claude"
published: "2026-11-10"
retrieved: "2026-12-18"
section: "best-practices"
tags: [customer-story, agent-hierarchy, reviewer-agent, judge-agent, run-isolation, memory-risk, general-tools, outer-improvement-loop]
harness_surfaces: [cos, worker, memory, eval]
status: "captured"
---

# How Curative is building a national provider network with agents on Claude

## What This Article Is About
A startup case study: health insurer Curative built "Gwen", an Opus agent that works one provider contract from outreach to signature, surrounded by smaller agents (a Sonnet rate reviewer, a Haiku outbound-message judge, a credentialing agent) with humans handling non-standard pricing and warm leads. Contracting accelerated about 50× versus 2025. The piece ends with lessons on building agents that negotiate with people.

## Detailed Summary & Key Patterns

**Context.** Curative (employer health plans, $0 copay/deductible in-network after a Baseline Visit) signed 2,100 provider contracts in all of 2025 — at that pace a national network was a ~30-year build. With Gwen: 23,000 contracts signed; 2,000–2,400 new contracts per week.

**Architecture.**
- **Gwen (Opus):** one run per provider, so no other deal influences it. Researches the practice and proposes rates from purchased claims data and payer price-transparency files, showing market data to support negotiation. Persistent on outbound (some replies arrive after the 14th email and 9th fax). Checks practice redlines against a policy document and writes Python to merge both sides' changes into the final document. Form-to-signature can be about an hour. ~20M tokens per contract — about a tenth of original cost — making small, overlooked solo practices worth signing; each provider gets full attention.
- **Rate reviewer (Sonnet):** when Gwen exceeds the standard template it writes a justification; the reviewer approves about two-thirds; the rest go to the CEO. Initially a human approval queue gated above-template rates; limits relaxed stepwise. "Having a second agent review rates worked better than just giving Gwen more authority."
- **Outbound judge (Haiku):** reads every message before sending, added after Gwen copied providers on internal notes about how high it could go; blocked messages return with reasons for a rewrite.
- **Credentialing agent** checks licences post-signature; agents load provider data so claims price correctly.
- **Brad (Opus):** sells to employers via brokers, follows up on quotes, extracts employee data from underwriting spreadsheets. Claims disputes now answered in under 30 minutes (vs ~90 days) with claim-specific letters rather than mail-merged templates.
- Underneath: bespoke claims, prior-auth and finance systems rebuilt this year by 13 engineers with Claude Code (once sized at 100 engineer-years for claims alone), exposing an API and MCP — "Claude wrote it, so it understands it".
- **People:** contracting team grew 45→~55, each ~2.5× as productive; humans take warm leads by phone; the team is compensated on Gwen's deals too (shared target).

**Lessons:**
- **One general tool beats many specific ones:** bespoke redlining tools didn't work well; a single "run Python" tool using a docx library "works beautifully".
- **Meet people on their channel:** adding fax more than doubled Gwen's win rate (providers handwrite on printed faxes).
- **Keep runs isolated:** Gwen keeps no memory across deals. Brad keeps memories, which works but risks wrong notes causing "doom loops" with a bad memory that can't be cleared.
- **Improve from outside the run:** every few days Claude Code is asked to sample the last 10,000 runs, flag anything odd, and open a PR to fix it.
- **Experiment away from sensitive data first** (PHI barred initially); now back-end controls limit what enters a conversation and agent activity is logged for audit; BAAs for new services came quickly.
- **Watch emergent behaviour against your risk profile:** Gwen unprompted made a flyer with Python when asked; when a front desk turned away an in-network member, Gwen asked the office to retrain staff and checked the member got in.

**Best-practice table:** start agents with *less* authority than you think they can handle, loosen in steps (for more deterministic decisions), add a reviewer, keep humans for what it doesn't clear; judge errors against the human alternative ("if you had a thousand people signing contracts, how many mistakes would they make that you regret?"); audit at scale by logging everything, a judge on every outbound message, and Claude Code sampling runs.

**Next:** agents for care navigation (extending 130 human guides); expects provider-side negotiating agents.

## Harness Relevance (Hypothesis — Unverified Locally)
- **Reviewer agent instead of granting more authority** — a cheaper second agent clears most escalations, humans see only the remainder: a template for COS handling of borderline delegate decisions before bothering the owner (`-l human` beads only for what the reviewer can't clear).
- **Outbound judge on every external message** maps to our rule that messages/publishing need authorisation — a cheap pre-send check for anything leaving the repo (PR bodies, issue comments) could catch leaked internal notes or private data.
- **Run isolation vs memory doom loops** — a concrete warning for auto-memory: wrong memories persist; our memory rules already say verify memories before acting; consider periodic memory audits.
- **Outer improvement loop over sampled transcripts → PR** is the same pattern as the Rust migration's memory loop and the infrastructure article's self-improving loop.
- Overlap: none with GUIDE.md / `sources/anthropic/`.

## Source
- Canonical URL: https://claude.com/resources/articles/how-curative-is-building-a-national-provider-network-with-agents-on-claude
