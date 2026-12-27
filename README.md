# dev-conventions

여러 PC(회사/개인)와 여러 에이전트(Claude Code·Codex·Gemini CLI)를 오가도 똑같이 지켜지는 개발 규칙의 **유일한 원본**.

**규칙은 환경에 설치하고, 프로젝트에는 값과 사실만 둔다.** 규칙 본문을 프로젝트로 복사하지 않으므로 드리프트할 복사본이 없다. 설계 근거와 단계별 계획: `docs/specs/2026-09-18-engineering-system-v2.md`.

> **현재 상태:** 설계 §11 **단계 1~5 완료** — 이 PC 설치, 활성 프로젝트 3개(nowhere·bus·mulzipsa) 전환, `/apply-conventions` 스캐폴딩 재작성까지.
> 단계 7(승격 루프) 가동 — 첫 승격: `refactoring-principles`. 남은 것: 단계 6의 다른 PC 검증(**이 전까지 이식성은 미검증**).

## 규칙 목록

강제력 3층 중 **skills** 층. 각 문서의 `description`이 "언제 읽어라" 트리거다.

| 규칙 | 문서 | 요약 |
|---|---|---|
| TODO 관리 | `global/skills/todo-workflow/SKILL.md` | 번호 = **GitHub 이슈 번호**(3자리 zero-pad, 이슈 먼저 발행해 받는다 · 신규 저장소는 `local` 금지) + md(SSOT) → GitHub Issue → Project Status 동시 갱신 + 라벨·Auto-add 셋업 · 이슈는 `--project` 없이 만들고 `item-add`(money-fab, 2026-10-29) · Project 권한은 사람이 일반 터미널에서 받는다(dub, 2026-10-19) · **`local`이면 fetch 뒤 원격·로컬 최대값 +1 · 바로 push · rebase 뒤 번호 중복을 직접 확인**(nowhere, 2026-12-02) · **새 to-do를 만들거나 제안하기 전에 같은 일을 찾는다**(`done/`에만 있으면 새 to-do + `참고`, nowhere, 2026-12-08) · 잡음 표시는 Issue 본문에 반영하지 않는다 · `done/` 이동은 `git mv` 뒤 `git add <새 경로>`(doume, 2026-12-03) · **`손봐야 할 곳` 머리 표시 `(사람)`·`(결정)` — 사용자가 정할 일은 하위 줄 글이 아니라 `(결정)` 항목으로, to-do 없는 결정은 색인 `결정 대기:` 줄 · 안 정해도 끝나는 결정은 `(결정 · 선택)`**(nowhere, 2026-12-18) · 보고는 `#NNN : 제목`으로 시작 · 무거운 항목은 spec/plan 연계 · **날짜 걸린 확인은 `손봐야 할 곳`에 `**확인 YYYY-MM-DD**` 한 형식, 따로 관찰 목록을 두지 않고 `git grep`으로 뽑는다 · 딸린 일 없는 관찰은 제목 머리말 `[관찰]` to-do(라벨 없음 · `대기` · 다음 점검일과 끝낼 조건 필수)**(nowhere 결정 026, 2026-12-08) |
| to-do 단계 판정 | `global/skills/todo-stage/SKILL.md` | 작업 덩어리를 마치고 보고할 때 그 to-do가 **개발 계속·병합 대기·승인 대기·사람 몫·추적·닫기** 중 어디인지 「완료 기준」과 실제 git·PR·운영 상태로 판정해 `단계:` 한 줄로 밝힌다 · 병합 대기·추적·닫기면 **묻지 않고 정리**(확인 줄 방법·기대값 · 미러 · handoff · 잡음 해제 · 병합된 워크트리·로컬 브랜치) · **「남은 일」엔 그 to-do 안의 일만 — 다른 to-do는 이유로만**(nowhere 2026-12-01~14: 「끝났어?」 9번 → 「정리해줘」 8번, 남은 일 섞임 지적 2번) · 남은 개발이 `(결정)` 항목을 기다리면 승인 대기 — 추천안을 붙여 묻는다(2026-12-18) |
| 모아서 병합하기 | `global/skills/merge-pr/SKILL.md` | **작업 세션은 PR까지만, 병합·배포는 병합 세션이** · **열린 PR과 연결된 to-do를 표로 보이고 사용자가 체크박스 창(설명에 수정 내용)에서 고른 것만** · 2~3개를 별도 워크트리에서 `--no-ff`로 합쳐 검사하고 기본 브랜치에 **한 번만** push · PR 본문에 확인 못 한 것·배포 때 할 일을 적는다 · 묻는 것은 PR 고를 때·push 전·배포 전 세 번 · DB 변경은 혼자 · `merge: direct`로 끈다(nowhere, 2026-12-16 — 16일에 빌드 134번, GitHub 무료 한도 77%) · 묶음 PR을 병합하면 상태 줄의 `묶음 #NNN`도 뗀다 |
| 다음 할 일 고르기 | `global/skills/next-work/SKILL.md` | 세션 시작·「다음 추천」·갈래를 마친 뒤 · **`brief.py`가 `origin/<docs-branch>` 기준으로 날짜 걸린 확인·잡음 표시(만료 판정)·진행/대기 to-do·오늘 문서 커밋·최근 2일 병합 안 된 브랜치·이 PC 워크트리를 한 번에 모은다**(python3 · 테스트 동봉) · 같은 PC 세션 목록은 따로 · **하나를 추천**하고 겹치는 갈래는 근거와 함께 보인다 · 추적만 남은 갈래와 `[관찰]`은 후보가 아니다 · **확인일이 있어도 「지금 할 일」이 남은 진행 to-do는 미완 항목을 읽고, 뺀 것은 이유와 함께 답에 적는다**(2026-12-16) · **결정 대기(`(결정)` 항목 · 색인 `결정 대기:` 줄)를 모아 새 to-do 착수보다 앞에 두고 결정마다 추천안을 붙인다 · 대기 to-do는 진행 갈래와 같은 기준으로 견준다**(2026-12-18) · **앞세우는 결정은 정하면 끝나거나 본류 개발이 이어지는 것 — `(결정 · 선택)`·선택 항목은 한 줄로만, 붙은 추천안은 본문 판정과 대조**(nowhere #083, 2026-12-18) · 추천과 같은 파일·설계를 건드리는 to-do가 보이면 `같이 볼 것` 한 줄(묶기는 `/kickoff`) · 상태 줄 `묶음 #NNN`이면 대표 to-do의 신호를 같이 낸다 · **원격을 통째로 fetch**(다른 PC가 push한 작업 브랜치도 신호로) · `병합 대기` 줄에도 신호 · `묶음` to-do는 `/kickoff #NNN`으로 이어 가게 추천 (nowhere 2026-12-06~13: 같은 요청 15번 · 도구 6~12번 · 방법이 매번 달랐다) |
| to-do 묶어서 착수 | `global/skills/kickoff/SKILL.md` | **사용자가 `/kickoff #NNN`으로 부를 때만**(`disable-model-invocation`) · 메인 세션이 PM — 같은 파일·같은 설계·선행 관계인 to-do를 찾아 체크박스 창으로 묶음을 고르게 하고, 계획을 파일로(작업마다 고칠 파일 · 계약은 코드 모양) · **병렬은 파일이 안 겹치고 계약이 고정되고 충분히 크고 따로 확인할 수 있을 때만, 애매하면 순차**(정확도 우선, 2026-12-18) · 잡는 즉시 `진행` · 상태 줄 `묶음 #NNN` · 계획 골격 커밋(빈 브랜치는 신호가 안 난다) · DB 변경은 순차로, PR은 따로 먼저 · 병렬이면 공유 파일만 계약 커밋 · 워커별 워크트리 · 메인이 로컬에서 합침(`parallel.md`) · 계획 리뷰(병렬·새 설계)와 합친 diff 리뷰 한 번(리뷰어에겐 워크트리 경로) · 묶음 하나에 PR 하나 · `merge: direct`면 `병합 대기`를 달지 않는다 · 묻는 것은 묶음·계획 두 번 · **이어 가기·떠나기·묶음에서 빼기·그만두기는 `resume.md`** — 승인 여부와 되돌릴 전 상태는 계획 머리 줄에, handoff `다음 한 수`는 「`/kickoff #NNN`으로 이어 간다」로 시작 · 먼저 낼 DB PR은 옛 코드와 같이 돌아도 깨지지 않는 변경만 · `묶음 #NNN`은 묶음 PR이 병합될 때 뗀다 · **잡기 전에 대표의 개발 항목을 센다 — 확인일·`(사람)`·풀리지 않은 결정·선택 항목·절차 항목을 빼고 0이면 잡지 않는다, 결정이 풀려야 개발이 생기면 결정부터 묻는다 · 상태 줄을 바꾸면 Issue까지 같은 턴에 · 설계 결정은 계획 승인에 묻어 넘기지 않는다**(시범 nowhere #083, 2026-12-18) · **이미 작업 브랜치·계획이 있는 to-do는 그것을 이어 쓴다 · 묶음 후보는 개발할 항목만 — 리뷰·PR·병합은 kickoff 8·9번이 한다**(첫 시범 pagu #003, 2026-12-18) · 첫 판, 시범 뒤 조정(2차 설계 리뷰 15건 반영) |
| 코딩 컨벤션 | `global/skills/coding-conventions/SKILL.md` | 커밋·훅·주석·자동생성물 · **스테이징은 경로를 하나씩**(`git add -A` 금지) · 검사는 일부러 실패시켜 한 번 본다 · 검사 뒤 커밋은 `&&`로(doume, 2026-12-03) · 검증 출력을 파이프로 거르지 않는다 · 문서만 바꿔도 검증 · 검사 전용 버전 고정은 설치 가능한 버전에 · 전이 의존성 라이선스 · 테스트는 운영 로그에 쓰지 않는다 · **로그 레벨 기준**(회사 API, 2026-11-09) · 셸 변수 뒤 한글은 `${var}` · `pkill -f` 금지 · NestJS 본문 한도 · Flutter drift 위젯 테스트 · Python 함정(round·pytest 마커·pydantic·torch, dub) + 스택별 실 config는 `project/stacks/<stack>/` |
| 에이전트 작업 규칙 | `global/skills/agent-workflow/SKILL.md` | lightweight 기본 · 위험 비례 검증 · 병렬 dispatch/워크트리는 승인된 병합 단위에 사용(to-do 묶음 착수는 `/kickoff`) · **문서는 워크트리를 따라가지 않는다** · 공용 clone에서는 브랜치를 바꾸지 않는다(ness, 2026-11-19) · 작업 브랜치는 `origin/<base>`에서 딴다(nowhere, 2026-12-02) · 로컬 병합 뒤 push 전에 병합 결과로 `verify`(doume, 2026-12-03) · **화면이 있는 작업은 디자인을 먼저 정한다**(`design` 파라미터, sonmat-lab, 2026-11-03) · **독립 리뷰는 정해진 때 한 줄로 제안한다**(띄우는 건 승인 후 · 병렬 조사는 요청할 때만 · 평가 시나리오 `evals/`, 2026-11-06) · **설계 승인을 물을 때 설계 리뷰도 제안한다**(spec·새 설계를 담은 plan·결정 기록, `spec-reviewer` · brainstorming builder check를 대신한다, nowhere 2026-12-02) · **리뷰어는 diff·설계 모두 Fable high**(2026-12-02) · 설계 리뷰엔 이유는 빼고 기준(to-do 완료 조건·결정 기록)은 파일로 넘긴다(2026-12-04) |
| 작업 인계 | `global/skills/handoff/SKILL.md` | 브랜치당 1개 · 덮어쓰기 · 한 화면 · 이미 실패한 접근 기록 · **세션 시작 때 열린 handoff 전부와 진행 중 to-do를 훑는다(절차·스크립트는 `next-work`) · `main.md`는 두지 않는다 · 병합 뒤 배포·운영 확인은 to-do `손봐야 할 곳`에**(ness, 2026-12-01) · **세션 시작 때 날짜 걸린 확인도 뽑고, `[관찰]` to-do는 다음 할 일로 추천하지 않는다** · **다음 할 일을 추천하기 전에 다른 세션이 잡았는지 확인한다 — 오늘 그 갈래 문서를 고친 커밋·병합 안 된 브랜치·그 갈래를 기다리는 갈래 · 잡은 갈래엔 잡음 표시(`잡음 MM/DD HH:MM · 세션`, 기다림이면 `· ~끝 시각`), 끝 시각이나 날짜가 지나면 만료, 없으면 커밋·색인·브랜치로 확인**(nowhere, 2026-12-08) · **동시에 도는 하위 갈래는 색인 줄을 나누고, 추천 직전에 fetch·같은 PC 세션 목록도 본다**(nowhere, 2026-12-11) · **작업 브랜치가 아니라 `docs-branch`(기본 main)에 직접 커밋**(브랜치 push가 먼저) · 병합 시 거기서 삭제 · 병합 시점이 없으면 `handoff-unit: todo`(색인 + 갈래 문서, to-do가 닫힐 때 삭제) · **실패 모드: handoff가 기록 저장소가 된다**(nowhere, 2026-10-02) · docs-branch 문서를 고치는 자리(브랜치에서 고쳐 옮기지 않기 · 임시 워크트리는 즉시 제거 · pull 확인 후 커밋, dub·rawtolaw·money-fab · **공용 clone이면 세션 전용 워크트리에서 커밋하고 커밋 직전에 브랜치·스테이징 확인**, ness 2026-11-19) |
| 트랜잭션 관리 | `global/skills/transaction-management/SKILL.md` | 언어/프레임워크 무관 원칙 · 짧은 경계 · 부수효과는 커밋 후 · 낙관적 락·멱등성 · 분산 트랜잭션 지양 |
| 배포 | `global/skills/deployment/SKILL.md` | 이미지 build와 운영 배포 분리 · 불변 태그 · 실행/교체 전략 선택 · secret/healthcheck/롤백·DB migration 경계 · postgres 준비는 `pg_isready` 말고 실제 쿼리로, 기다림엔 상한(rawtolaw, 2026-10-21) · systemd `Type=notify` 유닛은 `uv run` 말고 venv 실행 파일로(money-fab, 2026-11-21) |
| 개발 원칙 모음 | `global/skills/dev-principles/SKILL.md` | 코드 설계 원칙의 색인 — 원칙마다 파일 하나, 해당하는 것만 연다 · 외부 원천 값 해석은 원칙과 예외 목록으로 나눈다(nowhere, 2026-12-27) |
| 리팩토링 원칙 | `global/skills/refactoring-principles/SKILL.md` | 리팩토링은 동작을 안 바꾼다(커밋 분리) · 특성 테스트 먼저 · 공통화 기준은 「같은 이유로 변하는가」 · 갈라진 이유 먼저 읽기 · 멈출 때 · **첫 승격 규칙**(nowhere, 2026-09-18) |
| 하네스 설정 | `global/skills/harness-engineering/SKILL.md` | 지침 < hook/권한 < 환경 계층 · "매번/절대"는 hook·deny로 · 지침 파일은 목차 · 생성/평가 분리 · 권한 3패턴(기본 B) · `.env.*` 광범위 deny 금지 · trust 전엔 프로젝트 allow 무시 · Keychain은 설정 디렉터리별 · 공통 서브에이전트 역할은 전역(`global/agents/`), 반복될 때만 정의 |
| 장시간 작업 | `global/skills/long-running-jobs/SKILL.md` | 중간 저장·재개 · 원본 응답 저장, 파싱 분리 · 빈 항목 섞은 표본 먼저 · 스레드 풀은 첫 예외에서 멈춤 · `PYTHONUNBUFFERED` · 실측 가정은 전 기간 검사 · 공유 서버는 하드 메모리 상한(money-fab, 2026-10-28~29) · 기다리는 반복문은 조건 명령의 오류를 숨기지 않고 상한을 둔다(money-fab, 2026-11-11) |
| 정기 작업의 `claude -p` | `global/skills/claude-headless/SKILL.md` | 구독 로그인이면 `--bare` 금지, 끌 것을 하나씩 끈다 · 입력은 stdin · 저장소 밖 빈 폴더에서 호출 · 스키마로 받고 다시 검사 · systemd엔 절대 경로(money-fab, 2026-11-11) |
| 외부 요청 규율 | `global/skills/external-request-discipline/SKILL.md` | 스크래핑 한정(공식 OpenAPI 제외) · 원천 하나 = 축 하나, 속도·모양을 한 곳에 선언하고 게이트로만 요청 · `Accept` 명시 · 모든 요청에 타임아웃 · 간격 지터는 위로만 · 200 속 차단 문구 검사 · 게이트 거부는 회차 중단 신호 · 수동 스크립트·실측도 같은 게이트(nowhere, 2026-09 · 조건 충족으로 2026-12-02 승격) |
| UI 색 토큰 | `global/skills/ui-color-tokens/SKILL.md` | 색은 역할 토큰 짝(`X`/`on-X`)으로만 · 묶음은 짝을 통째로 · 상태는 투명도로 · 짝 대비·섞임·팔레트 금지 테스트 셋 · 이주 다리의 함정(nskg, 2026-09) |

그 밖의 두 층:

- `global/always-on.md` — 항상 로드되는 소수 규칙(15줄 예산). 잊으면 안 지켜지는데 코드로 강제할 수도 없는 것만.
- `global/enforcement/` — 하네스가 집행하는 권한·hook 실파일. 모델이 우회할 수 없다. 값의 출처와 역수집 기록은 그 폴더 README.

서브에이전트 정의는 `global/agents/`에 둔다(지금은 작성 과정을 모르는 읽기 전용 리뷰어 둘 — diff를 보는 `reviewer`, 설계(spec·새 설계를 담은 plan·결정 기록)를 보는 `spec-reviewer`). **언제** 부를지는 skill이 정하고, 이 파일은 **누가 어떤 도구로** 하는지만 정한다.

## 구조

```
global/                    ── 환경에 설치되는 것 ──
  always-on.md             항상 로드. 15줄 예산
  skills/<name>/SKILL.md   규칙 본문(frontmatter의 description이 트리거)
  skills/<name>/*.md       조건부 보조 파일(스택별 값·일부 저장소 전용 절차 — 본문이 언제 열지 정한다)
  skills/SKILL.template.md 새 skill 골격 (이 repo 안에서만)
  agents/<name>.md         서브에이전트 정의 (설치 시 ~/.claude/agents/에 심링크)
  enforcement/
    claude/                settings.fragment.json · hooks/*.sh
    codex/                 config.fragment.toml
project/                   ── 프로젝트에 스캐폴딩되는 것 ──
  AGENTS.template.md       프로젝트 파라미터 섹션 골격
  decision.template.md     결정 기록 골격 (docs/decisions/NNN-<slug>.md)
  check.template.sh        단일 검증 진입점 골격 (scripts/check)
  handoff.template.md · todo-file.template.md
  stacks/nestjs · vite-react · next    실제 config 파일
install/
  targets                  에이전트별 설치 매핑
  lib/dc_install.py        설치 동작(구역 교체·키 병합·심링크·lock)
  apply-conventions.md     프로젝트 스캐폴딩 커맨드 (파라미터·verify·결정 기록)
bootstrap.sh               PC마다 1회 실행 — 설치/갱신/검사/제거
inbox/                     다른 프로젝트 원자료 → /import-conventions
docs/specs/                설계 문서
AGENTS.md                  이 repo 작업 지침 (CLAUDE.md·GEMINI.md는 얇은 어댑터)
```

## 두 계층의 계약

전역 규칙은 프로젝트마다 달라지는 값을 본문에 적지 않고 **파라미터 이름으로 참조**한다. "pnpm을 쓴다"가 아니라 "`package-manager` 파라미터의 도구를 쓴다".

프로젝트는 그 값을 `AGENTS.md`의 `## 프로젝트 파라미터` 섹션에 둔다(골격: `project/AGENTS.template.md`).

```markdown
## 프로젝트 파라미터

- stack: nestjs + vite-react
- package-manager: pnpm
- verify: ./scripts/check — 완료를 보고하기 전에 실행한다
- generated: src/routeTree.gen.ts — 직접 수정하지 않는다
- issues: github:owner/repo
- decisions: docs/decisions/ — 기존 결정. 뒤집기 전에 읽는다
- handoff: docs/handoff/
- docs-branch: main — handoff·to-do 상태·결정 기록은 작업 브랜치가 아니라 여기에 직접 커밋한다
```

각 줄은 **혼자 읽혀도 뜻이 통하게** 쓴다(값 + 한 구절). 전역 설치가 없는 환경(클라우드 세션·협업자)에서도 `verify` 줄만 보고 무엇을 해야 하는지 알 수 있어야 한다 — 그게 degraded mode를 공짜로 만든다.

## 새 프로젝트에 적용하기

적용할 프로젝트 폴더에서 `/apply-conventions`. 규칙 본문을 복사하지 않고 **프로젝트 계층만 스캐폴딩**한다.

1. 실태 조사(스택·기존 검증 진입점·to-do 번호 체계·자동 생성물·이슈/보드)
2. 기존 `docs/conventions/` 복사본이 있으면 **지우기 전에 드리프트를 건진다** — 복사본에는 그 프로젝트가 덧붙인 내용이 섞여 있다
3. `AGENTS.md`를 파라미터 형태로(프로젝트 고유 내용은 보존)
4. `verify` 진입점 — **이미 있으면 그걸 가리키고**, 없으면 `scripts/check`를 만든다. 지금 통과하는 범위로만
5. 전역과 어긋나는 실태는 `docs/decisions/`에 기록(전역 기본값을 왜 안 쓰는지까지)
6. 복사본 삭제 + 옛 링크 안내 README, 프로젝트 고유 allow
7. `verify` 실행 → 보고. **커밋은 하지 않는다**

코드는 건드리지 않는다. `verify`가 빨간불이면 그건 드러난 사실이고, 고치는 건 별도 작업이다.

## 새 규칙 추가하기

### 방법 A — 원자료 일괄 import (추천)

다른 프로젝트에서 쓰던 규칙을 `inbox/`에 아무 형식으로나 모아두고 이 repo에서 **`/import-conventions`** 실행. 주제별로 분해해 기존 규칙과 대조 후 신규 생성/갱신하고 README 표까지 정리한다. 자세한 건 `inbox/README.md`.

### 방법 B — 하나씩 수동

`AGENTS.md`의 "새 규칙 추가하기" 체크리스트를 따른다. 요약:

1. 어느 층인지 판정(enforcement / always-on / skill).
2. `global/skills/SKILL.template.md`를 복사해 채운다(skill 폴더 안에서 자기완결형: 원칙 + 값 + 주의 + 필요한 파라미터. 특정 조건에서만 필요한 절은 같은 폴더 보조 파일로).
3. 값이 있으면 실파일로(`project/stacks/<이름>/` 또는 `global/enforcement/`) + 폴더 README(출처·기준 버전).
4. 새 파라미터를 쓰면 `project/AGENTS.template.md`를 같은 커밋에서 고친다.
5. 위 "규칙 목록" 표에 한 줄 추가.

## 설치와 제거

PC마다 한 번, 이 repo에서:

```sh
./bootstrap.sh              # 설치/갱신 (멱등 — 두 번 돌려도 결과 같음)
./bootstrap.sh --dry-run    # 바뀔 내용만 출력. 아무것도 쓰지 않는다
./bootstrap.sh --check      # 낡음 검사만. 0=최신, 1=낡음
./bootstrap.sh --copy       # 심링크를 못 쓰는 환경
./bootstrap.sh --uninstall  # lock에 기록된 자기 설치분만 제거
./bootstrap.sh --agent claude   # 한 에이전트만
```

설치 대상은 `install/targets`가 정하고, 실제 동작은 `install/lib/dc_install.py`가 한다. 규칙:

- **설정 디렉터리가 있는 에이전트에만** 설치한다. 없으면 건너뛰고 보고한다(디렉터리를 새로 만들지 않는다).
- skills·agents와 hook은 **심링크/절대경로**로 가리킨다 → `git pull`이 곧 갱신이다. always-on은 대상 파일 안 `<!-- BEGIN dev-conventions -->` 구역만, settings는 **없는 항목만 추가**한다. 기존 항목과 다른 도구의 hook은 건드리지 않는다.
- 덮어쓰기 전에 `<file>.bak-<timestamp>`로 백업한다.
- 설치 기록은 `<config>/.dev-conventions.lock`(repo 경로·설치 위치·commit·설치 표면 해시·설치 해시·mode·추가한 항목). `--uninstall`은 **여기 적힌 것만** 지운다. repo에서 skill·에이전트를 지우거나 이름을 바꾸면 다음 설치가 옛 설치분을 걷어내고, 그 전까지 `--check`가 낡았다고 한다.
- `--check`는 커밋이 아니라 **설치가 그 에이전트에 써 넣는 것의 해시**를 비교한다. 규칙과 무관한 커밋으로는 낡았다고 하지 않고, 재설치가 필요한 변경이면 커밋 전에도 낡았다고 한다. link 모드에서 skill·에이전트 정의의 **내용**만 바뀐 건 심링크로 이미 반영돼 있으므로 낡음이 아니다 — 추가·삭제·이름 변경, always-on, settings 조각, command, (`pointer_index` 에이전트의) skill description이 바뀌면 낡음이다. 설치 해시가 없는 옛 lock은 설치 표면 전체 해시로 판단한다(한 번 재설치하면 새 기준으로 바뀐다).
- **계정 프로필은 PC마다 처음 한 번만 따로 설치한다.** 회사/개인 계정을 나눠 쓰면 설정 디렉터리도 나뉜다. 처음엔 프로필마다:

  ```sh
  ./bootstrap.sh                                                   # 기본 프로필 전부
  CLAUDE_CONFIG_DIR=~/.claude-personal ./bootstrap.sh --agent claude
  CODEX_HOME=~/.codex-personal         ./bootstrap.sh --agent codex
  ```

  그다음부터는 `./bootstrap.sh` 한 번이 **이 PC에서 설치한 프로필 전부**를 갱신하고, `--check`도 전부 검사한다. 프로필 목록은 머신마다 다르므로 저장소에 적지 않는다. bootstrap이 기본 디렉터리 이름으로 시작하는 형제 디렉터리(`~/.claude*`, `~/.codex*`)를 훑어서:
  - 그 디렉터리에서 쓴 lock이 있다 → 함께 갱신·검사한다. 그 프로필을 설치할 때의 mode(link/copy)를 따른다.
  - lock이 없다 → 설치하지 않고 실행할 명령을 한 줄로 알린다. `~/.claude-backup`처럼 이름만 맞는 디렉터리일 수 있어서, 처음 한 번은 사람이 고른다.
  - 다른 디렉터리의 lock이 들어 있다(설정 디렉터리를 통째로 복사한 백업) → 건드리지 않고 알린다.

  `--uninstall`은 지정한 프로필에서만 지운다. 이름 패턴 밖 경로(예: `~/work/claude-config`)는 훑지 못하므로 그런 프로필은 계속 환경 변수를 붙여 따로 돌린다. 프로필끼리 `skills`·`commands`를 심링크로 공유하면 그쪽은 자동으로 "최신"이 되고 각자 파일(`settings.json`·`config.toml`)만 병합된다. lock은 프로필마다 생긴다.

`--uninstall`이 되돌리지 못하는 것: 설치할 때 **관리 구역으로 대체된 옛 수기 섹션**(예: `~/.codex/AGENTS.md`의 `## Superpowers policy`). 그 내용은 같은 자리의 `.bak-*` 파일에 있다.

## 이동성

- 이 repo를 public으로 두면 새 PC는 clone 후 `./bootstrap.sh` 한 번으로 같은 상태가 된다(스크립트·비밀정보 없음). 의존성은 bash·git·python3뿐이다.
- 설치는 **가리킬 수 있으면 가리킨다**: skills와 hook은 심링크, always-on은 대상 파일 안 관리 구역만 교체, settings는 키 단위 병합. 복사 표면적이 `프로젝트 수 × 문서 수`에서 `환경 수 × 1`로 줄어든다.
- 전역 설정 파일을 직접 고치지 않는다. 고칠 일이 생기면 이 repo를 고치고 재설치한다.
