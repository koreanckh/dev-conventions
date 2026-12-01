# 후보 1건 — ness #186을 닫으며 관찰 (2026-12-01)

## 세션 시작 때 「현재 브랜치 handoff」가 아니라 「열린 handoff 전부 + 진행 중 to-do」를 본다

관찰:

- 사용자 증언: 다른 개발 환경에서는 main만 받아 작업을 시작한다. 그래서 브랜치 handoff를 제대로 확인하지 않았고, 결국 handoff를 `main.md` 하나로 몰았다.
- 그 결과로 보이는 파일: baikal `docs/handoff/main.md` 79줄(한 화면 50줄 상한 초과), zitadel `docs/handoff.md` 단일 파일. 병합 시점이 없는 `main.md`는 지울 때도 없어서, 규칙이 경고하는 「기록 저장소로 커짐」 쪽으로 간다.
- 원인은 파일 위치가 아니라 읽는 규칙이다. 브랜치 handoff는 이미 docs-branch에 있어서(`docs/handoff/<브랜치>.md`) main만 받아도 내려온다. 그런데 시작 규칙이 「현재 브랜치의 handoff를 읽는다」라서, main에서 시작하면 옆 파일을 열지 않는다.
  - `global/always-on.md:10`, `global/skills/handoff/SKILL.md:20`
  - 같은 문서 「도착할 때」 2번은 「지금 굴러가는 작업 목록이 궁금하면 `ls docs/handoff/`」를 선택으로만 둔다.
- 같은 세션에서 겹친 문제: ness 완료 기준은 병합 → 수동 배포 → 운영 확인이다. #186은 병합·배포 뒤 「오늘 밤 스케줄러 실행 확인」이 세션을 넘겨 남았다. 그런데 브랜치 handoff는 병합 때 지우므로, 인계가 가장 필요한 병합 뒤 단계에 handoff가 없다. 상태의 정본인 to-do에는 남아 있지만, 시작 규칙이 to-do를 보라고 하지 않는다.

승격안:

1. 시작 규칙을 「`handoff` 디렉터리의 열린 문서 전부(파일 이름·갱신·다음 한 수)와 `상태: 진행`인 to-do를 본다. 그중 현재 브랜치 문서를 먼저 연다」로 바꾼다. always-on 10줄과 handoff SKILL 20줄, 「도착할 때」 2번을 함께 고친다.
2. 지침이 아니라 hook으로 집행한다(「매번 X하면 Y」 류). 프로젝트에 `scripts/session-brief`를 두고 `SessionStart` hook이 부른다.
   - 스크립트는 `git fetch`를 짧게 시도한 뒤 `origin/<docs-branch>` 기준으로 읽고, 로컬이 뒤처졌으면 「pull 필요」를 함께 낸다.
   - hook이 없는 도구(Codex 등)는 AGENTS.md 한 줄로 같은 스크립트를 부르게 한다.
   - 열린 문제: 전역 hook 하나로 할지(AGENTS.md의 `handoff`·`todo`·`docs-branch` 파라미터를 읽어서), 프로젝트별 스크립트로 둘지.
3. 「병합하면 지운다」는 그대로 둔다. 병합 뒤 배포·운영 확인처럼 세션을 넘기는 일은 to-do의 `손봐야 할 곳`에 확인 방법까지 적는다. 1번 덕분에 이것도 시작 화면에 뜬다. `main.md` 같은 지울 때 없는 handoff는 두지 않고, main 직접 작업도 to-do로 받는다.

재사용 이유: 여러 PC·여러 도구에서 main만 받아 시작하는 저장소는 모두 같은 이유로 `main.md`로 몰린다(baikal·zitadel에서 이미 일어났다). 병합 뒤 배포·확인을 완료 기준에 넣은 프로젝트(ness 등)는 병합 뒤 인계 공백도 같이 겪는다.

적용 대기: ness는 `handoff` 파라미터가 아직 미정이다(AGENTS.md). 전역 규칙이 정해지면 그에 맞춰 ness에 `handoff: docs/handoff/`와 session-brief를 둔다.

## 처리 (2026-12-01)

- 승격안 1: always-on 「세션 시작 시」 줄과 handoff 원칙을 「`docs-branch`의 열린 handoff 전부 + `상태: 진행` to-do를 훑고 현재 브랜치 문서부터」로 바꿨다. 「도착할 때」는 순서를 바꿨다 — 이어받을 브랜치를 목록을 보고 고르므로, 훑기(`git ls-tree` · `git grep -F '**상태:** 진행'`)가 `git switch`보다 먼저다. 두 명령은 ness(to-do)·baikal(handoff)에서 실제로 돌려 확인했다. handoff `description`에 「세션을 시작해 이어받을 작업을 고를 때」를 더했다.
- 승격안 2(hook): 사용자 판단으로 **보류** → `inbox/held-session-brief-hook.md`. 원인이 규칙을 잊은 게 아니라 규칙 내용이었으므로 내용만 고쳤다.
- 승격안 3: 「병합하면 지운다」는 그대로 두었다. handoff 원칙에 「`docs-branch` 자체의 handoff(`main.md`)는 만들지 않는다」를 넣고, 「병합할 때」 2·4번에 병합 뒤 단계가 남으면 to-do를 `진행`으로 두고 `손봐야 할 곳`에 확인 방법까지 적게 했다.
- 근거 확인: baikal `docs/handoff/main.md` 79줄, zitadel `docs/handoff.md` 53줄(2026-12-01 실측).
