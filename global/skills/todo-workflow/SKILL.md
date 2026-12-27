---
name: todo-workflow
description: When creating a TODO/backlog item, proposing a new one, or changing its status, when leaving something to check on a date or to watch rather than solve (관찰), or when judging whether a heavy item should be raised to a spec/plan
---

# TODO management workflow

Rules for managing to-dos/backlog with md files in the `todo` parameter directory (SSOT) + GitHub Issues (mirror) + a Projects board. **The number is the GitHub issue number itself** (3-digit zero-pad: issue `#7` → `#007`), so that one item never has two numbers.
In the same flow as the TODO work, the agent updates all three places in the order **md → Issue → Project**.
Values that differ per project (`issues`·`board`·`todo`) come from "Required project parameters" at the bottom. `docs/to-do/` in the examples below is the default value of `todo`, and `<owner/repo>` is the value of `issues`. **Write to-do titles in Korean, because reports to the user quote them, and to-do and Issue bodies in English; Korean strings quoted here (`…`, 「…」) are literals that scripts, labels, and other skills read — never translate them.** When talking to the user in Korean, use the established terms: 갈래 (track), 색인 (index), 잡음 표시 (claim mark).

## Principles

- **SSOT = the md files in the repo** (`todo` directory). GitHub Issues is only a **mirror** for kanban/Projects.
- **1 topic = 1 file = 1 issue.** Group related things together, and connect items to each other with `참고` links.
- **Number = GitHub issue number** (`todo-numbering: issue`, the default). Never assign one yourself. Create the issue first and use the number GitHub returns, zero-padded to 3 digits (issue `#7` → `#007`). Issue numbers share a sequence with PRs, so **do not predict them** — taking the last number in the `todo` directory + 1 goes wrong through a race.
- Record the number identically in the file name (`007-<주제>.md`), the document title (`# TODO #007: <제목>`), and the GitHub issue title (`[ #007 ] <제목>`). Zero-padding is for file sorting; past 1000 the digits simply grow (`1004-<주제>.md`).
- Numbers become sparse (PRs take the ones in between). Gaps are normal; do not fill empty numbers. Do not reuse the numbers of completed items either (GitHub guarantees this).
- **`todo-numbering: local` is a leftover exception for existing repositories.** Such a repository assigns its own to-do numbers, which differ from issue numbers, and the reason is in `decisions`. Connect the two numbers with the `이슈:` line in the md, and always make clear which number you mean. **Do not use `local` in new repositories** — with two numbers per item, every conversation has to ask which number is meant (settled 2026-09-19). How to take a number: [local-numbering.md](local-numbering.md).
- **Items created before 2026-08-19 may have numbers that do not match their issue numbers.** Do not renumber retroactively (file names, issue bodies, and cross-links would all break). Leave existing items as they are and align from new items onward.
- **Never report to the user with a number alone.** An answer that mentions a to-do starts with a line `#007 : <제목>` at the very top, then the body. With only a number, the reader has to open the file or issue to know what it is about. For several items, list one per line.
- **Commit md status updates directly to `docs-branch`, and do not touch the `todo` directory on a work branch** — Issue and Project already live outside the branch, so if only the md waits for a merge the three places diverge → [handoff](../handoff/SKILL.md).
- Keep **only remaining work** in the top-level `todo` directory. When completed, move the item to `done/` below it (the date goes inside the file, not in the file name).
- When unplanned follow-up work appears, record it on the spot as a new to-do (md + issue). Before creating or proposing one, first look for an existing item for the same thing (→ "Creating or proposing a new to-do" below).
- On every piece of work, keep **the md, the Issue body/labels/open state, and the Project membership/Status up to date in the same turn**. The claim mark is the only exception (→ "Linking spec/plan" below).
- Issue labels and the Project `Status` field are separate. Auto-add only puts the Issue into the Project; it does not convert `status:*` labels into `Todo / In Progress / Done`.
- Write the Issue repo and the Project owner/number/title as actual values in the `issues`·`board` parameters. Do not leave the agent to guess the Project by name.
- **Define the completion criterion (「완료 기준」) explicitly per project.** Example: treat "merged to the `dev` branch + pushed to `origin/dev`" as complete, and keep the merge to main and the production deploy separate from the to-do lifecycle. When marking complete, do not trust what the md says ("머지 대기" etc.); **verify against the actual git state** (e.g. whether `git log origin/dev..dev` is empty).

## To-do md file template

`<todo>/<NNN>-<주제>.md` (`NNN` = issue number). The skeleton below is authoritative; the real file to copy is dev-conventions `project/todo-file.template.md`. Do not keep the template file itself in the `todo` directory (the top level holds only remaining work).

```markdown
# TODO #000: <제목>    # for an observation-only to-do, `[관찰] <대상>`

- **번호:** #000 (= GitHub 이슈 번호, 3자리 zero-pad)
- **상태:** 대기 | 진행 | 완료 (YYYY-MM-DD)
- **이슈:** [<owner/repo>#N](https://github.com/<owner/repo>/issues/N) (미러 / 이 파일이 SSOT)
- **등록일:** YYYY-MM-DD
- **우선순위:** 상 | 중 | 하 (+한 줄 근거)

## 배경        # why this work came up
## 문제        # concrete scenario / reproduction
## 손봐야 할 곳  # - [ ] checkbox actions (with file paths) · things to look at on a date: - [ ] **확인 YYYY-MM-DD** <무엇> — <방법> · a person's job: (사람), the user's decision: (결정) · can finish without it: (결정 · 선택)
## 참고        # related files, links to related to-dos
```

**Head marks on `손봐야 할 곳` items** — put a mark right after the checkbox on items the agent cannot do now. `next-work` reads these marks and leaves the items out of 「지금 할 일」.
- `(사람)` — work only a person can do (login, payment, console buttons, checking on a phone).
- `(결정)` — work that cannot continue until the user decides. `- [ ] (결정) <정할 것> — 안: … · 추천: <안>(근거)`. Once decided, change it to `[x]`, append the decision and date, and add the work that decision creates as new lines. If "waiting for the user's decision" is written only as text in a sub-line, the item is counted as 「지금 할 일」 and nobody sees which line is blocked (nowhere 2026-12-18 #199).
  - **Mark a decision as `(결정 · 선택)` when the to-do can finish without it** — a decision the body lists as optional, or one on a line of work the body dropped from the cause/goal candidates. With only `(결정)`, next-work reads it as a top candidate and kickoff counts it as development work (nowhere #083 2026-12-18). `brief.py` prints optional decisions at the very end of the pending decisions, with `(선택)`.
- A decision with no to-do (a judgement left over from a closed to-do, for example) is kept as one line, `- 결정 대기: #NNN <정할 것>`, outside the table in the handoff index. Delete it once decided, and if work results, create a new to-do.

## Creating or proposing a new to-do

**First look for an existing item for the same thing.** Grep for the same problem in the `todo` directory (including `done/`) and in every open handoff (index and track documents — including items parked as pending decisions). If an open item has it, do not create a new one; attach to that item. If it is only in `done/`, do not reopen it; create a new to-do and put that number in `참고` — leave the closed item's completion record as it is. The same applies before proposing a new to-do to the user (nowhere, 2026-12-08 — something already listed in the handoff index as a pending decision was proposed as a new to-do).

Once you decide to create one, open [create.md](create.md) — it has the order draft → issue creation → number confirmation → issue update, and the `gh` commands. Never make up a number yourself.

## Status transitions (always in the order md → Issue → Project)

| Stage | md | GitHub Issue | Project Status |
|---|---|---|---|
| Registered/waiting | `상태: 대기` | label `status:대기`, open | `Todo` |
| Started | `상태: 진행` | label `status:진행`, open | `In Progress` |
| In progress | checkboxes `- [x]` + update the evidence of progress | update the Issue body to the latest md too | `In Progress` |
| PR opened | `상태: 진행 (… · PR [#N](<url>) 병합 대기)` | label `status:진행` unchanged, update the body | `In Progress` |
| Merged | change `병합 대기` to `PR [#N](<url>) 병합 MM/DD` | update the body | `In Progress` if completion criteria remain |
| Completed | all checkboxes `[x]` + `상태: 완료 (날짜)` → move the file to `done/` | update the path in the body to `done/` + `status:완료` + close | `Done` |

**`병합 대기` is not a new status but a mark inside `진행`.** Do not add labels or board columns for it. The work session puts it on and the merge session takes it off → [merge-pr](../merge-pr/SKILL.md). It means "this PR is finished and may be merged", so do not put it on a PR still being fixed. Opening a PR does not close the to-do as completed — whoever verifies the 「완료 기준」 closes it.

If you run `git mv` after editing the completion marks, only the move is staged (`R100`, doume 2026-12-03) — after `git mv`, run `git add <새 경로>`.

## Dated checks and observations (things to watch, not solve)

Logs one week after a deploy, the result of an overnight test, a change in an external notice: **things to check when the time comes are also written in one place, the to-do.** Do not keep a separate "watch list" document — writing the same thing in two places makes them diverge when only one is fixed, and finished lines pile up because there is never a time to delete them. Do not keep the date only in the handoff either (the index merely repeats the single nearest date). Why: 19 dated items were scattered over 21 in-progress to-dos in differing notations, and finding what to look at today meant reading all 21 (nowhere decision 026, 2026-12-08).

- **The format is fixed to one line.** In `손봐야 할 곳`: `- [ ] **확인 YYYY-MM-DD** <무엇> — <방법>`. The date is "the first day it can be checked" (for a period, the day after it ends; put the time in the description). If it is a person's job, put `(사람)` before the description. When done, change it to `[x]` and append the result in a phrase. Dates outside this format are not caught by the collected view below.
- **For an observation with no attached work** ("if error X happens again", watching for external API changes), create an observation-only to-do and **prefix the title with `[관찰]`** (`# TODO #182: [관찰] <대상>` → issue `[ #182 ] [관찰] <대상>`). Do not use a label — agents read the md, not the board, and the title carries through to the issue and the board card. Leave the status as `대기` (with `진행` it would appear in the start list of every session).
  - **Always attach the next check date in the format above, and write the ending condition in `배경`.** An observation without a date does not surface in any list and is forgotten. When the check date arrives, add a new line with the next check date, or close it as completed if the ending condition is met.
  - If the condition actually occurs and work results, create a new to-do and link the observation to-do in its `참고`. The `[관찰]` prefix is decided at creation and never changed.
- **Do not store the collected view; extract it.** Look at it as of `docs-branch`, regardless of what the shared clone has checked out (before pushing, use the working tree instead of `origin/main`).
  ```sh
  git fetch -q && git grep -nE '^\s*- \[ \] \*\*확인 [0-9]{4}-[0-9]{2}-[0-9]{2}\*\*' origin/main -- docs/to-do ':!docs/to-do/done' | sort -t'*' -k3
  ```

## GitHub Project connection and Status

When labels are missing, when connecting a Project for the first time, or when `gh` reports a Project permission error (`not found`·`Resource not accessible`), open [github-setup.md](github-setup.md) — it has the label set, getting permission, and the one-time Project setup.

### What the agent checks on every piece of work

- When only the status changes while the Issue stays open, as in `대기 → 진행`, explicitly change the Project `Status` to `In Progress` too. Do not assume that changing the Issue label moved the board column.
- For completing/reopening, check the result of the Project's default workflow as well.
- For CLI work that needs Project/field IDs, fill the `gh project item-edit` arguments from the queries below (for an item you just `item-add`ed, use its `id` directly as `--id` — do not look it up again with `item-list`):
  ```sh
  gh project view <project-number> --owner <project-owner> --format json
  gh project field-list <project-number> --owner <project-owner> --format json
  gh project item-list <project-number> --owner <project-owner> --format json
  gh project item-edit --id <item-id> --project-id <project-id> \
    --field-id <status-field-id> --single-select-option-id <status-option-id>
  ```
- Before finishing, verify the Issue and Project state together with `gh issue view <N> --repo <owner/repo> --json state,labels,projectItems`.

## Cautions

- If `gh project` or `--project` fails with `not found` or `Resource not accessible`, do not conclude that the project does not exist; ask a person to get the permission ([github-setup.md](github-setup.md)) and then retry. The agent does not run it on their behalf in the chat.
- If the gh token is a **fine-grained PAT for Issues/Projects only**, it cannot access the code (Contents) API. Make code changes only through the existing SSH/git path.
- If Project permissions or UI settings kept you from updating all three places, report the exact failed command/target and do not say synchronization is complete.

## Linking spec/plan (heavy to-dos)

The to-do is the SSOT for **what, why, and whether it is done**. **How to build it** (design, implementation breakdown) belongs separately to spec/plan (brainstorming→spec, writing-plans→plan; `docs/superpowers/`). The to-do is the spine; spec/plan hangs loosely, and only on heavy to-dos.

- **When to escalate:** handle trivial, mechanical, self-evident to-dos directly through the `손봐야 할 곳` checkboxes, without a spec. If there are design decisions, several approaches, cross-cutting concerns, or risk, go brainstorming → spec → plan → execution.
- **Where:** leave spec/plan in `docs/superpowers/`. Do not move them under the to-do file (this avoids conflicts with how the superpowers skills behave).
- **Link (both ways):** put the spec/plan path in the to-do's `참고` section, and a link to the corresponding to-do (`docs/to-do/007-<주제>.md`, `#007`) at the top of the spec.
- **Creation order does not matter:** you may take the to-do first and brainstorm later, or, if brainstorming splits into several pieces, register each piece as a new to-do.
- **Judge status only from the to-do, always** (spec/plan do not track status). The in-session task checklist during execution is volatile and is a separate layer from backlog to-dos.
- **Keep in-progress context in the handoff, not in the to-do.** The to-do is the stable SSOT for *what, why, and whether it is done*, so do not mix in volatile per-session state (how far it got, what was tried and failed) → [handoff](../handoff/SKILL.md). The one exception is the claim mark appended to that item in `손봐야 할 곳` while waiting for post-merge deploy/production checks (→ the claim mark in [handoff](../handoff/SKILL.md)). Because it expires by time, **do not mirror it to the Issue body** — updating the mirror every time it is put on or taken off would drag gh calls along with a single mark.
- **Development isolation:** attach worktrees not to the to-do but to the **merge unit (plan)** (an epic to-do is an umbrella; worktrees belong to the plan units under it) → "Work isolation" in [agent-workflow](../agent-workflow/SKILL.md).

## Required project parameters

- `issues` — `github:<owner>/<repo>`. Both where numbers come from and the mirror.
- `board` — `github-project:<project-owner>/<project-number>` + Project title. Pinned as a value so that the agent does not guess the Project by name.
- `todo` — the md SSOT directory (default `docs/to-do/`; completed items in `done/` below it).
- `todo-numbering` — `issue` (default) or `local`. The numbering rules above branch on this value. `local` is for existing repositories only.
- `docs-branch` — the branch to-do md files are committed to directly (default `main`) → [handoff](../handoff/SKILL.md).
- **The completion criterion (「완료 기준」)** differs per project, so write it as one line in `AGENTS.md` (e.g. "`dev` 머지 + `origin/dev` push까지").
- The skeleton file is dev-conventions `project/todo-file.template.md` (same content as the "To-do md file template" section above).
