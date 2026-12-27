<!--
Skeleton for the target project's `AGENTS.md`. `/apply-conventions` scaffolds in this form.
- **Do not copy rule bodies here.** The rules are installed in the environment (dev-conventions `global/`); here go only the **values** those rules refer to by name.
- Write each parameter line so that it **makes sense read on its own** (value + a phrase). Even in an environment without the global install (cloud sessions, collaborators), this line alone must tell what to do.
- Aim for ~30 lines, 100 at most. Beyond that, move content down to fact documents (`docs/`).
- Delete lines for parameters that are not used. If you do not know a value, do not fill it in by guessing; leave it empty and ask.
- The section names (`프로젝트 파라미터`, `이 프로젝트만의 규칙`, `완료 기준`) and the value `미정` are literals the global rules refer to; do not translate them.
- Delete this comment block when filling in.
-->

# <프로젝트명>

<One paragraph: what this project is. Details go to README.md / docs/architecture.md.>

## 프로젝트 파라미터

- stack: <e.g. nestjs + vite-react>
- package-manager: <e.g. pnpm>
- verify: <e.g. ./scripts/check> — run before reporting completion
- verify-quick: <e.g. pnpm typecheck> — for small changes (optional)
- generated: <e.g. src/routeTree.gen.ts, prisma/generated/**> — do not edit directly
- issues: github:<owner/repo>
- board: github-project:<project-owner>/<project-number> (`<Project title>`)
- todo: docs/to-do/ — status SSOT. Completed items in `done/`
- todo-numbering: <issue | local> — with `issue`, use the GitHub issue number as is (the default, and the only choice for new repositories). `local` is a leftover exception for existing repositories; leave the reason in `decisions`
- decisions: docs/decisions/ — existing decisions. Read before overturning one
- handoff: docs/handoff/ — one per branch. Deleted on merge
- handoff-unit: <omit | todo> — omitted means branch units. With `todo`: index `handoff.md` (one line per open track) + `handoff-<todo번호>.md`, deleted when the to-do closes. Leave the reason in `decisions`
- docs-branch: main — commit handoffs, to-do status, and decision records directly to this branch, not to the work branch
- ops: <e.g. DEPLOY.md> — deploy and operations (optional)
- merge: <omit | direct> — omitted means `batch`: a work session goes only as far as the PR and does not ask whether to merge. The merge session merges and deploys in batches. With `direct`, the work session gets approval and merges
- merge-verify: <e.g. ./scripts/check && ./scripts/e2e> — run on the combined result before pushing to the default branch (optional · `verify` if absent)
- commit-types: <e.g. feat, fix, chore, refactor, style, docs, wip> — Conventional Commits types used in this repository
- worktree: <omit | never> — with `never`, leave the reason in `decisions`
- design: <e.g. docs/decisions/003-visual-design.md | 미정> — only for projects with screens. With `미정`, show 2–3 mockups and let the user choose before creating a theme, new screen, or layout

<!-- Rules true only in this project, such as the completion criterion, go below, one line each. Do not restate the global rules. -->

## 이 프로젝트만의 규칙

- 완료 기준: <e.g. merged to `dev` + pushed to `origin/dev`>

## 사실 문서

- Structure, design: <README.md / docs/architecture.md>
- Decision records: docs/decisions/
- Operations: <ops path>
