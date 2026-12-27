# Leaving — session end, change of location, passing work to another agent

Companion to [handoff](SKILL.md). The principles and the claim mark format are in the main file.

1. **Commit and push the work to the branch first.** Do not use `git add -A` — the moment you let go is when `.env` files, dumps, and logs are lying around the most.
   ```sh
   git status                                    # look for unintended files first
   git add <바꾼 경로들>
   git commit -m "wip: <한 줄 요약>"
   git push -u origin <branch>
   git rev-parse --short HEAD                    # this sha goes into the handoff header
   ```
2. **Update the handoff and upload it to `docs-branch`** (overwrite + delete stale content). If you are working in a worktree, write the file in the original clone where main is checked out — do not switch branches inside the worktree. If other sessions also use that clone, do not commit there → [docs-branch-edit.md](docs-branch-edit.md). Remove this session's claim mark at the same time — the next session marks again when it picks the work up.
   ```sh
   MAIN=<main이 체크아웃된 경로>                   # the current repository if you do not use worktrees
   git -C "$MAIN" pull --rebase                  # another branch's handoff may have gone up first
   #   write "$MAIN"/docs/handoff/<브랜치명>.md
   git -C "$MAIN" add docs/handoff/<브랜치명>.md
   git -C "$MAIN" commit -m "docs(handoff): <브랜치명> <한 줄 요약>"
   git -C "$MAIN" push
   ```
   If you are leaving after opening the PR, write `PR #N 병합 대기` as the `다음 한 수` → "Cleanup — 병합 대기" in [todo-stage](../todo-stage/SKILL.md).
3. If you were working in a worktree, confirm the branch was actually pushed (`git log origin/<branch>..<branch>` must be empty). The worktree directory itself does not follow you to another PC.
