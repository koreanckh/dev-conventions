---
name: harness-engineering
description: When creating or changing .claude/, .codex/, hooks, permissions, skills, or subagents, or when about to add an "every time / never" (매번/절대) kind of rule to an instruction file
---

# Harness settings

`Agent = Model + Harness`. The model cannot be changed, so the result is decided by where and how you place what surrounds it — instruction files, permissions, hooks, skills, subagents, verification loops. This document is that **placement rule**. How an agent *works* (procedure) is already in [agent-workflow](../agent-workflow/SKILL.md), and how to leave state outside the session is in [handoff](../handoff/SKILL.md)·[todo-workflow](../todo-workflow/SKILL.md), so they are only referenced here. Values to change per project (script names in the allow-list, env file paths to protect) are under "Required project parameters" at the bottom, and the originals of the common values are in dev-conventions `global/enforcement/`.

## Principles

### Put a rule in the layer with the strongest enforcement

```
instructions     AGENTS.md / CLAUDE.md          advisory. The model can forget or ignore it
inside process   permissions · hook · lint · test  enforced by Claude Code/Codex. The model cannot bypass it
outside process  container · OS user · network    enforced by the environment. Holds even if the process is breached
```

- **In `AGENTS.md`, only "sentences that will be followed even if you forget the line is there".** If a rule would not be followed once forgotten, move it down to a layer below.
- **"Every time X, do Y" / "never do it" is not an instruction.** Use a hook (`PreToolUse` exit 2) or `permissions.deny`. Prompt rules break under pressure.
- Having the same rule in several layers is not a contradiction but a **backstop**. The textbook way for `.env` is to stack an instruction (do not touch) + deny (`Read(.env)`) + hook + not mounting it in the container.
- Permission rules and hooks are enforced **by the harness, not the model**. Whatever you write in `CLAUDE.md`, the permitted range does not change.

### An instruction file is a table of contents

- `AGENTS.md` is **a table of contents of ~100 lines, 200 at most.** It is not an encyclopedia. Give it an owner and review it like code.
- Procedures over 30 lines (deploy, review checklists) go to skills, constraints for specific paths only go to `rules/` with `paths:`, and detailed explanations go to `docs/`. In the instruction file only a pointer + a "read when" hint → the global `always-on.md` and the skills' `description` have that form.
- What is always loaded has a high context cost. **Inline only the few rules that apply to every piece of work**; the rest is on-demand.

### What goes where (layer selection table)

| What | Where | Why |
|---|---|---|
| Build/test commands, directory structure, summary of coding conventions | Root instruction file | Needed for every piece of work. Loaded again after compaction |
| Conventions valid only in a specific directory | Instruction file in that subdirectory | Loaded only when entering that path |
| Hard constraints tied to a path (e.g. rules for changing `migrations/`) | `.claude/rules/*.md` + `paths:` | Paid for only when touching the related files |
| Procedures and checklists (deploy, release, review) | `.claude/skills/<name>/SKILL.md` | Body loaded only when called. Only name and description are always there |
| Exploration and analysis that need isolation (codebase search, log analysis) | `.claude/agents/*.md` subagents | Separate context. Only a summary comes back |
| Deterministic "every time / never" rules, automatic lint/format | `hooks` (settings.json) | Enforced by code. No model judgement involved |
| Dangerous commands, protected paths, work that needs approval | `permissions.deny/ask/allow` | Enforced by the harness. Cheapest and surest |
| Access to external systems (issue tracker, browser, DB) | `.mcp.json` + allow/deny per tool | Scope control per tool |
| Architecture boundaries, direction of dependencies | **Custom lint / structural tests** | Mechanical enforcement instead of documents. Put how to fix it in the error message so that it teaches the agent |

### Separate the generator from the evaluator

- The most common failure of an agent: **writes code → rereads its own code → "looks fine" → ends. No actual test.** Self-evaluation is always optimistic.
- Verify not by rereading your own code but against **the spec, tests, and execution results**. Where possible, do it like a user (E2E, browser automation).
- **Do not delete or weaken tests to make them pass** (test ratchet). If one fails, fix the cause.
- Leave changes where review matters to **a separate evaluator** (a review subagent, another model), not the session that generated them. Review strength is proportional to risk → [agent-workflow](../agent-workflow/SKILL.md).

### Keep state outside the context

- An agent has no memory. Progress, decisions, and failed approaches go into **files** → [handoff](../handoff/SKILL.md). Completion conditions go into **a list written in advance** → [todo-workflow](../todo-workflow/SKILL.md).
- For long work, **a structured handoff + a clean reset** beats compaction. As the context limit approaches there is a tendency to wrap up hastily (context anxiety).
- Session start ritual: read the handoff → choose 1 open item → **verify the current state before new work** → work. One at a time.

### Start minimal, add after a failure

- A harness with 50 hooks cannot be maintained. Add **only rules for which a failure actually occurred**.
- If hooks block more than 80% of actions, the rules are unrealistic. Fix them before a habit of bypassing forms.
- As models get better, **take components out one at a time** and see what is actually load-bearing. A harness fills in the model's weaknesses, and weaknesses shrink.

## Setup / values

All values are real files in dev-conventions `global/enforcement/`. Here, only what/why.

### Permissions — three patterns and when to move between them

| Pattern | Harness | Environment | Approval frequency | Use |
|---|---|---|---|---|
| **A. approval-first** | Heavy deny/ask (even `Bash(*)`·`Edit(**)` are ask) | None | Every action | Production repos, a project you are attaching for the first time |
| **B. curated allow-list** ← default | Balanced deny/ask/allow | (Optional) separate OS user | Destructive work only | Everyday development |
| **C. sandboxed full-auto** | `bypassPermissions` | **Container + non-root + network filter required** | Almost never | Overnight batches, large refactors |

- The default is **B**. `global/enforcement/claude/settings.fragment.json` is B, and the global install lays this pattern down for every project.
  - deny: deleting root/home, `mkfs`, reading gitignored env files and `~/.ssh`·`~/.aws`. `sudo` is blocked in the guard hook because it needs an exception for the read-only wrappers.
  - ask: recursive `rm`, `git reset --hard`, `git clean`, `git branch -D`, publish, DB schema changes, `docker rm`. Ordinary pushes and dependency changes, which can be reverted, are not asked about (2026-10-22, dev-conventions `global/enforcement/README.md`).
  - allow: allowed broadly per tool (git, gh, package managers, runtimes, docker, file manipulation commands). The deny and ask above and the guard hook block what is dangerous. The real file is authoritative for the list.
- **When to move A → B**: if 80% of a week's approval prompts are the same 5 operations, put those 5 in allow by name.
- **When to move B → C**: only when all three hold — (1) there is a boundary outside the process, such as a container (2) the audit hook sends JSONL to persistent storage (3) a rollback strategy is defined in advance. C turns off the in-process gates because the layers below hold, so C outside a container is not a pattern but an incident.
- The evaluation order is **deny → ask → allow, first match.** deny cannot have allow exceptions (if `Bash(aws *)` is denied, an allow for `Bash(aws s3 ls)` is void too). Be careful with broad denies.
- Flags whose argument position is free (`--no-verify`, `--force`) cannot be caught by prefix rules → hook.

### Hooks — use per event

| Event | Use | Blocks |
|---|---|---|
| `SessionStart` | Injecting handoff/TODO state, logging the session ID | No |
| `UserPromptSubmit` | Classifying intent, injecting planning hints, session name — **`global/enforcement/claude/hooks/user-prompt-submit-session-title.py`** (to-do number, fail-open) | exit 2 |
| `PreToolUse` (`Bash`) | Blocking dangerous commands by regex — **`global/enforcement/claude/hooks/pre-tool-use-bash-guard.sh`** | exit 2 |
| `PreToolUse` (`Edit\|Write`) | Checking protected paths, worktree/plan readiness | exit 2 |
| `PostToolUse` (`Edit\|Write`) | Automatic lint/format of changed files, change journal | No (only annotates the result) |
| `PostToolUse` (`*`) | JSONL audit — `post-tool-use-audit.sh` (optional) | No |
| `Stop` | "Is it really finished" verification script, forcing a handoff update | exit 2 = refuses to end |

- **Only exit 2 blocks. exit 0 is logging.** A "safeguard" that only logs and exits 0 is not a safeguard.
- Write the reason for blocking to stderr specifically, **so that the agent can read it and find another way**. Write only "forbidden" and it retries with a variation.
- Keep hook scripts in `${CLAUDE_PROJECT_DIR}/.claude/hooks/` and commit them. Personal ones go in `~/.claude/settings.json`.
- Placement principle: **fast checks before the commit** (lint, a light guard), **heavy checks after integration** (mutation testing, detailed review → CI), **continuous monitoring** (dead code, drift → a scheduled janitor agent).

### File mapping per tool

Vendors have started reading each other's files (Copilot reads `CLAUDE.md`·`.claude/rules/`·`.claude/skills/`, Cursor reads `.claude/agents/`), and this mutual compatibility gives more real portability than any official standard. Keep `AGENTS.md` as the SSOT and provider files as thin adapters — exactly the Provider entrypoints rule in dev-conventions `AGENTS.md`.

| Feature | Claude Code | Codex | Commit |
|---|---|---|---|
| Repository instructions | `CLAUDE.md` → refers to `AGENTS.md` | `AGENTS.md` (concatenated in order root→cwd; `AGENTS.override.md` in a subdirectory replaces the parent; 32 KiB limit in total) | ✅ |
| Permissions, hooks | `.claude/settings.json` | `.codex/config.toml` (`approval_policy`, `sandbox_mode`) + `.codex/hooks.json` | ✅ |
| Personal overrides | `.claude/settings.local.json`, `~/.claude/settings.json` | `~/.codex/config.toml`, `--profile` | ❌ |
| Scoped rules | `.claude/rules/*.md` | `.codex/rules/*.toml` | ✅ |
| Skills | `.claude/skills/*/SKILL.md` | `.agents/skills/*/SKILL.md` | ✅ |
| Subagents | `.claude/agents/*.md` | `.codex/agents/` | ✅ |
| MCP | `.mcp.json` | Inside `.codex/config.toml` | ✅ (tokens via env) |

- Codex loads what is in `.codex/` **only after the project has been explicitly trusted**. It is the boundary that keeps a malicious repo clone from quietly changing the approval policy. If hooks do not run on a new PC, check trust first.
- Precedence (Codex): CLI flags > `--profile` > `.codex/config.toml` > `~/.codex/config.toml` > `/etc/codex/config.toml` > defaults.

## Cautions / known inconsistencies

- **Do not turn on `--dangerously-skip-permissions` / `bypassPermissions` on a host where home directory credentials (`~/.ssh`, `~/.aws`, tokens) are reachable.** Only inside a container. "Just this once" is forbidden in production repos too.
- **Make the secret deny broad, like `Read(**/.env.*)`, and even `.env.example` is blocked.** Not only reads but also Edit/Write and `sed -i` are refused with `File is covered by a Read deny rule` (while `cp` passes, so the same file is treated differently depending on the route), and the agent cannot maintain the template, which drifts from the actual settings (rawtolaw, 2026-10-21). deny cannot have allow exceptions, so keep it **enumerated** (`.env`·`.env.local`·`.env.*.local`·`.env.production`) — the global fragment has that form. The installer only adds, so on a PC where the old broad deny remains, delete it by hand. If the environment does not let you narrow it, write "a person edits `.env.example`" in the project document.
- **Claude Code too ignores `permissions.allow` in a project's `.claude/settings.json` before the workspace is trusted** (`Ignoring 6 permissions.allow entries from .claude/settings.json: this workspace has not been trusted.`). In a new environment the project backstop is not automatic — it needs the trust acceptance at the first interactive run (or `hasTrustDialogAccepted` in `.claude.json`) (measured 2026-09-18).
- **Claude Code credentials are split into separate Keychain entries per settings directory path** (`Claude Code-credentials` by default; with `CLAUDE_CONFIG_DIR`, a separate entry with a path hash). With an empty `CLAUDE_CONFIG_DIR`, `claude -p` does not run without logging in. To imitate "an environment without the global install", strip only the installed parts from an authenticated profile (measured 2026-09-18).
- **Priority fights between instruction files really happen, and the side that is missing loses.** On the same task, a session with always-on's lightweight policy did not call process skills, while a session without it followed Superpowers' SessionStart injection ("invoke the skill even at a 1% chance") and called `systematic-debugging` as soon as it started (n=1, 2026-09-18). Move or delete an overriding instruction and that override disappears with it.
- Claude Code ignores `Write(경로)` rules (only a warning). Restrict file writes with `Edit(경로)`.
- Rules that constrain an argument field directly, like `Bash(command:...)`, are ignored because compound commands can bypass them. Use the form `Bash(rm *)`.
- The notation of permission rules differs between blogs (`:*` vs ` *`, unofficial matchers such as `tool == "Edit"`). Official: `Bash(git push *)` (equivalent to `:*`); a hook `matcher` is a tool name/regex. The comparison is recorded in `global/enforcement/README.md`.
- The Codex `hooks.json`·`rules/` schemas could not be verified as of this document's reference date (2026-09-09). The template has only `config.toml`, and hooks are provided only for Claude Code.
- auto mode (a classifier examines actions) is an intermediate option between A and B. The classifier is tuned conservatively (FP 0.4%, FN 17%), an improvement over `--dangerously-skip-permissions` but not a substitute for human review. When using it, **do not write the default blocking rules from scratch; edit the baseline**.

## Required project parameters

The **global install** lays down the common deny/ask/allow and the guard hook (original: dev-conventions `global/enforcement/`). A project holds only what is unique to it.

- `verify` — the single entry point the verification gate and the Stop hook call.
- `generated` — paths to protect with an Edit guard.
- Subagent roles that are the same in every project (e.g. the read-only `reviewer`) are placed in `~/.claude/agents/` by the **global install** (original: dev-conventions `global/agents/`). Keep only roles unique to the project in the project's `.claude/agents/`. Create a definition when you find yourself launching the same worker repeatedly — do not list roles in advance. Turning on the `memory` field automatically attaches the Write and Edit tools, so do not use it for read-only roles.
- Keep **only allows unique to the project** in the project's `.claude/settings.json` (script names, exact rules such as `rm -rf dist`). Stacking a minimal deny for environments without the global install is allowed (a backstop).
- Do not edit global settings files (`~/.claude/settings.json`, etc.) directly. When something needs changing, change the dev-conventions original and reinstall with `bootstrap.sh`.
