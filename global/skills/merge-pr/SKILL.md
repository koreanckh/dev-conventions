---
name: merge-pr
description: When collecting the PRs work sessions opened and merging, pushing, and deploying them, when asked 「병합 세션이야·병합해줘·같이 병합할 거 추천해줘·PR 모아서 병합·올라온 PR 뭐 있어」, when reverting a merged PR, or when finishing work and opening a PR (what to write in the body and how to end there) — shows open PRs and their linked to-dos in a table, combines and checks locally only what the user chose, pushes to the default branch only once, and then judges the stage of each to-do
---

# Merging in batches

Separate the sessions that develop from the session that merges. A work session goes only as far as the PR; the merge session combines several PRs locally, checks them, pushes to the default branch **once**, and handles the deploy as well.

Why separate them (nowhere, 2026-12-01~16):
- Several sessions merged separately each time they finished, so the main build ran 134 times in 16 days, up to 18 times on a busy day. It used 77% of GitHub's free minutes for private repositories in half a month.
- When merges overlap, the earlier build is cancelled, and checks passed per PR do not guarantee the combined state.

In projects where the `merge` parameter is `direct`, the work session gets approval and merges right away. Even then, use steps 3–8 of "Merge order" below as they are.

## Principles

- **A work session does not ask whether to merge.** It opens the PR, reports `단계: 병합 대기`, cleans up, and ends → [todo-stage](../todo-stage/SKILL.md). The exceptions are an urgent fix that stops a production outage, and when the user told that session to merge as well. Exceptions also follow the order in this document.
- **Code reaches the default branch only through a PR.** Push even a small fix directly and the build runs one more time and the result the merge session has combined goes stale. Documents go directly to `docs-branch` as now.
- **One merge session at a time.** If the remote has a `merge/*` branch, another merge session is running. Stop and ask the user.
- **The user chooses what to merge.** 「병합해줘」 means start the merge session, not approval of the recommended batch. Do not combine anything before showing the list and getting an answer (user complaint 2026-12-16 — they wanted to see what was up and which to-do it belonged to before choosing, but it went straight to merging).
- **You ask three times** — when choosing the PRs to merge, before pushing to the default branch, and before deploying to production. An earlier answer does not stand in for a later approval. Do not ask about combining the chosen PRs locally and checking them.
- **The merge session does not know how the work was developed.** Treat what is not in the PR body or the to-do as absent, and do not fill it in by guessing.

## Work session — what to write in the PR body

The merge session must be able to merge and deploy from this alone. Do not leave an empty section blank; write 「없음」.

```markdown
to-do #NNN

## 무엇을 · 왜
## 확인한 것        <!-- commands run and their results -->
## 확인하지 못한 것
## 병합·배포 때 할 일  <!-- DB changes · environment variables/Secrets · order · PRs that must be merged first -->
## 되돌릴 때        <!-- is reverting this PR alone enough -->
```

- Write `PR [#N](<url>) 병합 대기` in the to-do's status line → [todo-workflow](../todo-workflow/SKILL.md). **This mark means "this PR is finished".** If you are still fixing it, do not write it, or keep the PR as a draft.
- For follow-up work that relies on an unmerged PR, ask for that PR to be merged first. If it is urgent, branch from the earlier branch and write 「먼저 병합돼야 하는 PR #N」 under 「병합·배포 때 할 일」 in the body.

## Merge order

1. **Collect.** Match open PRs with `병합 대기` to-dos.
   ```sh
   git fetch -q --prune && git ls-remote --heads origin 'merge/*'   # stop if there is output
   gh pr list --state open --json number,title,headRefName,isDraft,updatedAt,files,body
   ```
   - For each PR look for the to-do from both sides. Look at the numbers in the PR body and branch name, and on the document side use `git grep -nE '(pull/|#)<N>([^0-9]|$)' origin/<docs-branch> -- <todo> <handoff>`. It is common for only one side to have it, or for it to be written only as `#N` without a link, as with a held PR. If neither side has it, write 「연결 없음」.
   - A PR marked in the documents as `보류` or 「병합하지 않는다」 is not a merge target even if it is open. A PR without the `병합 대기` mark is one you cannot tell is finished. Neither goes into the recommendation, but **both are shown in the list.**
   - Conversely, also report to-dos that are `병합 대기` but have no open PR.
2. **Show the list, recommend one batch, and stop until the user chooses.** The format of the table and the selection window is in "PR list and selection window" below. Before getting an answer, create neither a worktree nor a `merge/*` branch. Ask even if there is only one candidate. If the initial request contained PR numbers, that is the choice, so just show the table and continue.
   - Recommend 2–3. Bundle more and it is hard to find the cause when it breaks.
   - A PR with a DB structure change or a change that is hard to revert is merged on its own, never in a batch with other PRs.
   - Put in urgent ones, and those other PRs are waiting for, first.
   - Check for conflicts before combining: `git merge-tree --write-tree origin/<base> origin/<브랜치>` (does not touch the working tree). Run it between candidates too, with the two branches.
   - What the user chose takes precedence over the recommendation. If it involves a held PR, one without the mark, a DB change, or a PR that must be merged first, say so in one line. If the PR that must be merged first is missing, ask whether to include it.
3. **Combine only the chosen PRs in a separate worktree.** Do not include a PR that was not chosen, even if it looks good to include.
   ```sh
   B=merge/$(date +%Y%m%d-%H%M)
   git worktree add --no-track -b "$B" <경로> origin/<base>
   # in that worktree, for each PR
   git merge --no-ff -m "Merge pull request #<N> from <브랜치>" -m "<PR 제목>" origin/<브랜치>
   git push -u origin "$B"
   ```
   - **Leave a merge commit per PR.** Only then can a single one be reverted, and GitHub changes that PR to merged. Combine by squash or rebase and the PR stays open.
   - If resolving a conflict requires understanding the intent, leave that PR out and write in a PR comment what it collided with. Do not resolve it by guessing.
4. **Check the combined result.** Run `merge-verify` if there is one, otherwise `verify`. If it fails, take PRs out one at a time to find the cause and redo it with the rest. The merge session does not fix someone else's PR.
5. **Get approval and push once.** When asking, show the PRs that went in, together with those that were chosen but left out and why. Push the commit you checked as it is: `git push origin <sha>:<base>`.
   - If it is rejected, the default branch has moved ahead. Neither rebase nor force — a rebase flattens the merge commits. Redo step 3 from the latest default branch. If only documents changed in the meantime you need not run the checks again; if code changed, run them again.
6. **Confirm the merge and the build.** For each PR check that `gh pr view <N> --json state` is `MERGED`, and that the build of the pushed commit succeeded.
7. **Get approval and deploy** (`ops` · → [deployment](../deployment/SKILL.md)). When asking, show not only this batch but **everything that has accumulated since the last deploy**, and each PR's 「병합·배포 때 할 일」.
8. **Judge the stage of each to-do and clean up** → [todo-stage](../todo-stage/SKILL.md). Change the `병합 대기` mark to `PR #N 병합 MM/DD` and bring the handoff in line. If the status line has `묶음 #NNN` (the `/kickoff` bundle mark) and this PR is the bundle PR, remove that mark too — keep it if the first line of the PR body is 「DB 변경, 묶음 PR보다 먼저」 → [handoff — on merge](../handoff/on-merge.md). Delete the `merge/*` branch both locally and on the remote — if it remains, the next merge session stops.

## PR list and selection window

In step 2 write the table first, then open the selection window. Put **every open PR** in the table. Leave some out and the user cannot choose them.

```
열린 PR N개

| PR | to-do | 수정 내용 | 상태 | 병합·배포 때 |
|---|---|---|---|---|
| #N1 | #NNN : 제목 | 한 줄 | 병합 대기 · 12/14부터 | web 배포 |
| #N2 | #MMM : 제목 | 한 줄 | 병합 대기 | DB 변경 — 혼자 병합 |
| #N3 | #MMM : 제목 | 한 줄 | 표시 없음 — 끝났는지 모름 | 없음 |
| #N4 | #KKK : 제목 | 한 줄 | 보류 — <문서에 적힌 이유> | — |

추천: #N1 — <왜 이것을 먼저, 왜 같이>
충돌: 없음 (또는 #N1과 #N3이 <파일>에서 부딪힌다)
```

**Selection window** — if you can open a multi-select window (`AskUserQuestion` in Claude Code, `multiSelect: true`), ask with it. The table above may not be visible while the window is open, so write it so that **the user can choose from the description alone**.

```
어떤 PR을 병합할까요?
[ ] #N1 · to-do #NNN <제목> (추천)
    <수정 내용 1~2문장> · <배포할 것> · <걸리는 것>
[ ] #N2 · to-do #MMM <제목>
    ...
```

- The description goes in the order **what changed → what to deploy → what is in the way** (conflicts, DB changes, PRs that must be merged first). For what changed, look at 「무엇을 · 왜」 in the PR body and the changed files, and write what becomes different and how. Do not copy the PR title. E.g. `평면도의 배치 동을 Haiku 대신 Opus로 읽고, 세 자리가 안 되는 번호는 비운다(23장 중 9장이 틀렸다) · server 배포 · 충돌 없음`.
- Put the recommended PRs first and attach `(추천)`.
- Include only PRs that are `병합 대기`. Keep held PRs and those without the mark in the table only, and write in the question that to choose one the user should type its number in the free input (Other).
- One question holds 2–4 options. If there is one candidate or five or more, put at most 3 PRs in each question and add `고르지 않음`. This lets the window open with a single candidate, and lets one of the split questions be left empty.
- If the window was closed or nothing was chosen, do not merge.
- In environments without such a window (Codex, Gemini, etc.), write 「어떤 PR을 병합할까요? 「추천대로」 또는 번호로 알려 주세요.」 below the table and stop.

## Report format

This session handles several to-dos. Write the result of the batch first, then the stage of each to-do, one line each.

```
묶음: PR #N1 · #N2 — push <sha7> · 빌드 성공 · 배포 <태그>
뺀 PR: #N3 — <이유>

#NNN : 제목 — 단계: 추적 · 다음 확인 MM/DD
#MMM : 제목 — 단계: 닫기
```

## Reverting

- A single PR: `git revert -m 1 <그 PR의 병합 커밋>`. This too is a code push, so go through steps 3–7 as they are. If production is broken, **deploying the last good tag** is faster than merging a revert.
- **Merging a reverted PR again does not bring the change back.** git sees those commits as already merged. Revert the revert commit first, then put the fix on top.

## Cautions

- If CI runs the same checks again after the push and the minutes are a waste, you can attach a record (a commit status) to the commit that passed the local checks and have CI skip only when the record exists (nowhere decision 037). Without the record, let it check everything. Do not remove the CI checks by trusting local runs alone.
- An old PR drifts away from the default branch. When recommending a batch, raise PRs that have waited more than two days first.
- Some gh versions fail on `gh pr edit` with `Projects (classic) is being deprecated` even without `--project` (gh 2.45.0, Ubuntu package — nowhere, 2026-12-14). Edit the PR body with `gh api -X PATCH repos/<owner>/<repo>/pulls/<N> -F body=@<파일>`. `gh issue edit` works.

## Required project parameters

- `merge` — with `batch` (default · may be omitted), a work session goes only as far as the PR and the merge session merges. With `direct`, the work session gets approval and merges (repositories that do not use PRs or where one person runs a single track).
- `merge-verify` — the command to run on the combined result before pushing. If there is none, `verify`.
- `docs-branch` · `ops` · `todo` · `handoff` — where documents go and how to deploy.
- 「완료 기준」 (「이 프로젝트만의 규칙」 in AGENTS.md) — read from here the target branch (`<base>`) and whether it includes the deploy.
