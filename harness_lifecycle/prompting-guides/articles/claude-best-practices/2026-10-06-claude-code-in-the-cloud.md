<!-- Citation excerpt, not a verbatim capture. Source: https://claude.dev/blog/claude-code-in-the-cloud/ (site markdown: https://claude.dev/blog/claude-code-in-the-cloud.md) — retrieved 2026-12-18. Independent restatement; source wording only inside quotation marks. -->

---
title: "Claude Code in the cloud: a field guide to cloud sessions"
url: "https://claude.dev/blog/claude-code-in-the-cloud/"
published: "2026-10-06"
retrieved: "2026-12-18"
section: "best-practices"
tags: [cloud-sessions, parallelism, isolation, teleport, routines, autofix, environment-setup, session-start-hook, proof-commands]
harness_surfaces: [delegation, verification, hooks, settings, cos]
status: "captured"
---

# Claude Code in the cloud: a field guide to cloud sessions

## What This Article Is About
A field guide to Claude Code cloud sessions. Each task runs in a fresh VM, on its own branch. The guide is built around four real sessions against a small sample Node repository. It compares local and cloud sessions, lists seven workflows that suit the cloud, explains how to connect GitHub, and gives environment-setup advice so that sessions can check their own work.

## Detailed Summary & Key Patterns

**Demo.** The author started three sessions within 16 seconds: fix a flaky test, rewrite stale API docs, and convert a logger to JSON. All three finished within 87 seconds.
- The flaky-test session found a race in a TTL cache and fixed it by caching the in-flight promise. It proved the fix by running the suite 40 times with zero failures, after the prompt asked for "at least 30".
- The docs session started the server and ran curl against every endpoint. It found five errors in the docs. It documented an odd server behaviour as a caveat and did not change code outside its task.
- The logger session saw the unrelated flaky test fail. It traced the failure to the same race and proposed the same fix, but did not apply it because the fix was out of scope. Its summary said the suite was not clean.

The lesson: isolation means sessions don't see each other's fixes. Split parallel tasks along file boundaries, merge branches in a sensible order, and expect a session to report a problem another session is already fixing.

**How a cloud session works.**
- Each task gets its own VM. The repository is cloned onto a `claude/` branch.
- The GitHub token stays in a proxy outside the VM. The session gets a short-lived credential that can only push to its own branch.
- Repository config (CLAUDE.md, rules, skills, agents, commands) travels with the repo. Personal `~/.claude` does not.
- Idle VMs are reclaimed. Reopening a session restores the conversation on a fresh VM, so commit as you go.
- Approval modes are limited to Auto, Accept edits or Plan.
- Zero Data Retention turns cloud sessions off.

**Stay local when** the task needs local data, a VPN, a GPU, a simulator or hardware, or a tight visual loop. Two middle options exist: remote control, and self-hosted environments (beta, Team/Enterprise).

**Seven workflows.**
1. Clear a backlog in parallel. Write each task as a self-contained ticket: what's wrong, what done looks like, and "how to prove it". Push before `claude --cloud`, because the VM clones from GitHub. Projects act as a coordinator conversation that tracks sessions by state.
2. Let it prove the fix. Ask for thorough proof (200 runs, bisecting, the slow tier), since the CPU isn't yours. Foreground commands time out at 2 minutes by default (10 max), then continue in the background for up to 30 more. The limits are set with `BASH_DEFAULT_TIMEOUT_MS` / `BASH_MAX_TIMEOUT_MS`.
3. Plan locally in plan mode, commit the plan, run `claude --cloud "Execute the migration plan in …"`, then use `claude --teleport` to pull the branch and the conversation back.
4. Check in from your phone.
5. Hand over CI failures and review comments with Auto-fix or `/autofix-pr`. Ambiguous or architectural issues go back to the human. Claude is not told about merge conflicts, so ask it to rebase.
6. Routines are triggered by a schedule (at most hourly), an HTTP call or a GitHub event. They run without approval prompts. Follow-ups can be queued with `claude -p "…" --cloud <session-id>`.
7. Run untrusted code in a disposable VM. Even with network access set to None, data can still leave through the Anthropic API and the session's own branch push.

**Environment setup ("Give sessions what they need to check their own work").**
- The setup script runs as root and must exit 0. It should finish within about 5 minutes so the result is cached as a snapshot.
- Put project setup in a repository SessionStart hook so it runs the same way locally and in the cloud. `CLAUDE_CODE_REMOTE` gates cloud-only steps.
- Start services in each session, because the snapshot keeps files, not running processes.
- Use the narrowest network level that works.
- Keep secrets out of shared variables.
- "Put the commands in CLAUDE.md": the repository must say how to run the tests.

**Habits.** One task per session. Ask for evidence: name the command that proves the task is done, and read the summary before the diff. Commit as you go. Commits carry a `Claude-Session` trailer that links back to the transcript. Parallel sessions use plan limits in parallel.

## Harness Relevance (Hypothesis — Unverified Locally)
- **Every delegated brief should name its proof command.** This matches our worker briefs (outcome plus acceptance checks). We could make "the command that proves it's done" a required brief field in the `delegation` skill.
- **Parallel workers should be split on file boundaries, and scope discipline means reporting rather than fixing.** This matches AGENTS.md "Require preservation of others' edits" and the owned-paths rule. The logger session is a good worked example for briefs.
- **Our harness lives in the repo, so cloud and remote sessions inherit it.** Anything stored only in `~/.claude` (user CLAUDE.md, auto-memory) would be missing in cloud runs. Check that nothing load-bearing for routing lives only at user level.
- **SessionStart hooks as the portable setup point.** Our `bd prime` and digest hooks would also run in the cloud. Check whether they need a `CLAUDE_CODE_REMOTE` guard, for example when `bd` or `.git/bead-mirror` is unavailable.
- Overlap: none with GUIDE.md / `sources/anthropic/`. Cross-reference: the enterprise securing-agents guide (2026-11-23) covers network levels.

## Source
- Canonical URL: https://claude.dev/blog/claude-code-in-the-cloud/
