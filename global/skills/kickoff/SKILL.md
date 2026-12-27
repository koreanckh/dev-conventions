---
name: kickoff
description: Only when the user calls `/kickoff` with a to-do number to bundle to-dos that are better done together and plan and execute them — lets the user choose the bundle, writes the plan as a file, judges sequential or parallel and executes, then verifies and reviews the combined result and takes it as far as the PR. Never open it on your own during other work
argument-hint: "#NNN"
disable-model-invocation: true
---

# Bundling to-dos and starting them

Doing to-dos one at a time in order means opening to-dos that touch the same files or the same design separately, and tearing up later what was decided earlier. In this procedure, when a to-do is taken, the main session becomes the PM and (1) bundles the to-dos that are better done together, (2) writes the plan as a file and decides whether to go sequentially or split in parallel, and (3) verifies and reviews the combined result and takes it as far as the PR (first version 2026-12-18 — to be adjusted after trials).

In this document **bundled to-dos** means all of them including the lead (the number given to `/kickoff`), and **added to-dos** means all except the lead.

Paths and commands are read from the `todo`·`handoff`·`handoff-unit`·`docs-branch`·`verify`·`verify-quick`·`merge`·`decisions`·`worktree` parameters.

## Principles

- **It runs only when the user calls it.** Calling `/kickoff` is the approval for the procedures in this document — the plan file, work branch and worktree, worker subagents, reviewers. The lightweight default and "do not be the first to propose parallel work" (→ [agent-workflow](../agent-workflow/SKILL.md)) stay as they are; the heavy procedure is used only for work that came in through this command. Do not suggest this procedure during other work — the only pointer is the one line `같이 볼 것` in [next-work](../next-work/SKILL.md).
- **The reason to bundle is accuracy.** For this user accuracy comes before speed (2026-11-06, reconfirmed 2026-12-18). Bundling designs the same place once and reduces tearing it up again. Parallelism is a bonus used only when it does not cut into that gain — running several of the same model does not make the result more accurate, and context drops out at the boundaries you split along.
- **The PM is the main session.** The main session does the bundling, planning, sequential/parallel judgement, integration, and fixing of review points, because it has to be the side that exchanges decisions with the user and holds the whole context. A subagent returns only a summary, so do not make it the PM. Workers do only their share of the plan, and reviewers look without knowing how it was written.
- **The plan is a file.** The only criteria handed to workers and reviewers are the plan file and the to-dos. Write decisions that exist only in the conversation into the plan first — given only in a prompt, the receiver knows them and the others do not.
- **You ask twice** — when choosing the bundle and when getting the plan approved. Writing a separate spec adds spec approval, `merge: direct` adds merge approval, and if the lead's development waits for an unresolved decision, that decision (step 1) is added, one each. Everything else — execution, verification, review, PR — goes ahead without asking. If you have to depart far from the approved plan (the bundle, the contract, or the completion conditions change, or you switch sequential↔parallel), stop and ask again.
- **When in doubt, sequential.** If even one of the parallel conditions below is doubtful, the main session does it in order. The gain from designing together is the same when sequential.

## Order

### 1. Take it

- Read `#NNN` from `origin/<docs-branch>`. If there is no number, ask.
- **If the status line has `묶음 #…`, the bundle has already started — go to "Resuming" in [resume.md](resume.md).** The same applies if it was called with the number of an added to-do.
- Check whether it belongs to another session — the signals of `python3 <next-work skill 폴더>/brief.py` (claims, branches, worktrees, including those bundled by `묶음 #`) and the session list of the same PC (→ [next-work](../next-work/SKILL.md)). If another session holds it, stop and say so.
- For a to-do that already has a PR (`병합 대기`), leave out the items in that PR and handle only the remaining ones.
- **Before taking it, count the lead's development items.** The claim, the branch, and the plan skeleton are traces that would have to be undone. This check only reads the to-do document and takes a few minutes, so taking it afterwards leaves almost the same window for overlapping with another session.
  - Development items are the open checkboxes minus these: those waiting for a check date · `(사람)` · unresolved `(결정)`·`(결정 · 선택)` · those the body marks as 「선택」 or 「범위 밖」 or that were dropped from the cause/goal candidates · procedural items such as review, PR, merge, and deploy (steps 8·9 do those).
  - **If the count is 0, stop without taking it.** Commit nothing and say, for example, 「개발할 항목 없음 — 남은 것: 12/31 확인 · 선택 결정 둘」.
  - If development only appears once a decision is made, ask that decision alone first (what to decide · the options · the recommendation and its grounds). When you get the answer, write the decision in the to-do and count again with the development items it created. If it is an optional decision, also write 「정하지 않아도 이 to-do는 끝난다」.
  - Trial nowhere #083 (2026-12-18): an observation to-do waiting for a 12/31 verdict was taken. The only development came from two decisions the body listed as optional, and after the plan had been written the user asked 「이게 #083이랑 관련 있는 내용 맞아?」, so it was abandoned and undone.
- **If the to-do already has a work branch, continue on that branch.** This applies when an unmerged branch has commits and the session that created it is not running now (check the session list of the same PC · claim marks · the handoff's `갱신`).
  - Do not create a new one or rename it — the code already written stays on the old branch and the branches diverge. Do not treat that branch's signals as another session's. If there is a handoff, read it and take over.
  - **If a plan already exists (`참고`), do not write a new one.** Add only the head lines of the skeleton in step 4 (`to-do:` · `승인:` · `이어 가기:` · `실행:`) at the very top of that plan and commit to that branch. If work has already been going on under that plan, write 「기존 계획」 in `승인:`.
  - In "take it right away" below, skip creating the branch and creating the skeleton. Do the `묶음 #NNN` in the status line, `참고`, and the claim as usual.
  - In the first trial (pagu #003, 2026-12-18) there was no rule for this case, and a new plan skeleton was created on main although a plan already existed.
- **If it is free, take it right away.** Even while you search for candidates and wait for the user's answer, another session can choose the same to-do.
  - Change it to `진행` and write `묶음 #NNN` in the status line — `- **상태:** 진행 (묶음 #NNN · MM/DD 착수)`. **Bring md → Issue → Project in line in the same turn** (→ [todo-workflow](../todo-workflow/SKILL.md)). In trial nowhere #083 only the md was changed and the Issue body was missed.
  - Create the work branch `todo/NNN-<slug>` from `origin/<base>` as a worktree (→ "Work isolation" in [agent-workflow](../agent-workflow/SKILL.md)). With `worktree: never`, handle the branch without a worktree, as the `decisions` record with the reason says.
  - **Commit and push the plan skeleton right away** — in `docs/superpowers/plans/YYYY-MM-DD-<slug>.md`, only the head lines of the skeleton in step 4 (previous status in `to-do:` · `브랜치:` · `승인: 아직` · `이어 가기:`) and 「작성 중」. `brief.py` treats a branch without commits as merged and gives no signal.
  - Put the plan path and the branch in the lead to-do's `참고` (on `docs-branch`).
  - With `handoff-unit: todo`, add a line to the index, put on the claim mark, and push to `docs-branch` (→ [handoff](../handoff/SKILL.md)).

### 2. Look for candidates to bundle

Look among open to-dos (excluding `done/`).

```sh
git fetch -q
git grep -n -iE '<경로|모듈|용어>' origin/<docs-branch> -- <todo> ':!<todo>/done'
```

- The search terms are the paths in the `손봐야 할 곳`·`참고` of the to-do taken, the code paths that work will actually change (decide by reading the code), and the key terms. Also look at to-dos whose `참고` links to the one taken, and those it links to.
- For the to-dos found, read `배경` and the open items. Do not bundle just because a file name matches.

**Candidates are items to develop.** Do not bundle procedural items such as review, PR, merge, or deploy. Steps 8·9 of this bundle do that kind of work. If this bundle's review will cover something, such as the review of another to-do on the same branch, write it as review scope in the plan's 「통합 순서와 검증」. If there are no candidates to develop, do not ask in step 3. In the first trial (pagu #003, 2026-12-18), 「#002 두 커밋 리뷰」 and 「#004 PR·병합」 were offered as bundle candidates and the user closed the window.

**Bundle** — if any one of these holds:
- They change the same file or module. Done separately, the same place is opened twice and the changes collide.
- The design of one determines the other (the same schema, API, screen, or concept).
- One is a prerequisite of the other, or the later one would tear up what the earlier one did.

**Do not bundle:**
- What another session holds.
- Items already in an unmerged PR. The remaining items of the same to-do are candidates (the same criterion as for the lead in step 1).
- Things that share only an area and do not affect each other — the PR gets bigger with no gain in accuracy.
- Items waiting for a check date, and unresolved `(결정)` items. You can leave out just those items and bundle the rest. If the decision is needed for the bundle's design, ask it together in step 3 with a recommendation.
- A size a reviewer cannot look at in one go. The initial criterion is 2–4 to-dos and a dozen or so open items in total.

You may bundle **only some items** of another to-do. Write in the plan which ones. **Refer to items by the first few words of the checkbox text, not by position** — `항목 「배치 동 읽기」·「번호 비우기」`. Checkboxes have no numbers, so ways of counting diverge, and positions shift when items are added. Even when DB structure changes and changes that are hard to revert are bundled and designed together, submit their PR separately and first (step 7) — the merge session merges such PRs alone (→ [merge-pr](../merge-pr/SKILL.md)).

### 3. Let the user choose the bundle — question 1

Write the table and ask with a multi-select window (`AskUserQuestion` in Claude Code, `multiSelect: true`). The to-do taken is already decided, so do not put it in the window. The table may not be visible while the window is open, so for each option write **the items to add · the reason to bundle** in one or two sentences.

```
잡은 것: #NNN : 제목

| to-do | 넣을 항목 | 묶는 이유 |
|---|---|---|
| #MMM : 제목 | 전부 | <같이 고칠 파일 · 같이 정할 설계> |
| #KKK : 제목 | 항목 「…」·「…」 | <…> |

검토했지만 뺀 것: #JJJ : 제목 — <이유>
```

- One question holds 2–4 options. If there is one candidate or five or more, put at most 3 to-dos in each question and add `고르지 않음`.
- In environments without such a window (Codex, Gemini), write 「어떤 to-do를 같이 묶을까요? 「추천대로」 또는 번호로 알려 주세요.」 below the table and stop.
- If there are no candidates, do not ask. Write 「묶을 것 없음 — 뺀 것: #NNN — <이유>」 **in the answer** and go to step 4. Kept only in the plan file, the user does not know why a to-do that next-work had just shown under `같이 볼 것` was left out (trial nowhere #083).
- If only `고르지 않음` was chosen, go to step 4 with the lead alone. If the window was closed without an answer, stop and ask — the user may want to quit (→ "Stopping" in [resume.md](resume.md)).
- **Look again right before taking them.** Another session may have taken a candidate while the window was open. Run `brief.py` again, and if a chosen to-do gained a signal or its status line changed, leave it out and say so.
- **Take the chosen ones right away.**
  - As in step 1, change them to `진행` and write `묶음 #NNN` (the lead's number) in the status line. In the plan's `to-do:` line write the previous status (대기·진행) — it is the value to restore when removing or stopping. The branch name carries only the lead's number, so `brief.py` uses the `묶음` mark to show the lead branch's signals on the added to-dos as well.
  - Put the plan path and the branch in the `참고` of each added to-do (on `docs-branch`). The skeleton was pushed in step 1, so it is a file others can fetch.
  - With `handoff-unit: todo`, give each added to-do its index line and put a claim mark on each line. Keep one track document, under the lead's number (`handoff-NNN.md`), and point the index lines of the added to-dos to it. If the lead closes first, move the track document to the number of a remaining to-do (→ [track units](../handoff/todo-unit.md)).

### 4. Write the plan

Fill in the skeleton from step 1. The plan describes the code this branch produces, so keep it on the work branch (→ "Linking spec/plan" in [todo-workflow](../todo-workflow/SKILL.md)). Write the content in English; the head lines and headings are literals.

```markdown
# <묶음 이름> 계획

- to-do: #NNN(대표 · 전 대기) · #MMM(전 진행) · #KKK(항목 「…」·「…」 · 전 대기)
- 브랜치: todo/NNN-<slug>
- 승인: 아직 | MM/DD
- 이어 가기: `/kickoff #NNN` — Claude Code에서 이 절차는 이 명령으로만 열린다
- 실행: 순차 | 병렬 — <5번 조건 중 무엇 때문인지>

## 완료 조건      <!-- per to-do, the items this bundle closes · check commands -->
## 설계 결정      <!-- what was decided and why. What is undecided goes under "미정:" (if none, "미정: 없음") -->
## 계약           <!-- APIs, schemas, types, file formats shared between tasks, in the shape of code. Required when parallel -->
## 작업
### T1 <이름>
- 고칠 파일: …
- 먼저 끝나야 하는 것: 없음 | T?
- 완료 확인: <명령 · 기대 결과>
## 통합 순서와 검증   <!-- order of combining · what to run afterwards · PRs to submit separately (DB changes, etc.) and their order -->
## 위험             <!-- where it can break · how to revert -->
```

- Write the files each task changes. The parallel judgement is decided from this list.
- Write contracts in the shape of actual code (type definitions, paths, JSON shape, status codes). Do not leave it at words like "align the API".
- **If the design is large enough to need a separate spec, write the spec before the plan.** Have the spec reviewed by `spec-reviewer` and approved by the user before writing the plan (→ the design review in "Propose an independent review at set moments" of [agent-workflow](../agent-workflow/SKILL.md)). The plan then points to the spec and transcribes it into steps.

### 5. Decide sequential or parallel

**Parallel only if all four hold:**
1. There are two or more groups of tasks whose files to change do not overlap.
2. The contract between them is fixed in the plan in the shape of code.
3. Each group is large enough to be a logic change across several files. If it is small, the cost of a worker rereading the plan and the code is greater.
4. Each group has a check command that can be run in its own worktree.

If any one fails, go sequentially. Bundles that include DB structure changes or changes that are hard to revert, and projects with `worktree: never`, are sequential too — if such a change becomes the base commit of all workers, it can no longer be split off into its own PR. If you decided on parallel, open [parallel.md](parallel.md) — it has the contract commit, worker worktrees, what to hand to workers, and how to combine.

### 6. Run the plan review and get approval — question 2

- **Run the plan review if the work is parallel or the plan contains a new design.** A new design is one that decides an external contract such as a schema, migration, or API, or data, security, or an external source. Do not run it for a plan that merely transcribes a reviewed spec. With parallel work a design defect is replicated by the number of workers, so do not skip it.
- The reviewer is `spec-reviewer`. Hand over only the plan, the criteria (the bundled to-dos and related `decisions`), and the paths of the code and documents the plan touches. For how to hand over, see "When running a review" in [agent-workflow](../agent-workflow/SKILL.md). The reviewer cannot run git and reads by path, so **which checkout the path belongs to** matters.
  - Give the plan and code as absolute paths in the work branch worktree. Otherwise it reads old files in the original clone.
  - The latest to-dos and `decisions` exist only on `docs-branch`. The worktree copy is as it was when the branch was created. After `git fetch`, extract them with `git show origin/<docs-branch>:<경로> > <임시 경로>/<파일 이름>` and give that path.
- Check the points against the code before adopting them. Attach what you adopted and what you did not (with the reason) to the approval question.
- In the message asking for approval, write the bundle · completion conditions · design decisions and what is undecided · sequential/parallel and the grounds · what it costs (number of workers · remaining reviews) · the review result · the plan path. The question is one paragraph at the very end.
- **Ask design decisions the user has to make one by one** — what to decide · the options · the recommendation and its grounds. Do not bury them in a single 「계획 승인」. Even if the plan contains a recommendation, it is `미정:` until the user decides.
- When continuing with an existing plan (step 1), ask for approval only if the bundle grew or you changed the plan. Switching to parallel is also a change to the plan. Otherwise just run the review and go to step 7.
- Once approved, change the plan's `승인:` to the date and commit and push. A session that takes over learns from this line whether it was approved.

### 7. Execute

- **Sequential:** the main session works in the work branch worktree in the plan's task order. For each task, run the completion check and commit.
- **Parallel:** in the order of [parallel.md](parallel.md).
- **DB structure changes and changes that are hard to revert:**
  - Only **changes that do not break while running alongside the old code** (such as adding a column or table) can be submitted separately and first. Do not submit a change that breaks the old code separately; put it in the bundle PR. That bundle PR is merged alone, with the DB change and the order written under 「병합·배포 때 할 일」 in its body.
  - When submitting separately, commit that change first of all on the work branch. At that commit run `verify` and a diff review (the same way as step 8), then push it as `todo/NNN-<slug>-db` and open PR #D: `git push origin <그 커밋>:refs/heads/todo/NNN-<slug>-db`.
  - The first line of #D's body is `to-do #NNN — DB 변경, 묶음 PR보다 먼저`. With `merge: batch`, put `PR [#D](<url>) 병합 대기 — DB 먼저` in the status line of the to-do that contains the DB item. Development continues — `brief.py` keeps that to-do in the waiting-for-merge section and attaches the lead branch's signals.
  - Under 「병합·배포 때 할 일」 in the bundle PR's body, write 「먼저 병합돼야 하는 PR #D」 (→ [merge-pr](../merge-pr/SKILL.md)).
- If something not in the plan comes up, go ahead with implementation details and add one line to the plan. If the contract, the bundle, or the completion conditions change, stop and ask.
- Write approaches confirmed as failed, and decisions that exist only in the conversation, into the handoff at that moment (→ [handoff](../handoff/SKILL.md)). If it does not finish in one session, hand over as in "Leaving" of [resume.md](resume.md).

### 8. Verify and review the combined result

- Run `verify` on the work branch. Do not substitute the `verify-quick` runs done per task.
- **Run a diff review if code logic changed.** The reviewer is `reviewer`. Do not run it per worker; run it once on the combined diff — problems created at the boundaries you split along are visible only in the combined diff.
  - Save the diff as a temporary file outside the repository: `git diff origin/<base>...HEAD > <임시 경로>/kickoff-NNN.diff`.
  - Hand over only that diff file's path, the absolute path of the work branch worktree, and the criteria (the plan · the bundled to-dos — extracted from `docs-branch` as in step 6). This is so that the reviewer reads call sites and tests in their changed form.
  - If only documents or settings changed, do not run it and write 「diff 리뷰 생략 — 문서만」 in the report.
- The main session checks the points against code and measurements, fixes them, and runs `verify` again.

### 9. Open the PR and finish

- One bundle is one PR (a DB-change PR submitted separately in step 7 is extra). The body follows "What to write in the PR body" in [merge-pr](../merge-pr/SKILL.md), and its first line is `to-do #NNN · #MMM · #KKK(항목 「…」·「…」)` — the merge session finds the to-dos by the numbers in the body.
- **With `merge` as `batch` (default)**, put `PR [#N](<url>) 병합 대기` in the status line of each bundled to-do. For a to-do bundled only in part, write the items after it — `PR [#N](<url>) 병합 대기 — 항목 「…」·「…」`. Put any other text between the PR number and 「병합 대기」 and `brief.py` cannot read the number. The remaining items of a partly bundled to-do can continue regardless of the merge.
- **With `merge: direct`** do not put on `병합 대기`. There is no separate person to merge, so the to-do would land in a section nobody picks up from. Get approval and merge (→ [merge-pr](../merge-pr/SKILL.md)).
- **Remove `묶음 #NNN` when the bundle PR is merged.** With `merge: batch` the merge session removes it while changing `병합 대기` (→ [merge-pr](../merge-pr/SKILL.md)); with `direct` this session, which merged, removes it. Left in place, `brief.py` keeps attaching the lead's next work signals to this to-do, and bundling this to-do again gives it two marks. Do not remove it when the DB PR #D submitted first is merged.
- Judge the stage of each bundled to-do and clean up (→ [todo-stage](../todo-stage/SKILL.md)).

## Report format

Write one line for the bundle first, then for each bundled to-do use the report format of [todo-stage](../todo-stage/SKILL.md) as is (`단계:` on the line after `#NNN : 제목` · 「남은 일」 only what is inside that to-do). If what was cleaned up is the same, write it only once at the very end.

```
묶음: PR #N — 순차 | 병렬(워커 2) · verify 통과 · 계획 리뷰 지적 3(반영 2) · diff 리뷰 지적 1(반영 1)
뺀 것: #JJJ : 제목 — <이유>
시범 기록: 다시 뜯은 곳 <있음·없음> · 통합 충돌 <n> · 걸린 시간 <대략>

#NNN : 제목
단계: 병합 대기 — PR #N, 병합 세션 몫

#KKK : 제목
단계: 개발 계속 — 이 묶음 밖 항목이 남음
남은 일
- 항목 4 …
```

## Cautions

- **The values in this first version are guesses made before any trial.** That goes for "2–4 to-dos, a dozen or so items", the size in parallel condition 3, and the limit of 3 workers ([parallel.md](parallel.md)). Using the `시범 기록` line of the reports as evidence, submit a candidate to dev-conventions `inbox/` if an adjustment is warranted.
- **If the name of a branch you continue on has no to-do number, `brief.py` cannot show that branch as a signal** (→ the branch name rule in [agent-workflow](../agent-workflow/SKILL.md)). Do not rename it. With branch-unit handoffs, that file's `갱신` shows instead.
- **In Claude Code it opens only with `/kickoff`.** Because of `disable-model-invocation`, the description is not loaded into the model's context — if the user just writes 「킥오프」 without the slash, the model does not know this skill. Agents that do not know this setting (Codex, etc.) filter only by the description — do not open it unless the user called it.

## Required project parameters

- `todo` · `docs-branch` — where to read to-dos and push status.
- `handoff` · `handoff-unit` — claim marks and handoff. With the `todo` unit, use index lines and the track document under the lead's number.
- `verify` · `verify-quick` — verification of the combined result · completion check per task.
- `decisions` — existing decisions to hand over as criteria in the plan review. The reason for `worktree: never` is here too.
- `merge` — with `batch` (default), put on `병합 대기` in step 9 and finish. With `direct`, do not put it on; get approval and merge.
- `worktree` — with `never`, work without worktrees as `decisions` says and do not use parallel.
