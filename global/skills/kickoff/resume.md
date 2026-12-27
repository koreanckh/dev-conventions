# Resuming · leaving · removing from the bundle · stopping

Companion to [kickoff](SKILL.md). Open it in these cases.
- When the to-do called with `/kickoff` is already in a started bundle (`묶음 #…` in the status line)
- When handing over because it does not finish in one session
- When the user removes a to-do from the bundle or stops the kickoff

## Resuming

- **Find the lead.** The number in `묶음 #NNN` of the status line is the lead. Even if it was called with an added to-do's number, go to the lead's work branch `todo/NNN-<slug>` and the plan in it.
- **Check whether another session is still working on it.** If a session named after that track is busy in the session list of the same PC, or a claim mark with another session's name is valid, stop and say so. Otherwise continue. If you cannot tell, ask the user — continue a bundle someone else is working on and two sessions edit the same files.
- **The plan's head lines decide where to continue from.**
  - 「작성 중」 → from step 2 (looking for candidates). To-dos already chosen in step 3 are known from `묶음 #NNN` in their status lines.
  - The plan is written and `승인: 아직` → from step 6 (review, approval). **Do not execute a plan before it is approved.**
  - `승인: MM/DD` → see from the handoff's `다음 한 수` and the work branch commits where in steps 7·8 it is. If it was parallel, find the worker branches (`todo/NNN-<slug>--t*`) written in the handoff.
- **If the worktree is not on this PC, create it again from the remote work branch.**
  ```sh
  git fetch -q && git worktree add --track -b todo/NNN-<slug> <경로> origin/todo/NNN-<slug>
  ```
  If the local branch already exists, run `git worktree add <경로> todo/NNN-<slug>` without `-b`, then `git pull --ff-only`.
- With `handoff-unit: todo`, put the claim mark on each bundled to-do again.

## Leaving — when it does not finish in one session

- **Start the handoff's `다음 한 수` with 「`/kickoff #NNN`으로 이어 간다 — <단계>」.** In Claude Code kickoff opens only with `/kickoff`. Without this line, the next session does not know the kickoff procedure and cleans up only the lead, following todo-stage. The added to-dos then drop out of the PR body and `병합 대기`.
- Commit and push the plan. If it is not approved yet, leave `승인: 아직` as it is.
- **If parallel work is under way, push the uncombined worker branches too** (`git push -u origin todo/NNN-<slug>--t1`). In the handoff write the state of each worker branch (combined · running · stopped and why). Worktrees in a temporary folder may not exist in the next session.
- The rest is exactly [handoff — leaving](../handoff/leave.md).

## Removing from the bundle · stopping

If the user removes a to-do (an answer in step 3 or 6, a plan review point) or stops the kickoff, undo what was taken. The previous status to restore is in the plan's `to-do:` line (written in steps 1·3).

- **A removed to-do:**
  - Restore the previous status and remove `묶음 #NNN`. In the order md → Issue → Project. For 진행→대기, change the Issue label to `status:대기` and the Project to `Todo` (→ [todo-workflow](../todo-workflow/SKILL.md)).
  - Delete the plan and branch lines from `참고`.
  - With `handoff-unit: todo`, delete the index line created this time. If the line existed before, remove only the claim mark.
  - Take it out of the plan's `to-do:` line and completion conditions.
- **Stopping:**
  - Do the above for all bundled to-dos.
  - If the work branch has no commits other than the plan, delete the remote branch and the worktree: `git push origin --delete todo/NNN-<slug>` · `git worktree remove <경로>`.
  - If there are code commits, do not delete them; ask the user whether to keep them.
- Write what was undone in the report.
