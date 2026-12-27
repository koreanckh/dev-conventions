# Handoff: <브랜치명>

<!--
Copy to `<브랜치명>.md` in the `handoff` parameter directory (default `docs/handoff/`) and use (replace `/` in the branch name with `-`: todo/003-foo → todo-003-foo.md).
With `handoff-unit: todo`, write it as `handoff-<todo번호>.md` and add one line to the index `handoff.md`. Write figures and deploy records only in the to-do, and delete this file and the index line when the to-do closes.
Rules: overwrite (never append) · within one screen (≈50 lines) · only reference by path what is in other documents · no secrets · content in English, headings as they are.
Commit this file directly to `docs-branch` (default `main`), not to the work branch — push the work branch first, then upload this. When the branch is merged, delete this file on `docs-branch`. Detailed rules are in the global skill `handoff` (original: dev-conventions `global/skills/handoff/SKILL.md`).
Delete this comment block when filling in.
-->

- **갱신:** YYYY-MM-DD HH:MM · <home|office>
- **브랜치:** <branch> (base: main|dev) · 마지막 **push된** 커밋 `<sha>`
- **워크트리:** <경로|없음> — 복원: `git worktree add <경로> <branch>`
- **TODO:** docs/to-do/NNN-<주제>.md (#NNN)
- **먼저 읽을 것:** <spec/plan 경로 · 핵심 파일 path:line 2~3개>

## 다음 한 수

<!-- The one thing to do right away when you sit down now. One sentence. If this is empty, it is not a handoff. -->

## 지금 상태

<!-- 3–5 lines. Do not write what is already in commits, issues, or the spec; reference it by path. -->

## 이미 해봤고 안 된 것

<!-- The only thing that keeps the next hand from repeating the same dead ends. It survives in neither commits nor issues. -->

- <접근> → <왜 실패했나>

## 대화에서만 나온 결정

<!-- Only what is not written in the spec/plan/commits. Prevents reopening the discussion. -->

- <결정> — <이유>

## 검증 상태

- 마지막 실행: `<명령>` → 통과 | 실패(<한 줄>)
- 아직 안 돌림: <...>

## 환경 (PC 간)

<!-- What is needed to run this branch, by "name" only. Never write the values. -->

- 필요한 .env 키: <KEY_NAME>
- 포트/컨테이너: <...>
