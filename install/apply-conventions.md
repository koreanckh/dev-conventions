---
description: Apply the dev-conventions rules to the current project — scaffolds parameters, a verification entry point, and decision records, not rule bodies
---

# /apply-conventions $ARGUMENTS

Bring the current project (cwd) to the **v2 structure**. The rule bodies are installed in the environment (globally), so **do not copy them.** What this command creates is the **values** those rules refer to by name, and **what runs** (the verification entry point), where values alone are not enough.

**What it does not do:** modify application code · copy rule bodies · commit · overwrite existing config · create missing deploy/test files out of habit.

## Determining the source repo path (in this order)

1. The path in the argument `$ARGUMENTS`, if given.
2. The environment variable `$DEV_CONVENTIONS_DIR`.
3. The default `{{DEV_CONVENTIONS_DIR}}` (the path `bootstrap.sh` detected and put in).

If there is none or it does not exist, stop and say so. Below, `<SRC>`.

## 0. Investigate the actual state first (read before writing)

Do not fill in parameters by guessing. **Actually check** the following, leave unknown values empty, and ask.

| What to check | Where |
|---|---|
| Stack, package manager | `package.json` (`packageManager`)·`pyproject.toml`·`pubspec.yaml`·`build.gradle` |
| **Existing verification entry point** | `scripts/` (`verify-all.sh`·`check`·`dev.mjs`), scripts in `package.json`, CI workflows |
| Generated files | Migration directories (drizzle·alembic·prisma), `*.gen.*`, `.next/types` |
| Issues, board | `git remote`, `gh issue list`, `gh project list --owner <owner>` |
| **To-do numbering** | **Compare** the `번호:` and `이슈:` lines in `docs/to-do/*.md`. If they differ, it is `todo-numbering: local` |
| Handoff location and form | The actual files in `docs/handoff/`·`docs/agent/` |
| **Document branch** (`docs-branch`) | Whether the integration branch is `main` or `dev`, and whether direct pushes to main are blocked (`gh api repos/<owner>/<repo>/branches/main/protection`) |
| Operations documents | `DEPLOY.md`·`docs/ops/`·`deploy/` |
| **Whether there are screens, design decision** (`design`) | Screen code (`lib/`·`src/components/`·`app/`), the design decision in `decisions`, theme files (`theme.dart`·`tailwind.config.*`·CSS variable blocks) |
| Copies of the old rules | `docs/conventions/*.md` |

## 1. Rescue the drift before deleting copies (most important)

If there is `docs/conventions/*.md`, **do not delete it right away.** The copies contain things that project added (actual cases: a Node version pitfall, a list of commit types, a branch numbering rule, "commit only when a person asks").

```sh
# compare the copy with the original and look at "lines only in the copy"
diff <(git -C <SRC> show <복사 시점 커밋>:conventions/<이름>.md) docs/conventions/<이름>.md | grep '^>'
```

If you do not know the commit it was copied from, compare with the current `<SRC>/global/skills/<이름>/SKILL.md` and ignore differences in the source line and the "이 규칙 적용하기" section. The current skills are in English and older copies are in Korean, so then compare by meaning, not with `diff`. Move the rescued lines by their nature.

| Rescued | Where to |
|---|---|
| Values that differ per project (commit types, package manager, paths) | `AGENTS.md` parameters |
| Knowledge that matters only when executed (order of checks, environment pitfalls) | **Into the verification script** — as code, not prose |
| Rules true only in this project | `## 이 프로젝트만의 규칙` in `AGENTS.md` |
| Actual state that departs from the global rules | The decision record in step 4 |
| Rule documents this repository wrote for itself | **Do not delete them.** Leave them and point to them from AGENTS.md |

## 2. Turn `AGENTS.md` into the parameter form

Use `<SRC>/project/AGENTS.template.md` as the skeleton. **Preserve the project-specific content** (boundaries, domain explanation) of the existing `AGENTS.md` and strip only the copied common rule blocks.

- Each parameter line must **make sense read on its own** (value + a phrase). In an environment without the global install, it must be possible to act on this line alone.
- Delete lines for parameters that are not used. Do not fill in unknown values; ask.
- In a project with screens, do not delete the `design` line. If there is no design decision document, ask the user, and if nothing has been decided, write `미정` — with the line gone, the missing design does not even show up as a blank.
- Aim for ~30 lines, 100 at most.
- Keep `CLAUDE.md`·`GEMINI.md`·`.agents/rules/repository.md` as thin entry points that point to `AGENTS.md`, and do not duplicate common instructions.

## 3. Decide the verification entry point (`verify`)

**If there is already an entry point, do not create a new one.** `verify` points straight to it — the goal is not a uniform name but a single entry point (actual case: mulzipsa's `scripts/verify-all.sh`).

If there is none, create it from `<SRC>/project/check.template.sh` → `scripts/check` (+`chmod +x`) and replace the commands with the project's actual ones. Rules:

- **Define it only as far as it passes now.** Leave out checks that cannot run locally (tool not installed, dedicated env needed), but **write in the script's comments that they were left out and how to run them by hand.** A step that is silently skipped is not a safeguard.
- Leave checks that need e2e or a DB out of the default and write how to turn them on.
- If there is an environment pitfall, put it in as **the very first step** (e.g. checking the Node version — outside the range the tests do not fail, they cannot start).
- Once created, **actually run it once.** If it fails, that is a fact brought to light — fixing it is not this command's job. Raise it as a to-do, or take the failing step out and write why.

## 4. Record actual state that departs from the global rules as decisions

If the investigation turns up something different from the global defaults, `<SRC>/project/decision.template.md` → `docs/decisions/NNN-<slug>.md`.

- Common ones: `todo-numbering: local` (assigns its own numbers — existing repositories only), `docs-branch: branch` (main is protected, so documents cannot go straight in), the form of handoffs, not using worktrees.
- **Write the context as observed facts.** If you do not know why it was done that way, do not make it up; ask the user.
- Under `버린 대안`, write **why the global default is not used**. It is the only thing that later keeps an agent from "tidying it up" and reverting it.

## 5. Delete the copies and explain the old links

- `git rm` only copies of the global rules. Keep rules that originated in the project.
- **Do not fix** old paths inside past to-dos, specs, plans, and handoffs (they are records of their time). Instead, leave a table "없어진 경로 → 지금 읽을 것" in `docs/conventions/README.md`.

## 6. Keep only the project-specific harness

- `.claude/settings.json`: **only allows unique to the project** (the verification entry point, project scripts). The common deny/ask comes from the global install. Stacking a minimal deny (`Read(.env)`, etc.) for environments without the global install is allowed.
- Put `.claude/settings.local.json` in `.gitignore`.
- **Caution:** project allows are ignored until the workspace is trusted in that settings directory. A new environment needs a first interactive run.
- **Do not overwrite existing** stack config (`eslint`·`prettier`·`tsconfig`). Use `<SRC>/project/stacks/<stack>/` as initial values only when starting a new project — overwriting changes the lint rules and spreads reformatting diffs over the code.

## 7. Verify and report

1. **Actually run** `verify`.
2. Look at `git status` afterwards — verification sometimes touches tracked files (actual case: flutter rewrites `ios/Flutter/*.xcconfig`). Revert such files and write the fact in `AGENTS.md`.
3. **Do not use `git add -A`.** Toolchain artifacts and temporary files get dragged in (actual cases: `Podfile`, `scratchpad/`). Write the paths you changed one by one.
4. Report, separately: what you moved · what you left out and why · **what a person has to judge** (unknown parameters, actual state that departs from the global rules, checks left out of verify).

## Principles

- Get confirmation before overwriting existing files or running `gh`.
- **Do not commit.** The user commits after checking the scaffolding result. It is an exception to always-on's "commit without asking" — because it rewrites another repository's instruction files wholesale.
- Do not copy rule bodies into the project. That is exactly what this structure sets out to remove.
- git does not track empty directories. Do not report an item as set up if you only ran `mkdir`.
