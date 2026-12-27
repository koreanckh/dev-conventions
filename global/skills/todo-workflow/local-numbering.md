# Taking a number with `todo-numbering: local`

Companion to [todo-workflow](SKILL.md) — open it before taking a to-do number in a repository with `todo-numbering: local`.


Here the repository assigns the number, so replace "the number GitHub returned" in steps 2–4 of [create.md](create.md) with the following. A number is **settled only once it is pushed to the remote `docs-branch`**. If you take the last number on the local `docs-branch` + 1 and merely commit, another session may push the same number to the remote in the meantime (nowhere, 2026-12-02 — the duplicate surfaced only right before the PR, and 13 places had to be fixed).

1. **Fetch right before taking it, and use the maximum over both remote and local, + 1.** Looking only at local misses numbers pushed first; looking only at the remote misses local numbers not pushed yet. Include `done/` (numbers are not reused).
   ```sh
   git fetch origin                              # main = docs-branch
   MAX=$(for ref in origin/main main; do git ls-tree -r --name-only "$ref" -- docs/to-do/; done \
     | sed -n 's#.*/\([0-9][0-9]*\)-[^/]*\.md$#\1#p' | sort -n | tail -1)
   NNN=$(printf '%03d' $((10#${MAX:-0} + 1)))   # 10#: keeps 008/009 from being read as octal
   ```
2. **Push the to-do commit to `docs-branch` immediately.** Until then, do not put the number in branch names, code comments, or issue titles — a clash found after it has spread only means more places to fix.
3. **If the push is rejected, check for duplicate numbers yourself after `pull --rebase`.** Because the file names differ (`167-a.md`·`167-b.md`), the rebase finishes without a conflict. On a clash, **whoever pushes later changes the number.**
   ```sh
   git ls-tree -r --name-only HEAD -- docs/to-do/ \
     | sed -n 's#.*/\([0-9][0-9]*\)-[^/]*\.md$#\1#p' | sort | uniq -d   # any output is a duplicate number
   ```

If several sessions share the clone, do not commit or rebase in that checkout → [handoff — where to edit `docs-branch` documents](../handoff/docs-branch-edit.md) (a worktree dedicated to the session). The commands above work unchanged in that worktree (`main` refers to the shared clone's local branch).
