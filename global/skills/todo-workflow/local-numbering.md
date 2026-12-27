# `todo-numbering: local`일 때 번호 잡기

[TODO 관리](SKILL.md)의 보조 파일 — `todo-numbering: local`인 저장소에서 to-do 번호를 잡기 전에 연다.


저장소가 번호를 매기므로 [create.md](create.md) 2~4번의 「GitHub가 준 번호」 자리를 아래로 바꾼다. 번호는 **원격 `docs-branch`에 push돼야 확정**된다. 로컬 `docs-branch`의 마지막 번호 +1로 잡고 커밋만 해 두면 그사이 다른 세션이 원격에 같은 번호를 올린다(nowhere, 2026-12-02 — 겹친 번호가 PR 직전에야 드러나 13곳을 고쳤다).

1. **잡기 직전에 fetch하고, 원격과 로컬 양쪽 최대값 +1을 쓴다.** 로컬만 보면 먼저 push된 번호를, 원격만 보면 아직 push 안 된 로컬 번호를 놓친다. `done/`까지 본다(번호는 재사용하지 않는다).
   ```sh
   git fetch origin                              # main = docs-branch
   MAX=$(for ref in origin/main main; do git ls-tree -r --name-only "$ref" -- docs/to-do/; done \
     | sed -n 's#.*/\([0-9][0-9]*\)-[^/]*\.md$#\1#p' | sort -n | tail -1)
   NNN=$(printf '%03d' $((10#${MAX:-0} + 1)))   # 10#: 008·009를 8진수로 읽지 않게
   ```
2. **to-do 커밋을 바로 `docs-branch`에 push한다.** 그 전엔 번호를 브랜치명·코드 주석·이슈 제목에 싣지 않는다 — 퍼진 뒤에 겹치면 고칠 곳만 는다.
3. **push가 거절되면 `pull --rebase` 뒤 번호 중복을 직접 본다.** 파일명이 달라(`167-a.md`·`167-b.md`) rebase는 충돌 없이 끝난다. 겹치면 **나중에 push하는 쪽이 번호를 바꾼다.**
   ```sh
   git ls-tree -r --name-only HEAD -- docs/to-do/ \
     | sed -n 's#.*/\([0-9][0-9]*\)-[^/]*\.md$#\1#p' | sort | uniq -d   # 출력이 있으면 겹친 번호
   ```

여러 세션이 같은 clone을 쓰면 그 체크아웃에서 커밋·rebase하지 않는다 → [작업 인계](../handoff/docs-branch-edit.md)의 "`docs-branch` 문서를 어디서 고치나"(세션 전용 워크트리). 위 명령은 그 워크트리에서도 그대로 돈다(`main`은 공용 clone의 로컬 브랜치를 가리킨다).
