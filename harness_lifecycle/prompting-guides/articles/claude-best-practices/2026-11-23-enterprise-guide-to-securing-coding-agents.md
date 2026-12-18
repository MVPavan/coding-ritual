<!-- Citation excerpt, not a verbatim capture. Source: https://claude.com/resources/articles/enterprise-guide-to-securing-coding-agents — retrieved 2026-12-18. Independent restatement; source wording only inside quotation marks. -->

---
title: "The enterprise guide to securing coding agents"
url: "https://claude.com/resources/articles/enterprise-guide-to-securing-coding-agents"
published: "2026-11-23"
retrieved: "2026-12-18"
section: "best-practices"
tags: [security, prompt-injection, permissions, hooks, sandbox, managed-settings, auto-mode, least-agency]
harness_surfaces: [hooks, tooling, cos]
status: "captured"
---

# The enterprise guide to securing coding agents

## What This Article Is About
A six-chapter guide for technical and security leaders on Team/Enterprise plans (companion to the AI-Native SDLC Playbook) on bounding coding-agent risk with layered controls: a probabilistic judgement layer (alignment, prompt-injection probes, auto-mode classifier) and a deterministic fixed-boundary layer (permission rules, command parsing, hooks, sandbox, egress allowlists), centrally enforced via managed settings and piloted on one low-tier repository.

## Detailed Summary & Key Patterns

**Motivation.** Agents now write, review, test and merge. Salesforce (an Anthropic investor) reported 79% more PRs merged per developer and 5% fewer incidents after standardising on Claude Code.

**Ch.1 — Six vendor questions** (good vs weak answers): Does the model refuse when it should (trained refusal with published rates vs "system prompt says decline")? Are actions inspected outside the model before running (static command analysis + separate evaluator model + injection probes vs "model is capable")? Is blast radius bounded by the environment (kernel sandbox that admins can require and fail closed, or per-session VM; network egress allowlist vs "told not to leave the directory")? Can policy be locked centrally (managed hard-deny vs per-developer config and honour system)? Is generated code secure (automated security review + human approval of high-risk vs "trained to write secure code")? Can you reconstruct an incident (telemetry export, audit API, named gaps vs "logs on request")? Plus the usual SaaS checklist (SSO/RBAC, no training on commercial data, ZDR-like Enterprise Frontier Safeguards, BAA/HIPAA config, CMEK options, SOC 2 Type 2, ISO 27001). Cyber Verification Program for security professionals.

**Ch.2 — Four agent-specific risks:**
1. *Credentials and privilege:* anything readable can leak. Remove standing secrets (workload identity/OIDC short-lived tokens), narrow scope/lifetime, hooks to block secret-containing commits, push-time secret scanning, sandbox hides credentials, cloud sessions only hold what you place. Agents run as the developer, so logs can't distinguish them — apply **least agency**, check tool calls against policy outside the model, audit agent identities, keep transcripts and OpenTelemetry, give CI agents their own revocable identity (GitHub Action as its own App).
2. *Unvetted dependencies and extensions:* agents add packages in minutes. MCP servers, plugins, skills, subagent definitions and a repo's CLAUDE.md are dependencies too — and they reach the agent the moment they load (descriptions enter context before any work). Use an internal vetted registry enforced by egress allowlist, pin versions with automated upgrade PRs, marketplace allowlisting; Enterprise scans uploaded skills/plugins.
3. *Exfiltration:* domain allowlists can't tell your account from an attacker's (allowing github.com allows pushes to an attacker repo); DNS can carry data; leaked tokens are used from anywhere. Allowlist per agent down to org/path, filter and log DNS, limit storage by role/IP, DLP on uploads; self-hosted environments for custom proxies.
4. *Prompt injection* (OWASP #1 since 2023): like social engineering, the injected agent acts with its own permissions and logs look legitimate. Vectors: issues, PR comments, dependency READMEs/changelogs, fetched pages, MCP tool responses, source comments. Defence must be layered.

**Ch.3 — Judgement layer.** Alignment: in Claude Code tests without production safeguards, current models refused 81–85% of malicious requests while completing 98–100% of dual-use/benign ones; trained to prefer cautious/reversible actions, ask rather than improvise, and not treat fetched instructions as the user's — but alignment lowers likelihood, not severity. Gray Swan indirect-injection benchmark (15 tries/scenario, probes off): Opus 5.5 1.0%, Fable 5.2 4.1% (most Fable hits were requests rerouted to an older model). **Prompt-injection probes** annotate suspected injected text in tool results with a warning and anchor the user's original task — content is usable, instructions treated as data. Shade (200 tries × 40 coding scenarios): probes cut success for Fable 5.2 from 89.8% to 28.2% and Opus 5.5 from 54.6% to 11.1%. **Auto-mode classifier** checks whether an action matches the user's stated intent; tool results are stripped from classifier input so injected text can't steer it. Trajectory Labs (Anthropic-funded, July 2026; 72 scenarios × 10): 0/720 succeeded against Claude Code auto mode (Fable 5, Opus 5, Sonnet 5) vs 5.83% (Codex auto-review) and 19.03% (Codex full access) with GPT-5.6 Sol. Human testers caught 13.6% of planted dangerous commands vs 89% for auto mode. Auto mode is default for interactive sessions; headless `claude -p`, Agent SDK and HIPAA default to manual. **High-stakes actions** (irreversible AND one mistake costs more than reviewing every instance) still need a human: prod DB migrations, IAM/credential rotation, infrastructure definition edits.

**Ch.4 — Fixed boundaries** (deterministic, but only block what you specify).
- Permission precedence: deny → ask → allow, so allow can't punch through deny; managed-settings deny can't be overridden. Avoid allow rules broad enough to run arbitrary code (`Bash(python:*)`). **Subagents inherit the parent's permission rules and mode.** Use permission rules for patternable yes/no ("never read credential files", "always ask before terraform apply").
- Bash parsing splits compound commands (`git status && curl …`, subshells) and checks each part; deny/ask apply in every mode including bypass. Rules match typed text — back them with sandbox/egress; use hooks for logic.
- Hooks (script/HTTP/MCP): **PreToolUse** can block/approve/ask/defer; **ConfigChange** can reject mid-session settings loosening. A hook "allow" can't override deny/ask or critical-path deletions. Managed hooks can't be removed; `allowManagedHooksOnly` disables user/project/plugin hooks. **By default a failing or timed-out hook lets the call through — set `onFailure: "block"`.** Don't duplicate permission-rule checks in hooks.
- Environments: local (agent can touch everything you can; fine for low-stakes; recommend enforcing sandbox), local sandbox (project-only writes, allowlisted network; developer/classifier can approve exceptions unless locked; add credential-path Read denies and credential masking; pair strict mode with `failIfUnavailable` or a failed sandbox runs uncontained; macOS/Linux/WSL2 only), cloud (per-task VM, GitHub creds outside VM; suits untrusted content and unattended work; owners publish locked shared environments; full lock needs self-hosting). Stripe: per-task disposable dev-box VMs with no production data or services — a blow-up is "fully contained". Network secrets stay outside the VM.

**Ch.5 — Central policy** (baseline vs locked): local sessions allowed/off; containment (`sandbox.enabled` → `failIfUnavailable` + `allowUnsandboxedCommands: false`); egress (`allowedDomains` → `allowManagedDomainsOnly`; WebFetch needs its own rules); reads (Read denies → `blockReadsOutsideWorkingDirectories`, `sandbox.filesystem.denyRead`); credentials (Read denies + `sandbox.credentials` masking; network secrets in cloud); connectors (`allowedMcpServers` → `allowManagedMcpServersOnly`); autonomy (managed deny/ask → `allowManagedPermissionRulesOnly`, `allowManagedHooksOnly`, `disableBypassPermissionsMode`). Managed settings arrive via server-managed, MDM/OS policy, or file; only server-managed reaches hosted cloud sessions; by default only the highest-ranked source applies, silently ignoring others — deliver by one route or set `managedSourcesBehavior: "merge"` and confirm with `/status`.

**Ch.6 — Pilot.** Tier repos by sensitivity and vet the vendor; pick a busy low-tier repo; deploy a baseline (strict sandbox, credential denies, masking, egress allowlist, auto mode, default cloud env, security-guidance plugin, hooks for non-negotiables); enable OpenTelemetry with tool content and keep sandbox/egress logs; **run two weeks without changing policy** so results trace to one config; review classifier denials, sandbox blocks, unsandboxed retries, refused egress — each is a working control or an unanticipated legitimate need; widen allowlists rather than relax denies; score against Ch.1 before expanding. Claude can do a first-pass gap list of your managed settings vs the Ch.5 table, quoting setting and value — a gap list, not an audit.

## Harness Relevance (Hypothesis — Unverified Locally)
- **Skills, plugins, CLAUDE.md are dependencies that act on load** — directly relevant to our plugin distribution and `reference_harnesses/` intake: harness-evaluate should treat third-party skill text as untrusted input and review it like a package.
- **Subagents inherit parent permission rules/mode** — COS delegates inherit whatever the orchestrator session allows; a broad allow in the root settings widens every worker. Audit `.claude/settings.json` allows for arbitrary-code patterns.
- **Hooks fail open by default; set `onFailure: "block"`** for safety-critical hooks — check our shipped hooks' failure behaviour.
- **ConfigChange hook** can detect a repo or worker loosening settings mid-session — candidate guard for delegated workers.
- **Bash parsing per compound part** narrows (but doesn't remove) the deny-rule bypass concern noted in the "Rethinking" article; text-variant bypasses remain.
- **Two-week fixed-policy pilot** is a good template for evaluating any new harness control: freeze config, then review each denial as "control working" vs "missing allowance".
- Overlap: none in GUIDE.md / `sources/anthropic/`; the `security` skill is the local owner.

## Source
- Canonical URL: https://claude.com/resources/articles/enterprise-guide-to-securing-coding-agents
