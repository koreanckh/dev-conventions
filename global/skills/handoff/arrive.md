# Arriving — picking up work handed to you

Companion to [handoff](SKILL.md). The principles and the claim mark format are in the main file.

1. **Scan open work and choose the track to pick up → [next-work](../next-work/SKILL.md).** That skill's `brief.py` gathers, as of `docs-branch`, open handoffs, in-progress to-dos, dated checks, claim marks, today's commits, and unmerged branches in one go — regardless of the current checkout. The criteria for spotting tracks held by other sessions (the principles in the [main file](SKILL.md)) and the answer format are there too. Once you choose a track, immediately write the claim mark and push it to `docs-branch`. If the local `docs-branch` is behind `origin`, pull first.
2. ```sh
   git switch <branch> && git pull
   ```
3. Read that branch's handoff. **It is on `docs-branch`, not on the branch** — with the branch checked out, use `git show origin/main:docs/handoff/<브랜치명>.md`. Then open the documents listed under `먼저 읽을 것`.
4. If you need a worktree, restore it with the command in the handoff header: `git worktree add <경로> <branch>`.
5. **Re-run** the last command in `검증 상태` to confirm the baseline. Do not trust a record saying it passed on another PC.
6. Continue the work, and go back to [leave.md](leave.md) when you let go.
