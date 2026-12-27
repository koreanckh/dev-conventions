---
name: claude-headless
description: When calling an LLM with `claude -p` from a program, cron, systemd, or another scheduled job (running classification, summarization, or scoring on a subscription login)
---

# Calling `claude -p` from scheduled jobs

Rules for unattended jobs (scheduled batches, services) that use the Claude Code CLI as an LLM caller. The interactive defaults assume a person is sitting in front of it — repository instructions, tools, MCP, hooks, and session saving are all on. Call it as is and the input is contaminated, it slows down, and the output format wobbles. The observations come from money-fab (scoring disclosures every morning with Haiku on a subscription login, 2026-11-11), and the flag descriptions were rechecked with Claude Code 2.1.333 `--help` (2026-12-01). Nothing here differs per project.

## Principles

- **To run on a subscription login, do not use `--bare`.** `--bare` does not read OAuth or the Keychain and uses only `ANTHROPIC_API_KEY` or `apiKeyHelper` (`--help`: "OAuth and keychain are never read"). Turn things off one by one instead → "Setup / values" below. For a job that runs on an API key, `--bare` is the shortest way.
- **Send the input through stdin.** Given the prompt as an argument, it waited 3 seconds for stdin before proceeding. Without an argument it does not wait.
- **Call it from an empty folder outside any repository** (e.g. `~/.cache/<앱>/claude-cwd`). If the working folder is inside a repository, that repository's CLAUDE.md mixes into the input. Check with the input token count in the result JSON — it jumps by thousands of tokens when instructions get in.
- **Take the output through a schema, and check it again on the receiving side.** Even when received with `--output-format json --json-schema <스키마>`, the calling code verifies that the id is the one requested and that values are within the range/enum.
- **When calling from a systemd service, hard-code the absolute path of `claude` in the unit.** A unit does not have the login shell's PATH. The deploy script finds it with `command -v claude` and puts it in.

## Setup / values

```sh
cd ~/.cache/<앱>/claude-cwd &&
  <claude 절대 경로> -p \
    --tools "" --strict-mcp-config --disable-slash-commands --no-session-persistence \
    --setting-sources project --settings '{"disableAllHooks":true}' \
    --model <모델> --output-format json --json-schema "$schema" < prompt.txt
```

| Flag | What it turns off |
|---|---|
| `--tools ""` | All built-in tools. Classification and summarization need no tools |
| `--strict-mcp-config` | MCP servers from user and project settings (only what `--mcp-config` gives is used — none if not given) |
| `--disable-slash-commands` | Skills and commands |
| `--no-session-persistence` | Session saving (so that calls do not pile up on disk) |
| `--setting-sources project` | User settings (`~/.claude/settings.json`). The folder is empty, so there are no project settings either |
| `--settings '{"disableAllHooks":true}'` | Remaining hooks |

## Cautions / known inconsistencies

- The 3-second wait and the input token counts are the behaviour of the version at the time of observation (2026-11-11). After upgrading the CLI, run it once and look at the elapsed time and input token count again.
- For the rules on running a service itself on a server under systemd (the actual process in `ExecStart` instead of a launcher) → [deployment](../deployment/SKILL.md).

## Required project parameters

- None. The code of the job decides the calling folder, schema, and model.
