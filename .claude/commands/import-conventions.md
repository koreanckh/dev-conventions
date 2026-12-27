---
description: inbox/의 원자료를 분석해 이 repo 규칙 문서로 정규화/갱신한다
---

# /import-conventions $ARGUMENTS

`inbox/`에 모인 다른 프로젝트 원자료(규칙 메모·config·스니펫)를 분석해서, 이 repo 패턴에 맞는 규칙 문서로 만들거나 **기존 문서를 갱신**한다. 원자료를 그대로 복붙하지 말고 이 repo 문체·구조로 다시 쓴다.

먼저 `AGENTS.md`의 "새 규칙 추가하기" 체크리스트와 `global/skills/SKILL.template.md`를 기준으로 삼는다.

## 절차

1. **원자료 수집** — `inbox/` 아래 모든 파일을 읽는다(`inbox/README.md`, `inbox/processed/`는 제외). `$ARGUMENTS`로 경로가 주어지면 그 파일/폴더만.
2. **주제 분해** — 내용을 규칙 주제 단위로 쪼갠다(1주제=1규칙). 한 파일에 여러 규칙이 섞여 있으면 나눈다.
3. **층 판정 + 중복 검사 (중요)** — 각 주제를 설계 §4 Q2로 층(enforcement / always-on / skill)부터 정하고, 기존 `global/skills/*/SKILL.md`와 대조한다.
   - 이미 다루는 주제면 → 해당 문서를 **갱신**한다. 중복 문서를 새로 만들지 않는다.
   - 값이 충돌하면(예: 들여쓰기 2 vs 4) 임의로 덮지 말고 "주의 / 알려진 불일치"에 남기거나 사용자에게 확인.
   - 새 주제면 → `cp global/skills/SKILL.template.md global/skills/<이름>/SKILL.md`로 신규 생성.
   - **코드 설계 원칙이면 새 skill을 만들지 않는다.** `global/skills/dev-principles/`에 파일 하나로 더하고, 그 `SKILL.md`의 표와 `description`에 여는 때를 한 줄씩 더한다. always-on 후보로 올리지 않는다(`AGENTS.md` 「새 규칙 추가하기」 1번).
   - always-on 후보면 `global/always-on.md`의 15줄 예산 안인지 먼저 따진다. 넘으면 skill로 내린다.
   - skill에 넣을 땐 **그 skill이 얼마나 자주 열리나**를 따진다. 자주 열리면 한 줄로 넣고 사건 경위는 프로젝트명·날짜로만 남긴다. 특정 조건에서만 필요하면 같은 폴더 보조 파일로 보낸다(`AGENTS.md` 「자기완결형」). 원자료에 없는 일반화(관찰 안 된 변형·대안)는 넣지 않는다(2026-12-09).
4. **값/설정 분리** — config 같은 실값은 산문 말고 실파일로(스택 config는 `project/stacks/<이름>/`, 권한·hook은 `global/enforcement/`). 원자료가 실제 config면 byte-identical 스냅샷 + 폴더 `README.md`(출처·기준 날짜/버전).
   - 프로젝트마다 달라지는 값은 **파라미터 이름으로 참조**하고, 새 키면 `project/AGENTS.template.md`를 같은 커밋에서 고친다.
5. **패턴 준수** — 각 문서: frontmatter(`name`·`description`은 "언제 읽어라" 트리거) + 템플릿 섹션 순서 + 맨 아래 "필요한 프로젝트 파라미터".
6. **인덱스 갱신** — skill을 새로 만들었거나 다루는 범위가 바뀌었을 때만 `README.md` "규칙 목록" 표에 한 줄을 더하거나 고친다. 규칙 한 줄을 고친 것은 표에 적지 않는다. 별도 포인터 목록은 없다 — skill의 `description`이 인덱스다.
7. **원자료 정리** — 처리한 파일을 `inbox/processed/<YYYY-MM-DD>/`로 이동한다(삭제 금지).
8. **리포트** — 신규 생성 / 갱신 / 사용자 판단이 필요한 충돌을 목록으로 요약.

## 원칙

- 주제 분류나 중복 판단이 애매하면 **진행 전에 사용자에게 확인**한다.
- 원자료를 그대로 옮기지 않는다 — 원칙만 추리고 값은 파일로 분리한다.
- **커밋은 주제(규칙)마다 한다**(always-on). push와 `./bootstrap.sh` 재설치 앞에는 묻는다.
