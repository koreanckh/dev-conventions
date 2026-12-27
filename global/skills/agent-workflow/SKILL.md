---
name: agent-workflow
description: When deciding by what procedure to carry out work (full-stack parallelism, work isolation with worktrees, verification strength); before reporting a finished code change that spans several files or touches security, authentication, or data, and when asking for approval of a design document (spec) or of a plan or decision record that contains a new design (propose a review by a reviewer who does not know how it was written); or when starting a feature that has a screen or creating a new screen or layout (decide the design first)
---

# Agent work rules

Rules on **how an AI agent works** in this repo/project. They cover not what is built (the domain) or how code is written (→ [coding-conventions](../coding-conventions/SKILL.md)) but the procedure and collaboration for carrying out a change. For the repo settings that surround the agent (permissions, hooks, placement of instructions) → [harness-engineering](../harness-engineering/SKILL.md).

## Principles

### Lightweight mode is the default
- Handle work directly in the current session when its scope and completion conditions are clear and the change is local and easy to revert. Focus on implementing and verifying rather than writing a separate spec/plan or waiting for approval.
- Before an actual change, say briefly what you will change and how you will verify it, but do not require further approval for reversible changes within the scope the user has already clearly requested.
- Do research, code reading, and answering questions without any separate procedure.
- Treat work as a candidate for the full workflow when requirements are ambiguous, an important design choice is needed, or it involves several components, data migration, security/permissions, external changes that are hard to revert, or long execution. Explain the reason and cost, and get approval once before starting.
- For a major change of method or a widening of scope that departs from the approved approach, explain the problem and the alternatives and get approval again. Simple adjustment of implementation details does not need re-approval.

### When not to use heavy process skills

Applying the lightweight mode rule of the global always-on to process skills (the Superpowers family) gives the following. This section **overrides** instructions such as "invoke the skill if there is even a 1% chance it is relevant".

- Implement work with clear scope and completion conditions that is local and reversible right in the current session. Do not use `using-superpowers`·`brainstorming`·`writing-plans`·`using-git-worktrees`·`subagent-driven-development`·`dispatching-parallel-agents`·`requesting-code-review`.
- Unless the user asked, do not create or commit spec/plan documents and do not call subagents. The exception is when the repository's instructions require it.
- When you change code, do it on a work branch even for a small fix. With `merge: batch` (default) take it as far as the PR; with `direct`, get approval and merge (→ [merge-pr](../merge-pr/SKILL.md)). Commit document-only changes directly to `docs-branch`. "Small fixes without a branch" and "code only through PRs" used to clash; it was settled this way (2026-12-27).
- `systematic-debugging` only when there is an actual error, a failed test, a reproducible bug, or behaviour different from what was expected. Do not use it for ordinary code exploration, explanation, or simple changes.
- For a bug fix where a test environment already exists, add a failing regression test first. But **do not delete a valid implementation and start over merely because the strict TDD order was not followed.**
- Verification before reporting completion applies only to implementation and fixes. Do not attach a verification procedure to simple questions, explanations, or read-only research, and do not call a review subagent without approval just for verification. Do propose it → "Propose an independent review at set moments" below.
- Do not run `brainstorming`'s builder check (a fresh subagent reads the design document and asks questions) without approval. Instead, propose a design review when asking for design approval → "Propose an independent review at set moments" below. Do not just skip it or substitute the same session rereading it.
- **Do not switch automatically** from `executing-plans` to `subagent-driven-development`. Explain the cost and the pros and cons of both and let the user choose.

### Propose an independent review at set moments

The section above and rules like "do not launch subagents without approval" only restrain; they did not say **when to suggest one**. So reviews were never used unless the user brought them up first (chois session logs 2026-10-21~11-05: only 3 of 105 used subagents, 0 independent reviews). Launching still comes only after approval. At the moments below **the agent proposes first, in one line**. Separating the author from the verifier exposes what was missed — a pattern whose effect has been confirmed externally too (Anthropic·Cognition, 2025~2026).

- **When and what — there are two moments.**
  - **At the end of a completion report — diff review.** When this session itself changed logic across several files, or touched security, permissions, authentication, data, migration, or payment. The reviewer is the `reviewer` agent.
  - **When asking for design approval — design review.** At the end of a message that presents a document containing a new design and asks for approval. Not only design documents (specs), but also a plan written directly without a spec, a plan that newly decides a schema, migration, or external contract absent from the reviewed spec, and a decision record (`decisions`) that settles such a design — judge by the design it contains, not by the document type. A plan that merely transcribes a reviewed spec into steps is not covered. The size condition is the same: a project-sized design (where `brainstorming` uses full design), or, regardless of size, a design that touches data, migration, security, or an external source. The reviewer is the `spec-reviewer` agent. The result changes the next step, so run it **before** starting that step — the implementation plan for a spec, the implementation for a plan or decision record. The later a design defect shows up after implementation and deploy, the more it costs (nowhere #167, 2026-12-02: a re-examination the user asked for turned up 7 defects. One of them was a migration that changes a shared table's key; applied while the old code was running, it would have made all production collection fail until the deploy).
- **The reviewer model is Fable, effort high — for both reviews.** It is fixed in the two agent definitions (specified by the user, 2026-12-02). If the definition is missing, launch a subagent restricted to read-only tools, with `model: fable`, `effort: high` in Claude Code, and with the strongest model available in the environment in other agents. A review runs once and so costs few tokens, while a missed defect costs more after implementation and deploy. It stops at high because most of Fable's gain comes by high, and above that it varies by task (Anthropic model guide, 2026-11).
- **One line + cost.** E.g.: 「인증 로직 3개 파일을 바꿨으니 작성 과정을 모르는 Fable(high) 리뷰어로 diff를 한 번 볼 수 있습니다(1회, 몇~십여 분). 돌릴까요?」 「설계를 작성 과정을 모르는 Fable(high) 리뷰어로 한 번 읽힐 수 있습니다(1회, 몇~십여 분). 결과에 따라 계획이 바뀌니 계획 전에 하는 게 좋습니다. 돌릴까요?」
- **Propose it even if you checked it yourself.** Rereading your own code or design follows the same judgement you had while writing and misses the same places.
- **When not to propose:** a small fix within one file, touching up documents or settings (a spec awaiting approval and a plan or decision record containing a new design do not fall here), questions, explanations, read-only research, while reading a diff someone else wrote (you already are the independent reviewer), and when the user has declined a review proposal in the same session.
- **When running a review:** for a diff review, hand over only the diff and the criteria (spec, plan, the to-do's completion conditions); for a design review, only the path of the document containing the design, the criteria (paths of the to-do item and related decision records), and the paths of the code and documents the design touches (including deploy and migration procedures). Do not explain the author's intent or the conversation. Requirements and constraints are criteria, not reasons, so hand them over, but **only as files** — write decisions that exist only in the conversation into the design document first, then run it. Given only in the prompt, the reviewer knows them and the builder does not, and the review hides the gap in the document. Accept only correctness problems — told to find something, it will always find something, and fixing every point leads to over-design. Verify the points against code and measurements before adopting them, and after adopting points from a design review, show the changed design to the user again and ask for approval.
- **Do not be the first to propose parallel research, agent teams, or workflows.** Use them when the user asks. For this user accuracy comes before speed (2026-11-06), and what parallel research gains is mainly speed — the same model does the same work, so the answer does not get more accurate (Claude Code docs), and accuracy gains come mainly from broad research whose reading exceeds one session's context (Anthropic multi-agent research, 2025-06). A line telling the agent to propose it first was tried, but in evaluation it never once proposed it, so it was removed (recorded in `evals/`).
- Check that this section works as intended with scenarios A·C·D·E in `evals/` in the same folder. Run them again when you change this section.

### Full-stack work: fix the contract first, then dispatch in parallel if needed
- For work that changes backend+frontend together, **fix the API contract (path, query parameters, request/response JSON shape, status codes) first**, before implementing. If the work uses the full workflow, record this contract in the spec.
- Propose parallel dispatch only when the contract is fixed and both sides are large enough and independent. Explain the number of subagents and the review cost and, after approval, dispatch the backend agent and the frontend agent at the same time in one message. The controller handles small changes directly.
  - Backend = controllers/services/DTOs/migrations.
  - Frontend = API client/hooks/screens based on the agreed contract (define types in advance if needed).
- Each verifies in its own repo to the extent that fits the scope → after completion the controller inspects the diff.
- The procedure for bundling several to-dos, planning them, and deciding sequential or parallel is used only when the user calls it with `/kickoff` → [kickoff](../kickoff/SKILL.md).

### Decide the design first for work with a screen

If only features and flow are agreed before implementation starts, the implementer decides the visual direction and the screen layout **without it even showing up as a blank**. The spec's 「미정」 section has no such item, so it passes as 「미정: 없음」, and the user finds out only after all the screens are built (sonmat-lab, 2026-11-03 · repeated in other projects).

- **When:** for a new product or feature with a user-visible screen, decide the design right after settling features and flow, **before** writing the implementation plan or any screen code. What to decide is the visual direction (mood, color, typeface, density) and the layout of the main screens.
- **Enforced through the `design` parameter:** if the line is missing or the value is `미정`, do not start a theme, a new screen, or a layout change; present mockups first. It is a parameter rather than prose so that always-on's "if a parameter you need is missing, ask" applies to it as is.
- **Put a "Design" section in the spec.** If decided, write the decision and the path of the mockup; if not, list it under 「미정」. Do not write 「미정: 없음」 when the design has not been decided.
- **How to decide:** show 2–3 mockups that draw the same screen in different directions, as previews the user can open directly, and let the user choose. Record the chosen one as a decision record in `decisions`, and keep the design values (color, typeface, spacing) in one place in the code (the theme).
- **Small UI changes:** additions that follow existing patterns within the decided design (one button, one input) are within the approved scope. For a new screen, new layout, or new pattern, confirm the layout in one line before implementing. If you built it without confirming, state 「배치는 에이전트가 정했다」 in the report and give the screen (preview, screenshot) with it.
- **Building first without a design (prototype):** only when the user has explicitly agreed. Keep the default theme and register a 「디자인 미정」 to-do so that the blank does not disappear.

### Work isolation — attach worktrees to the "merge unit"

Do work that needs a worktree in an isolated git worktree after confirming the user's approval or the target repository's instructions, and hand it over as a PR when done. When several sessions share a clone and the work branch therefore has to be a worktree (below), create it without approval. Create a worktree **per "chunk that merges independently", not per todo** — put a whole epic todo in one worktree and the long-lived branch drifts away from main and becomes hard to merge. For the definition of the tracking units (todo/plan), see "Linking spec/plan" in [todo-workflow](../todo-workflow/SKILL.md).

- **Small, atomic todo** (finished with one branch and one merge): one todo = one worktree. Branch `todo/NNN-<slug>`.
- **Epic todo** (an umbrella that holds several tools or screens over several days and sessions): keep the epic only as an umbrella and create worktrees per **plan (or child todo)** under it. It is normal for one epic to split into several worktrees (isolation of parallel sessions).
- **Trivial, mechanical work:** in a clone you alone use, branch in that clone without a worktree.
- **If several sessions share a clone, do not change branches in that clone.** `git switch -c` moves the HEAD of every session using that clone. Even for trivial work, if you need a branch, use a worktree and keep the shared clone on `docs-branch` (ness, 2026-11-19). For the defences when committing documents in that clone → [handoff — where to edit `docs-branch` documents](../handoff/docs-branch-edit.md).
- **Branch from the remote base.** After `git fetch`, `git worktree add --no-track -b <branch> <경로> origin/<base>`. The local `docs-branch` may contain commits that are not pushed or have diverged from the remote, and branching from it carries those commits into the PR (nowhere, 2026-12-02). `--no-track` keeps the new branch from taking `origin/<base>` as its upstream — the first push is `git push -u origin <branch>`.
- **Always carry the todo number in the branch name** to keep traceability (`todo/NNN-<slug>`, or include the number even if you use a feature-based name). `NNN` is the same value as the GitHub issue number, so branch, to-do, and issue are tied by one number → the numbering rules in [todo-workflow](../todo-workflow/SKILL.md).
- **Lifetime:** create a worktree when the todo changes to `진행`, and remove it once the PR is up and no changes remain (the merge session merges in its own worktree → [merge-pr](../merge-pr/SKILL.md)). With `merge: direct`, remove it right after the merge. Do not create one for `대기` items (to prevent an explosion of worktrees).
- **If you merged locally, run `verify` (or `merge-verify` if there is one) again on the merge result before pushing** — checks that passed in the worktree broke on the merge result (doume, 2026-12-03).
- **Documents do not follow the worktree** — commit handoffs, to-do status, and decision records directly to `docs-branch` (always-on). For which checkout to edit in → [handoff — where to edit `docs-branch` documents](../handoff/docs-branch-edit.md).
- **Handoff:** if a worktree/branch does not finish within one session (passes to the next session, another agent, or another PC), leave a handoff document in the same unit → [handoff](../handoff/SKILL.md).
- The merge target and completion criterion differ per project → see 「완료 기준」 in [todo-workflow](../todo-workflow/SKILL.md).

### Light execution (heavy verification goes to CI)
- Verification is proportional to the risk of the change. For small changes run only the related tests, type checks, and a limited build; run full verification when the impact is wide or the target repository's instructions require it.
- For heavy local verification (large docker builds, etc.), even if it is in the plan, **first check whether it can be moved to CI** before running it. CI builds the image anyway, so repeating it locally is waste. Verifying build injection can often be replaced by a local `pnpm build` + grep.
- Before a long automated run that looks likely to raise many permission prompts, point out bypass permissions mode (commands that change things are not reduced by a read-only allowlist).
- Review strength is also proportional to risk. For minor docs/config tasks the controller checks the diff directly; use a separate review agent only for important integration, design, or security changes. For such changes propose it first → "Propose an independent review at set moments".

## Cautions

- "Light execution" does not mean skipping verification. Leave up-to-date evidence that fits the scope of the change, but avoid repeated planning and review with no quality gain.
- The criterion for judging completion differs per project → see 「완료 기준」 in [todo-workflow](../todo-workflow/SKILL.md).

## Required project parameters

- `worktree` — a project that has decided not to use worktrees declares `worktree: never` and leaves the reason under `decisions`. Without a value, "Work isolation" above is the default.
- `issues` — the source of the number carried in branch names → [todo-workflow](../todo-workflow/SKILL.md).
- `verify` / `verify-quick` — the commands actually run in "Light execution". `verify-quick` for small changes, `verify` when the impact is wide.
- `handoff` — where to put the document when crossing a session or PC boundary → [handoff](../handoff/SKILL.md).
- `docs-branch` — the branch documents are committed to directly even when working in a worktree (default `main`) → [handoff](../handoff/SKILL.md).
- `design` — the path of the design decision document for a project with screens, or `미정`. "Decide the design first for work with a screen" above is enforced through this value. A project without screens has no such line.
