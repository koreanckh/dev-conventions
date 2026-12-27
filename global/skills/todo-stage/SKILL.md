---
name: todo-stage
description: When finishing a chunk of to-do work (PR, merge, deploy, dated check) and reporting it, when asked 「끝났어?·할 일 남았어?·배포까지 됐어?·트래킹만 하면 돼?」, or when told 「트래킹할 수 있게 남기고 정리해줘」 — judges by the to-do's stage (개발 계속·병합 대기·승인 대기·사람 몫·추적·닫기) whether to keep developing or to hand it over to tracking and wrap up, and for 병합 대기·추적·닫기 cleans up without asking
---

# Judging a to-do's stage and cleaning up

Every time work finished, the user had to say 「끝났나」 and 「정리해줘」 separately (nowhere, 2026-12-01~14).
- The question 「할 일 없어? / 배포까지 됐어? / 트래킹만 하면 돼?」 came up 9 times.
- Right after it, 「트래킹할 수 있게 남기고 정리해줘」 followed 8 times.
- The cause was that reports had no single line stating the stage.

This skill judges whether to **keep developing the to-do or hand it over to tracking and wrap up**. The result of the judgement is the stage (`stage`). State the stage in every report, and in the 병합 대기 (waiting for merge), 추적 (tracking), and 닫기 (closing) stages clean up without asking. The stage criteria are read from the 「완료 기준」 line in the project's AGENTS.md. For how to change status → [todo-workflow](../todo-workflow/SKILL.md), for handoff cleanup → [handoff](../handoff/SKILL.md), for the order of collecting and merging PRs → [merge-pr](../merge-pr/SKILL.md), for choosing the next track → [next-work](../next-work/SKILL.md).

## Principles

- **State the stage in one line in every report.** On the line right after `#NNN : 제목`, write `단계: <단계> — <한 구절>`. If pieces within one to-do (first batch, second batch, sub-tracks) are at different stages, write one line per piece. E.g. the first batch is 추적, the second batch is 개발 계속.
- **「남은 일」 lists only items inside this to-do.** Do not write work from other to-dos. Only when an item of this to-do waits for another to-do, add that as a reason, in a phrase, inside the item. The only places that show several to-dos side by side are next-work, the merge session, and reports of a `/kickoff` bundle — and even then, for each to-do write only what is inside it. This rule came from two complaints by the user (nowhere 2026-12-11 「남은 일이라고 알려주는게 지금 #171에서의 일이야?」, 2026-12-14 「다른 todo에 있는걸 같이 표시해주면 헷갈려」).
- **Judge by the actual state, not by what the documents say.** Do not trust the md even if it says 「배포됨」. Look at git, the PR, and the production tag directly.
- **Clean up without asking; ask for merges, deploys, and production writes.** Updating documents and cleaning up local artifacts this session made can be undone. Merges, deploys, and production writes get approval per the always-on rule. Removing a worktree (`git worktree remove`) brings up a permission prompt — leave it that way. Ignored files are deleted together with the worktree even without `--force`, so that prompt is the only stop (experiment 2026-12-27).

## Stages

| Stage | Condition | What to do |
|---|---|---|
| 개발 계속 (keep developing) | There is an open item that can be done now. A check whose date is past or today also counts | If it is within the approved scope, continue. If not, write the next move and ask |
| 병합 대기 (waiting for merge) | The work session finished its work and opened the PR. Merging and deploying belong to the merge session (with `merge: direct` this stage does not exist) | **Do not ask whether to merge.** Do "Cleanup — 병합 대기" below and finish |
| 승인 대기 (waiting for approval) | Only a deploy, a production write, or a person's decision (a `(결정)` item) remains, or the remaining development waits for that decision. With `merge: direct` merging also counts here | One approval question in a separate paragraph at the end — if it is a decision, attach a recommendation |
| 사람 몫 (a person's job) | Only `(사람)` items remain | One line on who has to do what. Do not ask |
| 추적 (tracking) | Every step of 「완료 기준」 is done, and the only open items are `**확인 YYYY-MM-DD**` with future dates | Do "Cleanup" below and report |
| 닫기 (closing) | No open checkboxes (the last check is done too) | Do "Closing" below and report |

## Order of judgement

1. **Read the to-do as of `docs-branch`.** After `git fetch`, `git show origin/<docs-branch>:<todo>/<NNN>-…md`. Sort the open checkboxes into five.
   - Checks whose date is past or today
   - Checks with a future date
   - `(사람)` items
   - `(결정)` items
   - Everything else
2. **Look at the actual state for each step of 「완료 기준」.**
   - PR: with `gh pr view <N> --json state,isDraft,headRefOid`, check that it is open and not a draft, and that the tip commit of the work branch is on the PR.
   - Merge: check with `git merge-base --is-ancestor <sha> origin/<base>` that the tip commit of the work branch is an ancestor of `origin/<base>`. In a repository that merges by squash, look at the PR state (`gh pr view`).
   - Push: `git log origin/<base>..<base>` must be empty.
   - Deploy and public check: use the method written in the `ops` document (production tag, public URL). If there is no method, report 「배포 확인 방법 없음」 and leave it at 승인 대기.
3. **Judge by the table.** If there are several pieces, judge each separately.

## Cleanup — 병합 대기

This is the end of the work session. The to-do is not finished, so the status stays `진행`. The merge session does the merge and the judgement after it.

1. **Check the PR body.** The merge session does not know how the work was developed. If what was not verified, or what must be done at deploy, exists only in the conversation, move it to the PR → "What to write in the PR body" in [merge-pr](../merge-pr/SKILL.md).
2. **Write `PR [#N](<url>) 병합 대기` in the to-do's status line and bring the mirror in line.** The merge session and next-work read this mark.
3. **Bring the handoff in line and remove the claim mark.** `다음 한 수` is `PR #N 병합 대기`. Do not delete a branch-unit handoff — the merge session reads it and deletes it.
4. **Delete the worktree.** Do so after checking that there are no uncommitted changes, that the branch is fully pushed, and that no ignored file needs to be kept (env files, intermediate collection results) (`git status --ignored --short`). Delete the local and remote branches after the merge.
5. Look at step 6 (scheduled jobs, processes) of "Cleanup — 추적" below.

## Cleanup — 추적

Do it without asking, and report what you did, one line each.

1. **Check the remaining check lines.** See that they are in the format `- [ ] **확인 YYYY-MM-DD** <무엇> — <방법>` and that the method (where the command or query is) and the expected value are written. If the expected value exists only in the conversation, move it into the to-do.
2. **Bring md → Issue → Project in line.** The status stays `진행` → [todo-workflow](../todo-workflow/SKILL.md).
3. **Bring the handoff in line.**
   - `handoff-unit: todo`: change `다음 한 수` in the index line to the nearest check date. Overwrite the track document with the current state, and delete it if it is no longer needed.
   - Branch unit: the handoff file is deleted at merge → [handoff — on merge](../handoff/on-merge.md).
4. **Remove this session's claim mark.** The only exception is when it was decided to wait for a date. Then attach an end time (`~`).
5. **Delete merged artifacts.** Remove the worktree and the local branch of a work branch whose merge you confirmed, with `git worktree remove` and `git branch -d`. Before deleting, check that the worktree has no uncommitted changes and that no ignored file needs to be kept (`git status --ignored --short`). For the remote branch follow the repository's convention.
6. **Check that no scheduled job this session set up and no process it started remains.** If it was decided to leave one, write that fact and when it ends in the to-do.
7. **Check once whether there was a reusable lesson** → step 3 of [handoff — on merge](../handoff/on-merge.md).
8. **Do not choose the next track here.** Add only one line at the end of the report: 「다음 할 일은 next-work로 고를 수 있다」. Once you start choosing, other to-dos get mixed into 「남은 일」.

## Closing — 닫기

Follow the Completed row of "Status transitions" in [todo-workflow](../todo-workflow/SKILL.md). Append the result of the last check to its `[x]` line in a phrase, move the file to `done/`, close the issue, and set the board to Done.

In a track-unit repository, delete the track document and the index line in the same commit as well. Then do steps 4–8 of "Cleanup" above.

## Report format

```
#NNN : 제목
단계: 추적 — 배포·공개 확인 끝, 날짜 확인 셋만 남음

남은 일 (이 to-do)
- MM/DD <무엇> — <방법이 적힌 곳>
- MM/DD <무엇> (다른 갈래 #MMM의 배포 뒤)   ← 다른 to-do는 이유로만

정리한 것
- 확인 줄 방법·기대값 · 이슈·보드 · 색인 줄 · 워크트리·로컬 브랜치 · 잡음 표시
```

For 승인 대기, instead of 「정리한 것」 put the approval question in a separate paragraph at the very end. For 병합 대기, finish without a question, with `단계: 병합 대기 — PR #N, 병합 세션 몫`. The merge session reports several to-dos at once → "Report format" in [merge-pr](../merge-pr/SKILL.md).

## Required project parameters

- `todo` — the to-do directory. The input for judging the stage.
- `issues` · `board` — the mirrors to bring in line when cleaning up.
- `handoff` · `handoff-unit` — the handoff location to bring in line when cleaning up.
- `docs-branch` — the branch to read to-dos from and push cleanup commits to (default `main`).
- `merge` — with `batch` (default) the 병합 대기 stage is used; with `direct` it is not → [merge-pr](../merge-pr/SKILL.md).
- `ops` — how to check the deploy and public availability. Not needed in a project whose 「완료 기준」 has no deploy.
- 「완료 기준」 — one line in 「이 프로젝트만의 규칙」 of AGENTS.md. The basis for judging the stage.
