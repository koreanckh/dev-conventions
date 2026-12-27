# 도착할 때 — 넘겨받은 작업을 이어받는다

[작업 인계](SKILL.md)의 보조 파일이다. 원칙과 잡음 표시 형식은 본문에 있다.

1. **열린 작업을 훑고 이어받을 갈래를 고른다 → [next-work](../next-work/SKILL.md).** 그 skill의 `brief.py`가 `docs-branch` 기준으로 열린 handoff·진행 to-do·날짜 걸린 확인·잡음 표시·오늘 커밋·병합 안 된 브랜치를 한 번에 모은다 — 지금 체크아웃과 상관없다. 다른 세션이 잡은 갈래를 가려내는 기준([본문](SKILL.md)의 원칙)과 답 형식도 거기 있다. 갈래를 고르면 바로 잡음 표시를 찍어 `docs-branch`에 push한다. 로컬 `docs-branch`가 `origin`보다 뒤처졌으면 pull부터 한다.
2. ```sh
   git switch <branch> && git pull
   ```
3. 그 브랜치의 handoff를 읽는다. **브랜치가 아니라 `docs-branch`에 있다** — 브랜치를 체크아웃한 상태면 `git show origin/main:docs/handoff/<브랜치명>.md`. `먼저 읽을 것`에 걸린 문서를 이어서 연다.
4. 워크트리가 필요하면 handoff 헤더의 명령으로 복원한다: `git worktree add <경로> <branch>`.
5. `검증 상태`의 마지막 명령을 **다시 돌려** 베이스라인을 확인한다. 다른 PC에서 통과했다는 기록을 그대로 믿지 않는다.
6. 이어서 작업하고, 손을 뗄 때 [leave.md](leave.md)로 돌아간다.
