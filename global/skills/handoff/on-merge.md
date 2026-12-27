# On merge — delete the handoff and move leftovers into to-dos

Companion to [handoff](SKILL.md).

The merge session does the merging (with `merge: direct`, the work session) → [merge-pr](../merge-pr/SKILL.md). The order for judging which stage the to-do is in after the merge (승인 대기·추적·닫기) and cleaning up is in [todo-stage](../todo-stage/SKILL.md). Below is the handoff side.

1. Right after the merge, **on `docs-branch`**, delete `docs/handoff/<브랜치명>.md` and push (`git rm`). Do not mix it into the branch PR — the file is not in the branch.
2. Update the to-do status (md → Issue → Project) → [todo-workflow](../todo-workflow/SKILL.md). If the completion criterion is the merge, mark it complete; if post-merge steps (deploy, production checks) remain, leave it as `진행` and do step 4 below.
3. **Ask once whether there was a reusable lesson.** Re-read `이미 해봤고 안 된 것` and `대화에서만 나온 결정`; if even one thing would also be true in other projects, leave it as a candidate in `dev-conventions/inbox/` (one paragraph is enough — what was observed and why it is reusable). This is the last point before that lesson disappears.
   - **Do not edit the global rules directly.** Only propose; a person reviews.
   - If it is true only in this project, it is not a candidate: it goes to `decisions` or a project document. If it is not a decision but a pitfall you hit, its place is the project's one-line-each pitfall list (e.g. `docs/conventions/known-pitfalls.md`) — do not pile it up in the handoff as a "pitfalls learned today" section.
   - If it is a generality with no observed failure, leave nothing — such documents only burn tokens.
4. If anything is left over, do not leave it in the handoff; **take it into a to-do.** The handoff is a document that disappears with the branch.
   - **Completion steps that outlive the session even after the merge** (deploy → production check, things like "confirm tonight's scheduler run") go into that to-do's `손봐야 할 곳`, **including how to check**, in the format `- [ ] **확인 YYYY-MM-DD** <무엇> — <방법>`. Because it is `상태: 진행`, it shows up in the list the next session scans at start. After the merge, when a handoff is needed most, the handoff has already been deleted (ness #186, 2026-12-01).
   - Anything outside this branch's scope is **registered as a new to-do**.
