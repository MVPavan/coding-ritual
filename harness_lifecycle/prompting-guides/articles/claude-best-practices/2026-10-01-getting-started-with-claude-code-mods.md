<!-- Citation excerpt, not a verbatim capture. Source: https://claude.dev/blog/getting-started-with-claude-code-mods/ (site markdown: https://claude.dev/blog/getting-started-with-claude-code-mods.md) — retrieved 2026-12-18. Independent restatement; source wording only inside quotation marks. -->

---
title: "Getting started with Claude Code mods"
url: "https://claude.dev/blog/getting-started-with-claude-code-mods/"
published: "2026-10-01"
retrieved: "2026-12-18"
section: "best-practices"
tags: [mods, plugins, hooks, middleware-chain, ui-render, plugin-validate, plugin-test, guardrails, hot-reload]
harness_surfaces: [hooks, plugin, tooling, settings]
status: "captured"
---

# Getting started with Claude Code mods

## What This Article Is About
A tutorial on Claude Code mods, written by Addy Osmani. A mod is a JS/TS module, shipped inside a plugin, that sees every session event and can observe it, rewrite it or answer it. Mods can also draw their own UI. The tutorial builds an ~80-line "Token Weather" context-usage band from an empty folder, then tours two larger mods: Blast Radius, a risky-command hold, and Replay Theater, a step-through of the last turn's edits. Mods need Claude Code 2.1.287 or later and are on by default.

## Detailed Summary & Key Patterns
- **Structure.** A mod is a normal plugin (`.claude-plugin/plugin.json`). `hooks/hooks.json` names exactly one module under `modules`, and that module exports `register(on, options)`. Each hook is `on(event, matcher?, async ($, e, next) => …)`, where `$` is the mods API (ui, session, state, store, fs, process, clock, http, tool, command, model…).
- **A middleware chain with three moves.** *Observe*: await `next(e)` and inspect the result. *Rewrite*: call `next({...e, command: safer})`. *Answer*: return `{deny: "…"}` without calling `next`. Events include tool calls, the submitted prompt, turn start and finish, session start and end, slash commands, and `ui.render` for every interface component. The module runs in its own sandbox with no DOM and no Node, so it reaches the outside only through `$`.
- **How mods differ from settings hooks.** A settings hook runs a shell command per event and talks JSON over stdin and stdout. A mod is loaded once and stays resident. It can keep state, draw live UI, open panes, run processes, and register slash commands or tools the model can call. Some of Claude Code's own features are mods, including AGENTS.md support and the `/diff` pane.
- **The shortcut.** Describe the mod you want to `claude`, allow hot reload, and it appears when the turn ends. The built-in mod-writing guide covers state, validation and events.
- **State.** Module-level variables reset on every hot reload, so persist in `$.state`. State keys are declared in a type contract (`types/index.d.ts`, `interface PluginState`) referenced from the manifest, and `claude plugin validate` errors on undeclared keys. Reading `$.state.get` inside a render subscribes that drawing, so it redraws on its own.
- **Subagent filtering.** Skip `turn.complete` events that carry an `agentId` to count only main-loop turns.
- **Checks.** `claude plugin validate` reports which hooks the module registers, which calls it makes and which state it reads and writes. `claude plugin test` runs `*.test.ts` against the real runtime, with test hooks placed after the mod to stub Claude Code's answers.
- **Distribution.** Same as any plugin: a marketplace file, then `claude plugin install … --scope user`, or submit it to the Claude directory. A mod has the same access as Claude Code, so read a repository before installing from it.
- **Blast Radius.** It holds Bash calls such as `rm -rf`, `git reset --hard`, `git clean`, force-push and migrations. It runs dry runs through `$.process.run` with argv arrays (`git clean -n`, `git status --porcelain`, …) and shows Proceed/Cancel buttons. A hook gets 10 seconds of its own time, but time spent waiting inside `$` calls doesn't count. On Cancel it returns a deny message with a reason. The article's own caveat: "It's a safety net, not a permission system". It reads command text, so `$(…)`, aliases and scripts get past it. Use permission rules for hard blocks.
- **Replay Theater** records Edit/Write before and after each call and steps through the diffs in a pane.

## Harness Relevance (Hypothesis — Unverified Locally)
- **A new enforcement surface for the plugin.** A mod's resident state and "answer" move could replace some of our shell hooks. One example is a guard that denies `git add -A`, `--no-verify`, force-push and `reset --hard` with a reason that cites AGENTS.md. It inherits the same text-matching limit, so it complements permission deny rules rather than replacing them (consistent with the securing-agents guide).
- **`claude plugin validate` and `claude plugin test` as gates** for anything we ship in mvp-plugin. These could become a harness-publish check if we ship mods.
- **A context-usage readout** (Token Weather) is a cheap way to make compaction pressure visible to the owner in long orchestrator sessions.
- **Caution.** Mods are Claude Code-only, so the dual-manifest plugin (Claude + Codex) would need a fallback. Verify the version floor before adopting.
- Overlap: none with GUIDE.md / `sources/anthropic/`. Related: the built-in `plugin-authoring` skill.

## Source
- Canonical URL: https://claude.dev/blog/getting-started-with-claude-code-mods/
