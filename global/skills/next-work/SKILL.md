---
name: next-work
description: When starting a session and choosing what to continue, when asked 「다음 할 일·이어서 할 작업·추천해줘·트래킹할 거 있나·handoff나 todo 봐줘」, or when choosing the next track after wrapping up a to-do as 추적 or 닫기 — gathers open to-dos, dated checks, pending decisions, and other sessions' claim marks in one go and recommends one
---

# Choosing the next task

The procedure for choosing the next track in a to-do-based repository, when starting a session or after finishing a track. `brief.py` in this folder gathers the state, because the method differed every time it was gathered by hand (nowhere, 2026-12-06~13).
- The same request came 15 times, and each time took 6–12 tool calls.
- Date checks alternated between a project script and `git grep`.
- The session list of the same PC was skipped at times.
- Commit times were used for the judgement instead of claim marks at times.
- A track held by another session was recommended, and the user pointed it out.

Paths and units are read from the `todo`·`handoff`·`handoff-unit`·`docs-branch` parameters. For judging and cleaning up a single track's stage → [todo-stage](../todo-stage/SKILL.md). For the rules on putting on and removing claim marks → [handoff](../handoff/SKILL.md).

## Principles

- **The script gathers, the agent judges.** `brief.py` output is source material. Do not paste it to the user as is.
- **Recommend one.** Do not just list candidates and make the user choose (nowhere 2026-12-05 「일일이 선택해서 할거면 뭐 하러 ai를 써」). Write the runner-up in one line only.
- **If you see to-dos worth doing together, say so in one line.** If, among what you have already read, there is a to-do touching the same files or the same design as the recommended one, write it under `같이 볼 것`. Do not read more in order to find one — whether to bundle is decided when the user calls `/kickoff #NNN` (→ [kickoff](../kickoff/SKILL.md)).
- **Continue a `/kickoff` bundle through kickoff.** When recommending a to-do whose status line has `묶음 #NNN`, the first step is 「`/kickoff #NNN`으로 이어 간다」. That procedure opens only when the user types the command. Continue without knowing this and only the lead to-do gets into the PR and `병합 대기`, while the added to-dos drop out.
- **Pending decisions come before starting something new.** A track that can be developed further or finished once the user decides goes above starting a waiting to-do. Present each decision with the agent's recommendation and its grounds — a decision with a recommendation attached is not "making the user choose". Do not jump straight to waiting to-dos just because the in-progress tracks have nothing to do now (nowhere 2026-12-18: #199 could have continued with a single decision, but it was pushed into the 「결정 대기」 section and the waiting #054 was recommended — 「결정 대기부터 해야 할 것 같은데 새로운 것만 하길래」).
- **The decisions to put first are those that, once made, finish the to-do or let its main development continue.** `(결정 · 선택)` items, decisions the body marks as 「선택」 or 「범위 밖」 or that were dropped from the cause/goal candidates, and decisions that do not change the to-do's completion conditions get only one line under 「결정 대기」 and are not raised to the top recommendation.
  - Do not copy a recommendation attached to a decision as is, even if another session wrote it. Check that it fits the verdict and scope in that to-do's body and that its grounds have not already expired. For grounds that come from another to-do, state its number.
  - nowhere #083 (2026-12-18): two decisions the body described as 「선택 항목 · 원인 후보에서 내린다」 were raised to the top, with an AdSense approval that was already over as grounds. It went as far as `/kickoff` and was then abandoned.
- **Do not drop overlapping tracks; show them with the evidence.** If the claim mark is valid, the track belongs to that session. Even without a mark, if there are commits today, a recent branch, or a worktree, write 「다른 세션 몫으로 보임」. The user decides.
- **A to-do waiting for merge is not a candidate.** Merging the PR is the merge session's job → [merge-pr](../merge-pr/SKILL.md). If it has open items to do regardless of the merge, treat only those items as candidates. If that line has a signal (`←`), a session is continuing that item, so write 「다른 세션 몫으로 보임」. If waiting PRs have piled up (3 or more, or older than two days), add one line below the recommendation: 「병합 세션을 열 때」.
- **A track with only tracking left is not a candidate.** A to-do whose next check date is in the future and that has no open item to do now is shown only as one line with its check date. `[관찰]` to-dos also appear only on their check date.
- **Do not exclude something only because it has a check date.** Waiting for a check and work to do now can coexist in one to-do. To exclude it, read the body, and write what you excluded and why in the answer. If you did not read it, say so (nowhere 2026-12-14~16: 7 of 9 recommendations did not read the remaining development in #143, and only 1 answer said it had been excluded).

## Order

1. Run `python3 <이 skill 폴더>/brief.py` at the repository root.
   - It fetches the whole remote and then reads as of `origin/<docs-branch>`, regardless of the current checkout. It fetches branches as well so that work branches pushed from another PC also show up as signals.
   - To look at another repository, use `--repo <경로>`.
   - Output: checks that are past or today · checks within 14 days · pending decisions (`(결정)` items in to-dos · `결정 대기:` lines outside the table in the handoff · `(결정 · 선택)` at the very end with `(선택)`) · claim marks (valid, expired) · in-progress to-dos with their count of 「지금 할 일」, first item, number of decisions, and signals (if the status line has `묶음 #NNN`, the lead to-do's signals are shown too — to-dos bundled by `/kickoff` have no number in the branch name) · PRs waiting for merge · waiting to-dos of priority 상·중 · unmerged branches from the last 2 days and worktrees on this PC.
2. In the list of running sessions on the same PC (`ListAgents` in Claude Code), check whether a session named after a candidate track is busy. This filters out the gap between removing a mark and putting it on again. Sessions on other PCs show up only in the signals of step 1.
3. Narrow down the candidates.
   - **Checks that are past or today** come first. Without a signal (`←`) they are free. List `(사람)` lines separately as a person's job.
   - Next are **pending decisions**, then **in-progress to-dos with open items to do now**, and last **waiting to-dos of priority 상·중**.
   - **For pending decisions, do not look only at the [결정 대기] section.** If, while reading open items, you find one blocked on the user's decision (text such as 「사용자 결정 대기」 in a sub-line), raise it too, and if that to-do has no `(결정)` mark, add one — `(결정 · 선택)` if the to-do can finish without it (→ [todo-workflow](../todo-workflow/SKILL.md)). For each decision gather what to decide · the options · the recommendation and its grounds (and the link, if there is a mockup link).
   - **For in-progress to-dos with 1 or more 「지금 할 일」, read all the open items.** You may leave out only those with a valid claim. For waiting to-dos read only the first 2–3.
     - The open lines and a few lines below them are enough, not the whole body: `git show origin/<docs-branch>:<to-do 경로> | grep -n -A3 -- '- \[ \]'`
     - Check whether it can be done now and whether it really waits for another track or a check date. Even if the index strings it together in one line, like 「12/31 확인 → 개발」, it is work to do now if the body gives no reason to wait.
     - The 「지금 할 일」 count counts only checkboxes. It may include items already finished or dropped, so do not recommend from the count alone either.
   - Also check whether `다음 한 수` in the index or handoffs is waiting for this track (as in 「X 측정 뒤 배포」).
4. Choose one, in this order.
   - A check due today that would lose data or delay a verdict if missed
   - Something that finishes, or can be developed further, once the user decides or approves (excluding merges). If it is a decision, attach a recommendation
   - Something with a large effect — compare in-progress tracks and waiting to-dos by **the same criteria** (traffic reached · scope of impact · gates to clear first · size). The priority letter on a to-do was attached at registration, so do not write 「효과가 크다」 from it alone. If you choose a waiting to-do, write in 「왜 지금」 why it beats the in-progress tracks
   - If you deliberated for a long time, run `brief.py` again right before recommending.
5. When the user chooses or starts as recommended, immediately put on the claim mark and push it to `docs-branch`. In a branch-unit repository, create the work branch and push it right away. Until you mark it, another session can choose the same track.

## Answer format

The recommendation is at the very top. Each line starts with `#NNN : 제목`. For an empty section write the single word 「없음」.

```
**추천: #NNN : 제목**
- 왜 지금: <효과·기한 한두 줄>
- 첫 단계: <바로 할 한 가지 — 결정이면 정할 것 · 추천안과 근거>
- 차선: #NNN : 제목 — <한 구절>
- 같이 볼 것: #NNN : 제목 — <같이 고칠 파일·설계> (보였을 때만 · `/kickoff #NNN`으로 묶어 시작할 수 있다)

**결정 대기** — #NNN : 제목 — <정할 것> · 추천: <안 — 근거 한 구절> (추천에 쓴 것 말고 전부 · 선택 결정은 `(선택)`을 붙여 뒤에)
**오늘 확인할 것** — 없음 · 다음은 MM/DD #NNN
**다른 세션이 잡음** — #NNN : 제목 (근거: 잡음 12/14 10:30 · <세션> | 오늘 커밋 · 브랜치)
**병합 대기** — #NNN : 제목 (PR #N) — 병합 세션 몫
**뺀 것** — #NNN : 제목 — <지금 못 하는 이유> (할 일이 남았는데 위 칸에 없는 진행 to-do 전부 · 이유가 같으면 한 줄로 묶는다 · 안 읽은 것은 「안 읽음」)
```

## Cautions / known inconsistencies

- **There are things `brief.py` cannot see.**
  - Worktrees and session lists on other PCs
  - PR state: in a repository that merges by squash, merged branches also show up as 「병합 안 됨」. They drop out of the signals once the last commit is older than 2 days.
  - A person's decision that exists only in the conversation
  - Work written only as text, not as a checkbox — even with 「지금 할 일 0」, treat it as a candidate if it is in `다음 한 수` of the index or a handoff. If it is something for the user to decide (such as 「다음 주제는 사용자 선택」), raise it as a pending decision and add a `(결정)` item to that to-do
  - Decisions written only as text without a `(결정)` mark (such as 「사용자 결정 대기」 in a sub-line) — they are counted as 「지금 할 일」. Step 3 finds them by reading
- **Branch-unit repositories (the default of `handoff-unit`) do not use claim marks.** An unmerged work branch plays that role, so `brief.py` prints no claim section either.
- **Even if the project has its own date-check script** (nowhere `scripts/due.mjs`, etc.), it reads the same format as `brief.py` (`- [ ] **확인 YYYY-MM-DD**`). Running one of the two is enough.
- Tests: in dev-conventions, `python3 -m unittest discover -s global/skills/next-work -p 'test_*.py'`.

## Required project parameters

- `todo` — the to-do directory. `done/` is not read.
- `handoff` · `handoff-unit` — with the `todo` unit it reads claim marks in the index `handoff.md`; with branch units it reads `갱신`·`다음 한 수` of each handoff file.
- `docs-branch` — the reference branch (default `main`). It reads `origin/<docs-branch>`.
