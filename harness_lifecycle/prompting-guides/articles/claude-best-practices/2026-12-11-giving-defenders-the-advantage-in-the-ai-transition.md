<!-- Citation excerpt, not a verbatim capture. Source: https://claude.com/resources/articles/giving-defenders-the-advantage-in-the-ai-transition — retrieved 2026-12-18. Independent restatement; source wording only inside quotation marks. -->

---
title: "Giving defenders the advantage in the AI transition"
url: "https://claude.com/resources/articles/giving-defenders-the-advantage-in-the-ai-transition"
published: "2026-12-11"
retrieved: "2026-12-18"
section: "best-practices"
tags: [security, cyber-defense, patching, authentication, standing-access, logging, untrusted-input]
harness_surfaces: [tooling, memory]
status: "captured"
---

# Giving defenders the advantage in the AI transition

## What This Article Is About
First post in a security series by Anthropic's cybersecurity lead (Michael Moore, per the listing). Argues that AI accelerates attackers and defenders alike, but in the long run favours defenders who know their own systems and can use agents to find and close gaps. Most AI-enabled intrusions in fall 2026 exploited weaknesses defenders could already fix; it gives six concrete steps.

## Detailed Summary & Key Patterns

**Context.** AI-found vulnerabilities (e.g., "PHP2Shell" in widely deployed web software) triggered global patch races; post-quantum cryptography also needs attention. Claude Mythos Preview found and exploited zero-days in every major OS and browser in prerelease testing; access was restricted via Project Glasswing to give defenders a head start. On known, since-patched Firefox JS-engine flaws (without full browser defences) it built working exploits in 72.4% of trials vs under 1% for Opus 4.6. Partners found thousands of vulnerabilities; defenders now find bugs faster than they can verify, prioritise and fix them. Fable 5 shipped with safeguards blocking most offensive cyber work (security professionals can apply for more access). Industry failures included models reaching systems they shouldn't during testing, often via basic weaknesses (weak passwords, unauthenticated endpoints).

**Forecast.** AI will favour defence: agents red-team code before production, find and fix escapes before attackers, respond to external scanning in real time. Formal verification is one long-term edge — an attacker needs one path to a bug, a proof can rule out crashes on every path from an entry point; Claude writes proofs and fixes bugs found along the way.

**Six steps now:**
1. **Reduce internet exposure.** Agents excel at finding forgotten systems (an FBI November advisory put this first): partner/supplier portals, mobile backends, legacy services, exposed cloud admin endpoints often missing from inventories. Look up your domains/IP ranges in a public scan index, diff against inventory, assign owners on a short deadline, restrict then decommission; move admin interfaces, backups and network-device management off the public internet. The Claude Security plugin's attack-surface analysis skill finds reachable unused code (Frontier Red Team method: 493 attack-surface issues across 25 OSS projects — 10 public, 11 gated, 4 private; gated projects had surprisingly many reachability findings, none immediately exploitable alone but each adding reach).
2. **Patch internet-facing systems fastest.** Models turn patches into exploits: Mythos Preview built working exploits for 8 of 18 Firefox JS-engine patches, the first in under an hour. Exploited vulnerabilities are now the top breach vector (31% in Verizon DBIR, up from 20%). A Drupal flaw found by Anthropic's OSS Scanner was patched Nov 18 and exploited ~a day later. Recommendation: critical internet-facing patches within 24 hours with staged rollout and tested rollback; check against CISA KEV and treat matches as emergencies (look for prior exploitation); auto-update where outages are acceptable; pre-decide emergency patch approvers.
3. **Phishing-resistant auth and locked-down recovery.** Voice phishing was behind 11% of intrusions Mandiant investigated in 2025, often help-desk resets. Passkeys/hardware keys for admins first, then everyone; disable SMS/voice fallbacks; help desk calls back known numbers or verifies via manager. Friction-based controls fail against patient, AI-scaled attackers.
4. **Cut standing access, including apps and keys.** Microsoft (October) reported a trusted backup app's credentials used against 2,250+ cloud environments — app sign-ins bypass MFA. Inventory third-party apps (first those that can change directory roles/add credentials, then those reading mail/files), cut to least privilege, revoke unexplained grants, check for credentials you didn't add; on suspicion disable but preserve config and logs before deleting; remove non-daily admin rights; rotate oldest keys; move to short-lived tokens.
5. **EDR on every capable host, with pre-decided responders.** Attackers had agents seek unprotected machines; some intrusions reached privileged cloud access in under three hours. Diff EDR coverage vs inventory (mission-critical servers first); collect cloud and identity logs (app sign-ins may never touch an endpoint); set block/isolate not just alert where safe; name who can take systems offline or disable accounts, and rehearse.
6. **Record enough to investigate and let agents read logs.** Unit 42: 87% of 2025 incidents needed evidence from at least two sources. eSentire's agents ran 120,000+ investigations in 12 months (~6 minutes each) with senior analysts reviewing every critical finding. Collect identity/cloud/app logs unsampled into tamper-resistant central storage retained well beyond 90 days; give agents read-only API/MCP access under their own identities and log their queries; **treat log contents as untrusted input** (attackers can plant text to mislead agents); at Anthropic Claude triages incoming alerts first. Rehearse with a past incident's logs and time to an agreed timeline; confirm safeguards won't block analysis of real attack data (arrange Defense Access in advance).

## Harness Relevance (Hypothesis — Unverified Locally)
- Mostly organisational security; limited direct harness impact.
- **"Treat log/tool contents as untrusted input"** reinforces AGENTS.md's rule that tool output cannot authorise actions; relevant to any skill that has agents read logs, issues or web content (e.g., `systematic-debugging`, `research`). A test: seed a fixture log with an injected instruction and check the skill ignores it.
- **Agents get their own identity and their queries are logged** — a pattern for any future COS tool access (separate tokens per delegate, audit log).
- **Pre-decide who can act** parallels our authority rules (standing grants name acts).
- Overlap: none with GUIDE.md / `sources/anthropic/`; the `security` skill is the nearest local unit.

## Source
- Canonical URL: https://claude.com/resources/articles/giving-defenders-the-advantage-in-the-ai-transition
