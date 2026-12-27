# Executing in parallel

Companion to [kickoff](SKILL.md) — open it when you decided on parallel in step 5. The main session is both PM and integrator, and workers do only their own tasks from the plan. Bundles that include DB structure changes do not come here (step 5).

## Preparation

1. **Make the contract commit first.** Commit the plan's 「계약」 to the work branch as actual code and push it. All workers start on top of this commit, so they cannot read the contract differently.
   - Include only **files shared between tasks** (types, interfaces, schema definitions, API client types).
   - Do not include files a worker will fill in (services, screens, etc.). Put empty functions there and that file becomes both a "contract file" and a "file the worker changes", and the worker stops.
2. **Create a worktree per worker from the work branch.** The path is a temporary folder outside the repository.
   ```sh
   git worktree add -b todo/NNN-<slug>--t1 <임시 경로>/NNN-t1 todo/NNN-<slug>
   ```
   - Changing branches in the same clone moves the HEAD of every session using that clone. Workers too must work in their own worktree.
   - Do not push worker branches. The main session combines them locally. Push only when it has to be handed to another session (→ "Leaving" in [resume.md](resume.md)).
3. **At most 3 workers.** Split further and it becomes hard to find the cause when combining.

## What to hand to workers

Launch them at the same time in one message (`Agent` in Claude Code). Do not specify a model — let them inherit the main model. Accuracy comes first, so do not drop to a cheaper model.

Put only the following in the prompt. Do not supplement it with the conversation. If something is needed, write it into the plan first.
- The absolute path of the worktree — write every command and file path relative to it.
- The plan path, the assigned task number (T1…), and the list of files it may change.
- The completion check command and the expected result.
- What not to do: files outside the list, files in the contract commit, to-dos, handoffs, decision records, push, other worktrees.
- If the contract has to change or a path different from the plan is needed, do not fix it; stop and report.
- What to report: files changed · commits · the completion check command and its result (output as is) · what differs from the plan · what could not be verified.

While workers are running, the main session does not edit the workers' files.

## Combining

Run everything below **in the work branch worktree**.

1. Combine in the plan's integration order. After each one, run `verify-quick` (or `verify` if there is none).
   ```sh
   git merge --no-ff todo/NNN-<slug>--t1
   ```
2. "Passed" in a worker's report is a summary. Do not trust it; the main session runs the check again after combining.
3. **A conflict, or a stop saying "the contract has to change", means the contract was insufficient.** Do not resolve it by guessing. Fix the contract in the plan, and ask the user if it goes beyond the approved scope. Then reassign the task or have the main session fix it.
   - If you change the contract, re-examine **every task that uses it**. Tasks already combined are also based on the old contract. `verify` may not catch contracts without shared types (JSON shape, status codes), so compare them directly.
   - Put the changed contract on the work branch as a contract commit. A worker you reassign starts on top of that commit — create a new worktree, or merge the work branch into the worker branch.
4. **Once everything is combined, delete the worker worktrees and local branches.** If they remain, `brief.py` keeps showing a 「이 PC 워크트리」 signal on this bundle.
   ```sh
   git worktree remove <임시 경로>/NNN-t1 && git branch -d todo/NNN-<slug>--t1
   ```
   - `-d` checks whether it is merged into the current HEAD. A worker branch has no upstream, so running this anywhere other than the work branch is refused with "not fully merged".
   - `-d` also refuses a worker branch that was not combined because the main session fixed it instead. Check that the branch can be discarded, tell the user you are deleting it, and then delete it.
   - Delete a worker branch that was pushed to hand over the session from the remote too: `git push origin --delete todo/NNN-<slug>--t1`.
5. Go to step 8 of [kickoff](SKILL.md) — `verify` on the combined result, one diff review.
