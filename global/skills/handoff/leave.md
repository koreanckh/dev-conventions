# 떠날 때 — 세션 종료 · 자리 이동 · 다른 에이전트에 넘김

[작업 인계](SKILL.md)의 보조 파일이다. 원칙과 잡음 표시 형식은 본문에 있다.

1. **작업물을 먼저 브랜치에 커밋·push한다.** `git add -A`는 쓰지 않는다 — 손을 떼는 시점은 `.env`·덤프·로그가 가장 많이 굴러다니는 순간이다.
   ```sh
   git status                                    # 의도치 않은 파일이 섞였는지 먼저 본다
   git add <바꾼 경로들>
   git commit -m "wip: <한 줄 요약>"
   git push -u origin <branch>
   git rev-parse --short HEAD                    # 이 sha를 handoff 헤더에 적는다
   ```
2. **handoff를 갱신해 `docs-branch`에 올린다**(덮어쓰기 + 낡은 내용 삭제). 워크트리에서 작업 중이면 파일은 main이 체크아웃된 원래 clone 쪽에 쓴다 — 워크트리에서 브랜치를 갈아타지 않는다. 그 clone을 다른 세션도 쓰고 있으면 거기서 커밋하지 않는다 → [docs-branch-edit.md](docs-branch-edit.md). 이때 이 세션의 잡음 표시를 지운다 — 다음 세션이 이어받으면 그 세션이 다시 찍는다.
   ```sh
   MAIN=<main이 체크아웃된 경로>                   # 워크트리를 안 쓰면 현재 저장소
   git -C "$MAIN" pull --rebase                  # 다른 브랜치의 handoff가 먼저 올라와 있을 수 있다
   #   "$MAIN"/docs/handoff/<브랜치명>.md 를 쓴다
   git -C "$MAIN" add docs/handoff/<브랜치명>.md
   git -C "$MAIN" commit -m "docs(handoff): <브랜치명> <한 줄 요약>"
   git -C "$MAIN" push
   ```
   PR까지 올리고 떠나는 것이면 `다음 한 수`를 `PR #N 병합 대기`로 적는다 → [todo-stage](../todo-stage/SKILL.md)의 「정리 — 병합 대기」.
3. 워크트리에서 작업 중이었다면 브랜치가 실제로 push됐는지 확인한다(`git log origin/<branch>..<branch>`가 비어야 한다). 워크트리 디렉터리 자체는 다른 PC에 따라가지 않는다.
