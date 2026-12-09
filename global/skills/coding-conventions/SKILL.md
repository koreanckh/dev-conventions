---
name: coding-conventions
description: 코드를 쓰거나(로그 레벨·테스트 격리 포함) lint·포맷·tsconfig·커밋·스테이징·버전 고정 등 스택 기본값을 정할 때
---

# 코딩 컨벤션

프로젝트에서 코드를 어떻게 쓰는가에 대한 규칙. (도메인/제품 로직 규칙은 여기 넣지 않는다.)
아래 **공통 규칙**은 모든 프로젝트에 그대로 적용되고, **스택별 기본값**은 dev-conventions `project/stacks/<stack>/`의 실제 config 파일을 프로젝트에 두고 시작한다(→ `stack` 파라미터).
스택별 값은 각 스택 폴더 README에 출처와 기준 버전을 기록한다. NestJS는 공식 starter를 기준으로 팀 타입 안전성·포맷 규칙을 더하고, Vite/React·Next.js는 실 프로젝트 config를 기준으로 한다.

## 공통 규칙 (모든 프로젝트에 적용)

### 패키지 매니저 · 워크스페이스
- 패키지 매니저는 `package-manager` 파라미터의 값을 쓴다(node 프로젝트 기본 제안값은 pnpm). `package.json`의 `packageManager` 필드로 버전을 고정한다. 아래 명령 예시의 `pnpm`은 이 파라미터 값으로 바꿔 읽는다.
- 여러 repo를 한 워크스페이스에 둘 때: 각 repo는 독립 Git repo로 취급, 코드 변경은 해당 repo로 `cd` 한 뒤 그 안에서 Git 실행. 루트에서 하위 repo 파일을 `git add` 하지 않는다.
- 도구 버전을 **검사만 하는** 고정값(uv `required-version`, `engines` 등 — 어긋나면 실패할 뿐 설치해 주지 않는 것)은 **모든 개발 장비가 실제 설치 경로로 받을 수 있는 버전**에 맞춘다. 지금 이 장비에 깔린 버전을 기준으로 삼지 않는다. Homebrew처럼 최신 안정판만 주는 경로면 그 안정판이 기준이고, 안정판이 올라가 검사가 깨지면 고정값과 lock을 함께 올린 뒤 모든 장비를 같은 명령(`brew upgrade <도구>`)으로 맞춘다. 정확한 버전을 직접 받아 주는 고정(corepack의 `packageManager`, uv가 내려받는 Python)은 해당하지 않는다(dub, 2026-10-17 — 한 장비에 맞춘 고정을 다른 장비가 받을 수 없었다).
- 새 의존성의 라이선스를 확인하는 프로젝트는 **lock의 전이 의존성까지** 본다. lock을 갱신한 뒤 설치된 배포판의 라이선스 메타데이터(License-Expression·License·classifier)를 전부 훑고, 비어 있거나 `Other`·`UNKNOWN`이면 저장소의 LICENSE 원문을 읽는다(dub, 2026-10-18 — 메타데이터가 빈 전이 의존성 하나가 내부 평가 전용 약관이었다).

### 커밋 메시지 — Conventional Commits
- 형식: `type(scope): 설명`.
- type: `commit-types` 파라미터의 목록. 기본 제안값은 `feat`, `fix`, `chore`, `refactor`, `style`, `docs`, `wip`.
- `wip`은 **세션 중단 커밋 전용**이다(작업 브랜치에 남기고, 짝이 되는 handoff는 `docs-branch`에 따로 올린다) → [작업 인계](../handoff/SKILL.md). 브랜치를 병합할 땐 squash하거나 정식 type으로 다시 쓴다.
- scope는 모듈/기능명 (`feat(notification):`, `fix(auth):`, `refactor(db):`).
- 설명은 한국어 허용. 이슈 참조는 `(#12)` 형태로 뒤에 붙임.
- commitlint로 강제하지 않고 **관례로 유지**한다 (툴 미설치가 기본).

### 스테이징
- **바꾼 경로를 하나씩** 적는다. `git add -A`·`git add .`를 쓰지 않는다 — 검증·빌드가 만든 산출물과 사용자가 두고 간 미추적 파일이 함께 실린다.
- **검증을 돌린 뒤에는 커밋 전에 `git status`를 다시 본다.** 검증 도구가 추적 파일을 고치기도 한다. 내가 바꾸지 않은 변경이 보이면 싣지 말고 원인을 확인한다.
- 왜: 사용자의 미추적 파일과 검증이 만들거나 고친 파일이 커밋에 실렸다(nowhere·mulzipsa, 2026-09-18). 또 새면 권한 `ask`로 올린다.

### pre-commit 훅 — husky + lint-staged
- `.husky/pre-commit`은 `pnpm exec lint-staged` 한 줄.
- 훅 설치는 `package.json`의 `"prepare": "husky"` 스크립트로.
- lint-staged는 변경된 파일에만 `eslint --fix` (+ prettier 있으면 `prettier --write`).
- 코드 편집 **전에** 대상 repo의 `eslint.config.*`/`.prettierrc`를 확인하고 그 포맷 규칙을 따른다(예: `tabWidth`). 설정을 무시하고 커밋하면 리뷰/머지 때 재정렬 diff가 생긴다.
- 훅을 도입한 repo에서 훅 우회(`--no-verify`)는 **금지**.

### 검증 게이트 (코드 변경 시)
- "통과"를 보고하기 전에 `verify`(작은 변경은 `verify-quick`) 파라미터의 명령을 **실제로 실행**하고 결과를 남긴다. 실행 없이 완료 주장 금지.
- TDD 가능한 로직: failing test → 최소 구현 → pass 순서.
- 검사(가드·검증 스크립트의 실패 분기)를 추가하면 **한 번은 일부러 실패시켜** 실패 메시지까지 나오는지 본다. 정상 경로만 돌리면 실패를 알려야 할 코드가 실패할 때만 깨지는 버그가 남는다 — failing test를 먼저 보는 것과 같은 이유다.
- **검사 뒤 커밋은 `&&`로 잇는다** — `;`로 이으면 검사가 실패해도 커밋된다(doume, 2026-12-03). 출력도 **파이프 끝에서 거르지 않는다.** 파이프의 종료 코드는 마지막 명령(`grep` 등)의 것이라, 검사가 실패해도 `| grep … && git commit`이 그대로 돈다. 출력은 파일로 받아 종료 코드로 판단한 뒤 필요한 줄만 보거나(`./scripts/check > <로그> 2>&1 && grep … <로그>`), `set -o pipefail`을 쓴다(dub, 2026-10-18).
- **문서만 바꿨어도 검증을 건너뛰지 않는다.** 문서도 lint·format 대상일 수 있다 — ruff 0.17은 Markdown 안의 Python 코드 블록도 포맷 검사한다(dub, 2026-10-18). 코드 블록을 넣은 문서엔 포맷터를 돌려 두거나, docs를 검사 대상에서 뺄지 프로젝트가 정한다.
- 변경은 작고 검증 가능한 단위로 유지.

### 테스트 격리
- 테스트는 앱의 **기본 state·로그 경로(운영 파일)를 쓰지 않는다.** 테스트 설정(pytest면 autouse fixture)에서 기본 경로를 임시 디렉터리로 돌리고, 테스트가 붙인 로그 핸들러는 끝날 때 닫고 뗀다. 회귀 테스트로 「인자 없이 실행해도 파일 핸들러가 저장소 state 아래를 가리키지 않는다」를 두고, 빈 checkout에서 전체 스위트를 돌린 뒤 운영 디렉터리(`state/` 등)가 생기지 않는지 한 번 본다.
- 왜: 운영 checkout에서 돈 테스트가 운영 로그에 가짜 `ERROR`를 남겨 장애로 오인할 뻔했다(news-compare, 2026-11-09).

### 로그 레벨
- 레벨은 **그 줄을 쓰는 시점의 사건**으로 정한다. 요청의 최종 결과로 정하지 않는다 — 접수 시점엔 결과를 모르고, 실패는 실패한 지점에서 따로 남긴다. 줄끼리는 요청 식별자(trace_id 등)로 잇는다.
- **ERROR** = 우리 시스템이나 외부 의존성이 실패해 사람이 조치해야 하는 일. **WARNING** = 규칙대로 거절한 요청(4xx), 실패했지만 대체 처리로 넘어간 일. **INFO** = 정상 흐름의 주요 사건(요청 접수·상태 변경·완료). **DEBUG** = 항목별 세부(운영에서 꺼진다).
- 클라이언트 입력을 규칙대로 거절한 것은 ERROR가 아니다. 검증 API가 찾아낸 문제(중복 등)는 그 API의 정상 결과라 INFO다.
- 실패를 `print`로 남기지 않는다 — 레벨이 없어 오류 패널·오류 로그 어디에도 안 잡힌다. 예외를 잡고 응답만 돌려주는 곳에는 반드시 로그를 남긴다.
- 운영에서 재현에 필요한 입력값(요청 본문 등)은 DEBUG가 아니라 INFO로 남긴다(비밀값·개인정보는 가린다).
- 레벨을 내리기 전에 **그 레벨을 실제로 누가 보는지** 확인한다. WARNING을 보는 곳이 없으면 조치가 필요한 외부 의존성 실패는 ERROR에 두고, WARNING을 볼 곳을 만드는 일을 to-do로 남긴다 — 기준대로 내렸다가 외부 API 장애를 알아챈 유일한 신호를 잃을 뻔했다.
- 왜: 4xx 거절이 오류 패널을 채워 진짜 오류가 묻혔고, `print`로 남긴 실패는 어디에도 안 잡혔다(회사 Django API, 2026-11-09).

### 주석
- 비즈니스 의도, 불변식(invariant), 큐/멱등성, 결제 시맨틱, 통합 제약 등 **자명하지 않은 부분**에 주석을 단다.
- **남겨둔 주석은 함부로 삭제하지 않는다.**

### 자동 생성물
- `generated` 파라미터에 해당하는 자동 생성 파일(예: 라우트 트리, 스키마 gen 산출물)은 **직접 수정하지 않는다.**

### 들여쓰기 (indent)
- **백엔드는 언어/프레임워크 무관하게 indent 4-space로 통일한다** (Nest/TS든 다른 언어든 백엔드 레이어는 4-space 고정). 포맷터가 있으면 그 값으로 강제한다(예: Prettier `tabWidth: 4`).
- 프론트엔드는 2-space (관례). 왜: 백엔드는 스택이 바뀌어도 코드베이스 전반의 들여쓰기를 한 값으로 유지해 diff·리뷰 노이즈를 없앤다.

### 셸 스크립트
- 변수 바로 뒤에 ASCII가 아닌 글자(한글 등)가 오면 `${var}`로 감싼다(`"${pin}이 없다"`, `$pin이` 금지). 헷갈리면 항상 `${var}`. 왜: macOS 기본 bash 3.2는 한글 첫 바이트까지 변수 이름으로 읽어 값이 빠지거나 `set -u`로 죽는다. Linux bash에선 재현되지 않아 CI가 못 잡는다(dub, 2026-10-16).
- 개발 서버 같은 프로세스를 끌 때 `pkill -f '<패턴>'`을 쓰지 않는다. 포트로 PID를 찾아(`ss -ltnp 'sport = :<포트>'`) 내 uid 프로세스만 끈다. 왜: 에이전트가 도구 셸로 보내면 그 명령줄 자체가 패턴에 맞아 도구 셸이 같이 죽는다(출력 없이 끝난다). 같은 호스트에 다른 uid로 도는 운영 프로세스도 패턴에 걸릴 수 있다(sonmat-lab, 2026-11-03).

## 스택별 기본값 (`stack` 파라미터에 해당하는 `project/stacks/<stack>/`)

실제 config는 산문이 아니라 **파일**로 둔다. 스택별 요약과 함정은 이 폴더의 `stacks/<스택>.md`에 있고, 값은 거기서 링크한 템플릿 파일이 정본이다.
> 출처·기준 날짜·버전은 각 `project/stacks/<stack>/README.md`에 기록한다. 복사 후 설치된 버전에 맞춰 조정하고 `pnpm lint`/`pnpm build`로 한 번 확인한다.

**`stack` 값에 든 스택마다, 그 스택 코드를 쓰거나 config를 정하기 전에 해당 파일을 연다.** 스택이 여럿이면 각각 연다. 목록에 없는 스택(fastify·Godot 등)은 공통 규칙만 따른다.

- NestJS(백엔드) → [stacks/nestjs.md](stacks/nestjs.md)
- React / Vite(프론트 앱) → [stacks/vite-react.md](stacks/vite-react.md)
- Next.js(공개 사이트) → [stacks/next.md](stacks/next.md)
- Flutter → [stacks/flutter.md](stacks/flutter.md)
- Python → [stacks/python.md](stacks/python.md)
- 무빌드(Chrome Extension MV3 등) → [stacks/no-build.md](stacks/no-build.md)

## 알려진 불일치 (정리하면 좋은 것)
- Prettier 설정 파일은 백엔드(api)에만 있음. 프론트(app/web)는 ESLint에만 의존 → repo 간 포맷 규칙 미통일.
- 들여쓰기: 백엔드 4-space는 공통 규칙으로 확정(위 "들여쓰기" 참조, Prettier 강제). 프론트 2-space는 관례일 뿐 포맷터로 강제하지 않음 → 프론트 포맷 강제 여부는 미정.
- commitlint 미설치라 커밋 컨벤션은 관례 의존. 도입한다면 허용 type에 `wip`을 반드시 포함한다 — 빠뜨리면 세션 중단 커밋이 훅에 막히는데 `--no-verify`도 금지라 빠져나갈 길이 없다.

## 필요한 프로젝트 파라미터

- `package-manager` — 커맨드·lockfile·`packageManager` 필드가 전부 이 값에서 나온다. node 프로젝트의 기본 제안값은 pnpm이다.
- `stack` — 어느 `project/stacks/<stack>/` config로 시작했는지. 위 "스택별 기본값"에서 열 파일을 고르는 값이다.
- `commit-types` — 이 저장소에서 쓰는 Conventional Commits type 목록. `wip`이 없으면 세션 중단 커밋도 정식 type으로 쓴다.
- `generated` — 직접 수정하지 않는 자동 생성물 목록.
- `verify` / `verify-quick` — 검증 게이트에서 실제로 실행하는 명령.
