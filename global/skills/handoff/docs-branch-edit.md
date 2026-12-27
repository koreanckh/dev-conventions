# `docs-branch` 문서를 어디서 고치나

[작업 인계](SKILL.md)의 보조 파일 — 작업 브랜치·워크트리에 있거나, 장기 실행이 작업 트리를 읽고 있거나, 여러 세션이 같은 clone을 쓰는 동안 handoff·to-do·결정 기록을 고칠 때 연다. 모든 `docs-branch` 커밋에 붙는 두 규칙(커밋 직전 확인·`pull` 확인)은 본문 「`docs-branch` 문서를 커밋할 때」에 있다.


브랜치 작업 중에도 handoff·to-do·결정 기록을 고칠 일은 자주 생긴다. **고칠 자리를 브랜치 작업을 시작할 때 먼저 정한다** — 장기 실행을 걸기 전이면 더욱.

- **기본 배치: 원래 clone = `docs-branch`, 작업 브랜치 = 워크트리.** 문서는 원래 clone에서 고친다([leave.md](leave.md) 2번). 워크트리를 쓰지 않으면 브랜치 코드를 먼저 커밋하고 `docs-branch`로 전환해 고친 뒤 돌아온다.
- **작업 브랜치 체크아웃에서 고쳐 옮기지 않는다**(`stash` → `switch` → `stash pop`). 브랜치는 `docs-branch`의 문서 커밋을 받지 않아 그쪽 사본은 갈수록 낡고, 먼저 올라간 행과 같은 자리에서 충돌한다(dub, 2026-10-18).
- **원래 clone이 작업 브랜치에 있고 장기 실행 프로세스가 그 작업 트리를 읽고 있으면 체크아웃을 바꾸지 않는다** — 다음 단계 프로세스가 import에 실패한다. 이때는 `docs-branch`를 임시 워크트리로 띄워 커밋·push하고, **끝나는 즉시 `git worktree remove`**한다. 남겨 두면 원래 clone에서 `git switch main`이 막히고(한 브랜치는 한 워크트리에만 체크아웃된다), 세션 작업 디렉터리가 임시 경로에 남는다(dub 2026-10-19, rawtolaw 2026-10-21).
- **여러 세션이 같은 clone을 쓰면 그 clone의 HEAD·인덱스를 믿지 않는다.** 다른 세션이 언제든 브랜치를 바꾸거나 파일을 스테이징해 둘 수 있어, 위 기본 배치(「문서는 원래 clone에서 고친다」)가 깨진다 — 다른 세션이 스테이징해 둔 파일이 내 to-do 커밋에 실려 그 세션의 브랜치로 갔다(ness, 2026-11-19). 이 경우 `docs-branch` 문서는 **그 세션 전용 워크트리**에서 고친다. `git worktree add --detach <scratchpad>/<repo>-docs origin/<docs-branch>`로 띄우고, 고치기 전에 `git pull --rebase origin <docs-branch>`, push는 `git push origin HEAD:<docs-branch>`. 브랜치를 체크아웃하지 않으므로(detached) 다른 체크아웃의 `git switch`를 막지 않아 세션 동안 두고 써도 된다 — 세션이 끝나면 `git worktree remove`.
