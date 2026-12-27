---
name: handoff
description: When starting a session and choosing work to pick up or recommending what to do next, when writing a handoff document (what goes in and what stays out) or cleaning it up on merge or when a to-do closes, when a handoff has grown long and needs fixing, or when editing docs-branch documents (handoffs, to-dos, decision records) while on a work branch or while several sessions share a clone
---

# Handoff rules

Rules for letting the next hand pick work up immediately, without re-excavating context, when a task **crosses a session, agent, or PC boundary**. Use them when a session ends, when moving between home and office, or when passing work to another agent/worktree. Values that differ per project (`handoff` path, handoff unit, default branch name) come from "Required project parameters" at the bottom. `docs/handoff/` below is the default value of `handoff`. **Write handoff documents in English; Korean strings quoted here (`…`, 「…」), including the skeleton headings, are literals that scripts and other skills read — never translate them.** When talking to the user in Korean, use the established terms: 갈래 (track), 색인 (index), 잡음 표시 (claim mark).

## Principles

- **Handoff unit = merge unit = one branch = one handoff file.** The path is `<브랜치명>.md` in the `handoff` directory, with `/` in the branch name replaced by `-` (`todo/003-foo` → `docs/handoff/todo-003-foo.md`). This is the same unit worktrees attach to → "Work isolation" in [agent-workflow](../agent-workflow/SKILL.md). Repositories with no merge point may use the to-do track as the unit (`handoff-unit: todo` → [todo-unit.md](todo-unit.md)). **Only the unit changes; every other principle stays the same.**
- **Overwrite, never append.** The file only ever holds the current state. For history, use `git log -p docs/handoff/<파일>.md`. On every update, delete abandoned lines of work and stale information from the file.
- **Keep it within one screen (≈50 lines).** Compress when it goes over. A long handoff drifts into a copy of the transcript, which is the most common failure mode of this pattern.
- **Do not write what another document already holds; reference it by path.** Do not copy anything from to-dos, spec/plan, issues, or commit messages. A handoff holds **what exists only in the conversation** — why this direction, approaches already tried that failed, open questions, the next move. Do not paste file contents; point with `경로:라인`.
- **The to-do is still the SSOT for status.** Judge "is it done or not" from the `todo` directory → [todo-workflow](../todo-workflow/SKILL.md). The handoff is a volatile layer holding only "how far it got and what the next hand does".
- **Commit the handoff directly to `docs-branch` (default `main`), not to the work branch.** A handoff does not become true when the branch merges; it is **true now**. Trapped inside the branch, it is invisible to the very hands that need it (another session, PC, or agent) until they fetch that branch. One-line test: **if it is true even before the merge, it goes to `docs-branch`; if it becomes true only once that branch's code merges (README, API docs), it goes in the same commit as the code.**
- **Order, not a shared commit, is the guarantee — push the branch first, then upload the handoff.** The failure to prevent is, as ever, *a handoff that goes up without the work*. `마지막 커밋 <sha>` in the handoff header must be **an already-pushed sha**. Done in reverse, the handoff ends up pointing at a commit nobody can fetch.
- **Delete it once merged — delete it on `docs-branch`.** Do not mix the handoff deletion into the branch PR (the file was never in the branch). A surviving handoff is a ghost document.
- **When a session starts, scan every open handoff and every in-progress to-do, then read the current branch's handoff first** (in track units, start with the index `handoff.md`). Scan, as of `docs-branch`, the `갱신` and `다음 한 수` of each file in the `handoff` directory, and the titles of items in `todo` with `상태: 진행` (→ [arrive.md](arrive.md) · [next-work](../next-work/SKILL.md)). When sessions read only the current branch's file, those starting on `docs-branch` never opened the neighbouring files, and repositories piled everything into a single `main.md` (ness 2026-12-01).
- **Before recommending the next task, check whether another session already holds that track.** Sessions follow the same priorities (to-dos, index), so reaching for the same track is natural — what must be prevented is recommending without checking. "Is it editing files right now" (worktree mtime, `git status`) is not enough: a session waiting for a set time (such as measuring the first collection after a deploy) leaves no file traces (nowhere, 2026-12-08 — a measurement another session was waiting on was reported as this session's own remaining work). When finishing work and writing 「남은 일」, list only work inside that track, never another track's (→ [todo-stage](../todo-stage/SKILL.md)). What to look at: [next-work](../next-work/SKILL.md).
- **Leave a claim mark when you take a track, and remove it when you let go.** It is the fast path for the check above — with the mark there is no need to infer from commit history. The format is `잡음 MM/DD HH:MM · <세션 이름>`. A mark that waits for a set time carries an end time — `잡음 12/08 22:10 · <세션 이름> · ~12/09 03:00`. The session name is one other sessions can message; if there is none, use the first 8 characters of the session ID, and failing that the PC name. A PC name alone cannot tell your mark from others' when several sessions run on one PC.
  - Where: with `handoff-unit: todo`, that track's row in the index, at the very front of the status cell. In branch units (default), the unmerged work branch already serves as the mark (push it as soon as you create it). Only while waiting for post-merge deploy/production checks, append the mark to the end of that item in the to-do's `손봐야 할 곳`, and do not mirror it to the Issue body (→ the exception in "Linking spec/plan" of [todo-workflow](../todo-workflow/SKILL.md)).
  - Mark when you start a track or start waiting for a set time. Remove when you let go or hand off (→ [leave.md](leave.md) step 2).
  - **With an end time (`~`), the mark expires once that time passes; without one, it expires when its date is not today.** If you wait past midnight without an end time, both the mark and the commit check below (`--since=midnight`) go dark and the track looks free. A session that continues the next day marks again. Because marks expire by time, they are the exception to "do not put quickly-stale values in the index".
  - No mark does not mean the track is free. PCs that have not received this rule yet, and other agents, do not mark — then do the check above in full. Even a mark dated today may belong to a session that has already ended, so do not drop the track from the candidates; show it as 「잡음 표시됨」 and let the user choose.
- **Do not create a handoff for `docs-branch` itself (`main.md` etc.).** With no merge there is never a time to delete it, so it grows into a record store (→ "Failure mode" in [todo-unit.md](todo-unit.md)). Work done on `docs-branch` that outlives the session goes into the to-do's `손봐야 할 곳`; if that happens often in a repository, switch it to `handoff-unit: todo`.
- **Never write secrets.** This file gets committed. State only what is needed (key names, ports), never the values.

## When to write one

- When ending a session / when context is nearly exhausted
- When changing location (home ↔ office)
- When passing work to another agent or worktree
- When letting go midway after editing several files

**When not to:** do not create one for work that starts and ends in a single session. The same goes for trivial, mechanical changes (stay in lightweight mode).

### When to update

The handoff is **not the reference document for the work.** The baseline for what to do and how far it got is the to-do and the code/commits; logging every step makes it drift into a copy of the transcript. Conversely, relying on "once at the end" leaves nothing in the cases where **you cannot choose when to let go** — context exhaustion, a crash — which are exactly the cases that need a handoff most.

So update timing is decided not by time but by **how fast the information disappears**.

| Section | When to write | Why |
| --- | --- | --- |
| `지금 상태` · `검증 상태` · `다음 한 수` · header (branch/sha) | Once, when leaving | Recoverable any time via `git status`/`git log`/re-running tests. Written early, it only goes stale |
| `이미 해봤고 안 된 것` · `대화에서만 나온 결정` | The moment it happens | It exists only in the conversation. If the session dies it is lost for good, and it is the real, greatest value of this document |

There are four triggers.

1. The moment an approach is **confirmed as failed** → add one line to `이미 해봤고 안 된 것`.
2. The moment you **make a decision** that changes direction → add one line to `대화에서만 나온 결정`.
3. When context is nearly exhausted → full update **before** you lose the ability to write it.
4. Session end, change of location, handoff → full update + commit/push (→ [leave.md](leave.md)).

1 and 2 are one-line additions: they cost nothing, and a miss cannot be recovered. 3 and 4 are when you rewrite the whole file; cut the abandoned lines of work out of the file then and bring it back within one screen.

## Which file to open

Each situation has its own procedure file. Open only the one that applies now.

| Situation | File |
| --- | --- |
| Ending a session, changing location, or passing work to another agent — push the work and upload the handoff | [leave.md](leave.md) |
| Picking up a branch handed to you — read the handoff and re-check the baseline | [arrive.md](arrive.md) |
| The branch was merged — delete the handoff, ask once about lessons, move leftovers into to-dos | [on-merge.md](on-merge.md) |
| Writing or updating a handoff — skeleton and completion conditions | [template.md](template.md) |
| Before reading or writing a handoff in a `handoff-unit: todo` repository — index and track document formats, when to delete, failure mode | [todo-unit.md](todo-unit.md) |
| Editing `docs-branch` documents while on a work branch/worktree, while a long run is reading the working tree, or while several sessions share a clone — which checkout to edit in | [docs-branch-edit.md](docs-branch-edit.md) |

## Committing `docs-branch` documents

If you are on a work branch/worktree, a long run is reading the working tree, or several sessions share the clone, open [docs-branch-edit.md](docs-branch-edit.md) first — it says which checkout to edit in. The two rules below apply to every `docs-branch` commit.

- **Check the branch and the staging area right before committing.** Stop if `git branch --show-current` and `git diff --cached --name-status` differ from what you expect (the branch name; only files you edited). Use `--name-status`, because for a rename `--name-only` shows only the new path. Committing with explicit paths (`git commit -- <경로>`) keeps other changes already in the index out.
- **Edit and commit only after confirming that `pull` succeeded.** If `git pull --rebase && <편집>` is followed on the next line by `git add … && git commit`, a failed pull skips only the edit while the commit and push still run — a "to-do update" commit went out without the to-do (money-fab, 2026-10-29). Chain it all together or use `set -e`, and after committing check with `git show --stat HEAD` that the intended files are in. If pull fails with `There is no tracking information for the current branch`, the checkout is not on the branch you expected (ness, 2026-11-19).

## Cautions

- **`wip:` commits do not bypass the pre-commit hook either.** The ban on `--no-verify` stands. lint-staged usually passes even half-written code; if it cannot pass, the code is actually broken, so clean it up and commit. If you are truly stuck, write that fact itself into the handoff's `이미 해봤고 안 된 것`.
- **A handoff visible in the branch diff was uploaded to the wrong place.** Usually it is a habitual `git add` in the worktree. Remove it from the branch and upload it to `docs-branch` again.
- **The handoff is not the status SSOT.** Judge completion only from the to-do. Even if the handoff says "완료", do not use it as evidence.
- **A file left after the merge is a ghost.** Keep in the `handoff` directory **only files that pair 1:1 with a branch** (no templates, no README — unpaired files make this check meaningless). Now and then compare `ls <handoff>/` with `git branch -a` to make sure no dead branch's handoff remains. In track units the pair is not a branch but an **open to-do** (the index `handoff.md` is the only exception) — a track document whose number is in `done/` is a ghost.
- **Do not pile up timestamped files.** The moment the next hand has to work out "which one is latest", the handoff has lost its purpose.

## Required project parameters

- `docs-branch` — the branch handoffs are committed to directly (default `main`). For projects whose integration branch is `dev`, use `dev`. Only repositories where main is protected against direct push declare `docs-branch: branch` and record the reason in `decisions` — only then does the handoff ride on the work branch, the old way.
- `handoff` — the handoff document directory (default `docs/handoff/`). Read every `docs/handoff/<브랜치명>.md` in this document as this parameter + `<브랜치명>.md`.
- `handoff-unit` — the handoff unit. `branch` (default, may be omitted): one per branch, deleted on merge. `todo`: index `handoff.md` + `handoff-<todo번호>.md`, deleted when the to-do closes (→ [todo-unit.md](todo-unit.md)). For `todo`, record the reason in `decisions`.
- `todo` — the status SSOT path. Judge "is it done or not" here, not in the handoff.
- `verify` — the command to write on the `검증 상태` line and to re-run on arrival.
- git does not track empty directories. The `handoff` directory appears when the first document is written, so there is no reason to create it in advance.
- The skeleton file is dev-conventions `project/handoff.template.md` (same content as [template.md](template.md) — when you change one, change the other).
