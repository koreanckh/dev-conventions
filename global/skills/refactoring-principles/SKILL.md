---
name: refactoring-principles
description: When about to merge duplicates or move structure, when making a `refactor` commit, or when you notice structure you want to fix while adding a feature — refactoring discipline (behaviour preservation, criteria for sharing code, commit separation)
---

# Refactoring principles

Refactoring is not a separate event such as a "refactoring week". It is **a discipline kept on the spot, while adding a feature**. Values that differ per project (verification command, commit types, to-do location) come from "Required project parameters" at the bottom. The verdicts each repository reached on its actual targets (what was merged and what was left) are in that repository's documents.

## Why this document exists (observed failures)

nowhere's commit history — 163 `feat`, 112 `fix`, **6** `refactor`. Only features piled up and the structure was hardly touched. The result stayed in the code: two job queues, 12 environment-variable readers cloned per axis. Cleanup was scheduled separately 6 times, and 275 commits went by in between — **postponing has already been tried, and the result is in.**

## Principles

### 1. Refactoring does not change behaviour

**Do not mix feature additions, bug fixes, or behaviour changes** into a `refactor` commit. The moment they mix, that commit cannot be reverted — there is no way to tell whether the structural change or the slipped-in fix broke it.

- If you find a bug while refactoring, **stop and fix it separately.** The `fix` commit first, `refactor` on top of it.
- If you see behaviour you want to change while refactoring, write it as a to-do and move on.
- If the commit message says "do X while also doing Y", that is the signal to split the commit.

### 2. Pin the behaviour before touching it

**If the target has no tests, write a characterization test first.** It is a test that freezes what the code does now — right or wrong — as it is. Only if it still passes after the refactoring can you say "the behaviour did not change".

- A characterization test records **the current behaviour, not the ideal one**. If the current behaviour is wrong, record that as it is too and leave a to-do. Fixing it is a separate commit, per principle 1.
- This was chosen knowing that it raises the starting cost. Move code entangled with DB writes, external requests, or job queues without tests and a break shows up **only in production**.
- **The only exception is a pure move.** If you move a file or tidy exports and not one character of the content changed, `git` rename tracking and typecheck are the witnesses. The exception disappears the moment a content change is mixed into that commit.

### 3. The criterion for sharing — "do they change for the same reason"

**Looking the same is not grounds for sharing.** Tie together two things that merely happen to look alike, and when only one side has to change, conditional branches grow until it is harder to read than the original two copies.

There is only one question: **when the source or the policy changes, must these two change together?**

- They must change together → **share.** Even if there are only two copies now.
- They can change separately → **leave them.** Even if they look alike, even if a third appears.
- Not sure → **leave them.** Duplicates can be merged later, but a wrong abstraction is hard to take out.

A third duplicate is not the condition for merging but **the moment to ask again**.

### 4. Before removing a duplicate, read why it diverged

When you meet two similar pieces of code, **read the surrounding comments and to-dos first.** The reason for the judgement is usually written next to the code.

- If a reason is written down, **do not merge without evidence that invalidates it.** Aligning them because the shapes differ erases that judgement.
- If there is no reason, now is the time to find out. Use `git log -S` to find the commit where they diverged.
- **Do not casually delete comments that were left in place.** When you move code, move its comments with it.

### 5. Discipline is kept by tests that run, not by documents

To keep even someone who has not read this document from breaking a rule, turn the rule into **a test that fails** (structural tests such as an import check for package boundaries, or a check on the list of files that use a forbidden call).

**When you set up a new structural rule, create the test that checks it at the same time.** A boundary written only in a document quietly collapses with the next feature → "architecture boundaries go into custom lint / structural tests" in [harness-engineering](../harness-engineering/SKILL.md).

### 6. Keep units small and revertible

- **One commit = one kind of move.** "Extract", "rename", and "clean up call sites" are each their own.
- **Do not mix file moves and content changes in the same commit.** Mixed, `git` cannot track the rename, the diff looks like "everything deleted + everything added", and review becomes impossible.
- Split a large cleanup into **several small commits**. Build and tests must pass at every point in between.
- If a refactoring grows to span many files and several days, it has left lightweight mode — raise it as a to-do → [todo-workflow](../todo-workflow/SKILL.md).

### 7. When to stop

If you see any of these while building an abstraction, **stop and revert.** It is not a failure but information — the code has told you that they "do not change for the same reason".

- The shared function gains **a flag or mode argument that distinguishes its callers**.
- The shared type gains optional fields that only one side uses.
- After sharing, **you have to open more files to read it** than with the original two copies.
- You open the shared part every time one side's requirements change.

## Antipatterns

- **A structural change slipped into a feature commit** — review looks at only one of the two. When you revert, you lose both.
- **Moving without tests and saying "the types passed, so it is fine"** — typecheck knows nothing about raw SQL strings, runtime branches, or DB constraints.
- **Gathering things into one file only because they look alike** — especially across different domains. `common/` is **the place for infrastructure**, not the place for "similar things".
- **A large cleanup in one commit** — neither review nor rollback is possible.
- **Deleting comments while moving** — that comment may be the only record of why the code diverged.
- **Putting refactoring off until later** — 6 versus 275 is the result.

## Procedure

Go through these in order before changing code.

1. **Does this change alter behaviour?** If so it is `feat`/`fix` — separate the structural change (principle 1).
2. **Does the target have tests?** If not, write characterization tests first (principle 2).
3. **Are you about to merge duplicates?** Ask "do they change for the same reason" and read whether the comments give the reason they diverged (principles 3·4).
4. **Are you setting up a new boundary?** Create the test that checks it at the same time (principle 5).
5. **Split the commits.** Do not mix moves and changes (principle 6).
6. **Actually run the verification.** The impact of a refactoring is hard to predict — "I only touched this file" is not evidence. Run **all** of the workspace the moved code belongs to.

## Required project parameters

- `verify` — the command run in step 6 of the procedure. It must cover the whole workspace the moved code belongs to.
- `commit-types` — `refactor` must be in the list for principles 1·6 to be kept.
- `todo` — where a refactoring that has grown is raised.
- The verdicts a repository reached on its actual targets (the table of what to merge and what to leave, that repository's test idioms) are not a parameter but that repository's document. If there is one, `AGENTS.md` points to it.
