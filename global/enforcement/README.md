# enforcement — the layer the harness enforces

Real files of the **enforcement layer** (permission rules + hooks) that the model cannot bypass. The rule document is `global/skills/harness-engineering/SKILL.md`; it holds only the "why", and all the values are here.

```
claude/
  settings.fragment.json           # common deny/ask/allow + PreToolUse guard wiring → merged key by key into ~/.claude/settings.json
  hooks/
    pre-tool-use-bash-guard.sh     # blocks dangerous patterns whose argument position is free (exit 2) — rm -rf /, force push, --no-verify, pipe-to-shell, sudo (except the read-only prod wrappers)
    post-tool-use-audit.sh         # optional. Appends tool calls to a per-day JSONL (for observation). Not wired by default
    user-prompt-submit-session-title.py  # names the session after the to-do number it took (`#176 제목`). fail-open
codex/
  config.fragment.toml             # only the two keys approval_policy / sandbox_mode → merged into ~/.codex/config.toml
```

## Install contract

- **Install globally, and only merge.** `bootstrap.sh` adds only the items missing from the `permissions.deny/ask/allow` arrays and records what it added in `managed` of `.dev-conventions.lock`. It does not touch existing items or hooks another tool put in (→ design §7.3).
- The hook arrays of the global `settings.json` already contain **wrappers managed by external tools**. Do not replace an array; only append items.
- `{{DEV_CONVENTIONS_DIR}}` is replaced at install time with the absolute path of the repo (`bootstrap.sh` detects it from its own location). Hook scripts are not copied but referenced directly by repo path — `git pull` in the repo is the update.
- Do not put project-specific allows here (the project's script names, exact rules such as `rm -rf dist`). They go to the project's `.claude/settings.json` (→ design §6.4).

## Where these values come from (reverse-collected 2026-09-18)

`settings.fragment.json` was made by combining two sources.

1. **`~/.claude/settings.json` on this PC** — the deny 10 / ask 20 / allow 96 actually in use. This was the de facto original, and bringing it into the repository is this reverse collection.
2. **The previous project template** (`templates/harness/claude/settings.json`, permission pattern B) — added the items missing from the global settings (`rm -rf /*`, `rm -rf ~*`, ask for dependency changes, finer `.env` rules).

**Discarded** (values specific to a machine — design §7.7):

- 60-odd one-off allows accumulated during sessions — absolute paths (`/Users/kwanghun/...`), names of specific projects, lookups of specific files, things like `echo "…complete"`. They do not port.
  - One of them had a local development DB password embedded as a string. It was not brought into the repository.
- `model`·`theme`·`statusLine`·`tui`·`effortLevel`·the plugin list — taste and UI.
- `permissions.additionalDirectories` — absolute paths that differ per machine.
- `permissions.defaultMode` — this PC had `auto`, the template had `default`. It was judged a value to choose per environment and **left out of what is installed**. bootstrap neither reads nor writes this key.

**Where the judgement diverged** (differences you need to know before installing):

| Item | This PC now | This file | Why |
|---|---|---|---|
| Reading `.env` | Broad deny in one line, `Read(**/.env.*)` | Enumerates `.env.local`·`.env.*.local`·`.env.production` | deny cannot have allow exceptions, so a broad deny makes even the committed `.env.example` unreadable. But installing only merges, so the existing broad deny on this PC stays as it is — to narrow it you have to delete it by hand |
| Dependency changes | No ask (`Bash(pnpm:*)` allow) | ~~`pnpm add`/`pnpm remove` ask~~ → lifted 2026-10-22 | Design §5.1 required it, but it was removed in "2026-10-22 adjustment" below |
| `curl`/`wget` | `Bash(curl:*)` allow | Put in neither | This PC had allow, the project template had ask. There is no basis for calling either one common to all projects, so it is not decided globally |

## 2026-10-22 adjustment — "ask only about destructive things" in bypass mode

In bypass mode allow has no meaning and only deny, ask, and the guard remain. In that state, the items that asked even about work that can be reverted were cleaned up (a decision that overturns "ask for push/dependency changes" in design §5.1).

| Change | Reason |
|---|---|
| deny `Bash(sudo:*)` removed → moved to the guard's sudo pattern | deny cannot have allow exceptions, so it blocked even the read-only wrappers on the chois server (`sudo prod-ps\|prod-stats\|prod-logs\|prod-inspect`). The guard lets only these wrappers through and blocks any other sudo in command position. On a PC without the wrappers it is simply command not found |
| ask `rm:*`·`rmdir:*` → ask only for `rm -r`·`-R`·`-rf`·`-fr`·`-Rf`·`-fR` | Deleting a single file is not asked about; only recursive deletion is. Because it is prefix matching, it cannot catch variants such as `rm -r -f x`, `rm x -rf` (deny and the guard block root/home targets) |
| ask `git push:*` removed | An ordinary push can be reverted. deny + the guard block force push. Note that prefix rules cannot catch `git push origin --delete` |
| ask `git branch -d:*` removed | It deletes only merged branches. `-D` stays |
| ask `pnpm add/remove:*` removed | Can be reverted from the lockfile diff |
| ask `psql:*` removed | It was asking even about read queries. The paths that change the schema (`db:push`·`db:migrate`·`supabase db reset`) stay |

The installer **only adds**, so on a PC where it is already installed you have to reinstall with `./bootstrap.sh --uninstall --agent claude && ./bootstrap.sh --agent claude` for the removed items to go away.

## Reference and comparison record

- Reference date: 2026-09-09. Claude Code's permission rule and hook syntax was compared with the official documentation (`code.claude.com/docs/en/permissions`, `/hooks`).
  - Rule evaluation order deny → ask → allow, first match. deny cannot have allow exceptions.
  - Bash rules are **prefix matching** in the form `Bash(git push *)` (= `Bash(git push:*)`). Compound commands (`&&`, `;`, `|`) are matched per subcommand, and deny/ask look inside subshells and substitutions too.
  - A bare file name such as `Read(.env)` matches at any depth. `Write(...)` path rules are ignored, so use `Edit(...)`.
  - hook: `matcher` is a tool name (`"Bash"`, `"Edit|Write"`, regex). **exit 2 + stderr** is the reason for blocking. exit 0 is no judgement.
- The three permission patterns (A/B/C) and the basic deny list were adapted from pattern B of hidekazu-konishi's "Claude Code Harness and Environment Engineering".
- Codex keys (`approval_policy`, `sandbox_mode`, profiles, trust model, precedence) follow the OpenAI Codex configuration documentation. `hooks.json`·`rules/` were **excluded** because their schemas could not be verified.

## Design notes

- **The ban on `--no-verify` is in the hook, not in a deny rule.** The prefix rule `Bash(git commit --no-verify *)` cannot catch `git commit -m x --no-verify`. Flags whose argument position is free are enforced by the hook's regex. This is an example of "moving a prose rule down to the enforcement layer".
- To prevent false positives such as `-n` inside a commit message, the guard matches only the git flag patterns against **a string with the quoted contents emptied**.
- The guard parses the payload with `jq` → `python3` in that order, and if neither is present it is **fail-closed (blocks everything)**. That was judged better than a safeguard being silently disabled. If you do not like this behaviour, change that branch to `exit 0`.
- Package manager script names in allow are broad, per tool, as in `Bash(pnpm:*)`. Per-project script names are not hard-coded globally — that is the job of the project's `.claude/settings.json`.
- Recursive `rm` (`rm -rf:*`, etc.) is ask. If deletions inside a project such as `rm -rf dist` are frequent, add an **exact rule with the path hard-coded**, such as `Bash(rm -rf dist)`, to allow in that project's `.claude/settings.json`. deny `Bash(rm -rf /*)`·`Bash(rm -rf ~*)` are evaluated first, so it is safe.

## Session name hook (2026-12-10, nowhere)

Running several sessions at once makes it confusing which session is on which track. When a prompt is submitted, the hook picks up the to-do number and names the session like `#176 MOLA 통합 앱(Flutter)`. `hookSpecificOutput.sessionTitle` has the same effect as `/rename`, so it shows in the terminal tab title and the `/resume` list (compared with the Claude Code hooks documentation, v2.1.341).

| Order | When | Number |
|---|---|---|
| 1 | Always (even if there is a name) | The prompt starts with `#NNN `·`#NNN:` and that is the only to-do number in it — the way for a person to change the name |
| 2 | When there is no name | `NNN-` in the branch name (`todo/176-…`) |
| 3 | When there is no name | Exactly one `#NNN`·`NNN번`·`todo/NNN` in the prompt (excluding pasted text, code blocks, and `PR #NNN`) |
| 4 | When there is no name | The first line of the previous answer is `#NNN : 제목` — this relies on always-on's to-do report format. If you change that line, change this hook too |

- A number is used only if `NNN-*.md` exists under the path in the `todo` parameter of the repository's `AGENTS.md` (and `done/`). In a worktree it also looks at the to-dos of the main working tree (the worktree side may be stale). In a repository without the `todo` parameter it does nothing.
- The name is the first title of the to-do (`# TODO #NNN: …`) with the prefix removed, cut at 40 characters.
- Once a name is set it changes only through 1. This keeps it from wavering when another number is mentioned during work. The same goes for a name set directly with `/rename`.
- **It is fail-open** — the opposite of the guard: on an error or when it cannot decide, it exits 0 without output. It runs on every prompt in every repository, and failing to set a name is not an incident. ≈50ms per run (two git calls).
- It is for Claude Code only. Codex has no hook output that changes the session name.

## Wiring the audit hook (optional)

Add it to `hooks` in the global `settings.json`. It runs on every tool call, so only when needed.

```json
"PostToolUse": [
  {
    "matcher": "*",
    "hooks": [
      { "type": "command", "command": "<repo>/global/enforcement/claude/hooks/post-tool-use-audit.sh", "timeout": 5 }
    ]
  }
]
```

The default path is `~/.claude/audit/YYYY-MM-DD.jsonl`; change it with `CLAUDE_AUDIT_DIR`. One line = `{"ts": ..., "payload": <hook 입력 전체>}`.

## How to verify

```sh
python3 -m json.tool claude/settings.fragment.json >/dev/null
bash -n claude/hooks/*.sh
printf '{"tool_input":{"command":"rm -rf /"}}' | bash claude/hooks/pre-tool-use-bash-guard.sh; echo $?   # 2
printf '{"tool_input":{"command":"git commit -m x --no-verify"}}' | bash claude/hooks/pre-tool-use-bash-guard.sh; echo $?   # 2
printf '{"tool_input":{"command":"pnpm test"}}'  | bash claude/hooks/pre-tool-use-bash-guard.sh; echo $?   # 0
printf '{"tool_input":{"command":"sudo id"}}'  | bash claude/hooks/pre-tool-use-bash-guard.sh; echo $?   # 2
printf '{"tool_input":{"command":"sudo prod-ps"}}'  | bash claude/hooks/pre-tool-use-bash-guard.sh; echo $?   # 0
# session name — in a repository that has to-dos. No output means the name is not changed
printf '{"cwd":"<repo>","prompt":"#176 시작"}' | claude/hooks/user-prompt-submit-session-title.py   # {"hookSpecificOutput": {…, "sessionTitle": "#176 …"}}
printf '{"cwd":"<repo>","prompt":"#143도 봐줘","session_title":"#176 …"}' | claude/hooks/user-prompt-submit-session-title.py   # (no output)
printf 'not json' | claude/hooks/user-prompt-submit-session-title.py; echo $?   # 0, no output
```

Whether a session name is actually set takes one model turn to see. Do not try to see it for free by attaching a hook that blocks the prompt — a blocked prompt discards `sessionTitle`, and a block that finishes first cancels other hooks still running (measured 2026-12-10). In a repository that has to-dos, after `claude -p "#NNN ok라고만 답해" --model haiku --tools "" --strict-mcp-config` (≈$0.002), it is fine if that session's transcript has `{"type":"custom-title","customTitle":"#NNN …"}`.
