---
name: todo-workflow
description: TODO/백로그를 만들거나 새로 만들자고 제안하거나 상태를 바꿀 때, 해결이 아니라 날짜가 되면 확인하거나 지켜볼 일(관찰)을 남길 때, 또는 무거운 항목을 spec/plan으로 올릴지 판단할 때
---

# TODO 관리 워크플로

`todo` 파라미터 디렉터리의 md 파일(SSOT) + GitHub Issues(미러) + Projects 보드로 to-do/백로그를 관리하는 규칙. **번호는 GitHub 이슈 번호를 그대로 쓴다**(3자리 zero-pad: 이슈 `#7` → `#007`). 한 항목에 번호가 두 개 존재하지 않게 하려는 것이다.
에이전트는 TODO 작업을 수행하는 같은 흐름에서 **md → Issue → Project** 순서로 세 곳을 함께 갱신한다.
프로젝트마다 달라지는 값(`issues`·`board`·`todo`)은 맨 아래 "필요한 프로젝트 파라미터"에서 읽는다. 아래 예시의 `docs/to-do/`는 `todo`의 기본값이고, `<owner/repo>`는 `issues`의 값이다.

## 원칙

- **SSOT = repo 안의 md 파일** (`todo` 디렉터리). GitHub Issues는 칸반/Projects용 **미러**일 뿐이다.
- **1 주제 = 1 파일 = 1 이슈.** 관련된 것끼리 묶고, 서로 `참고` 링크로 연결한다.
- **번호 = GitHub 이슈 번호**(`todo-numbering: issue`, 기본값). 직접 배정하지 않는다. 이슈를 먼저 만들어 GitHub가 준 번호를 3자리 zero-pad해서 쓴다(이슈 `#7` → `#007`). 이슈 번호는 PR과 시퀀스를 공유하므로 **미리 예측하지 않는다** — `todo` 디렉터리의 마지막 번호 +1로 찍으면 경쟁 상태로 어긋난다.
- 번호는 파일명(`007-<주제>.md`), 문서 제목(`# TODO #007: <제목>`), GitHub 이슈 제목(`[ #007 ] <제목>`)에 동일하게 기록한다. zero-pad는 파일 정렬용이고, 1000번을 넘으면 자릿수는 자연스럽게 늘어난다(`1004-<주제>.md`).
- 번호는 듬성듬성해진다(PR이 사이 번호를 가져간다). 연속이 아닌 게 정상이며 빈 번호를 메우지 않는다. 완료 항목의 번호도 재사용하지 않는다(GitHub가 보장).
- **`todo-numbering: local`은 기존 저장소의 잔존 예외다.** 그 저장소는 to-do 번호를 자체 배정하고 이슈 번호와 다르며, 이유가 `decisions`에 있다. 두 번호를 md의 `이슈:` 줄로 잇고, 어느 쪽 번호를 말하는지 항상 밝힌다. **신규 저장소에는 `local`을 쓰지 않는다** — 한 항목에 번호가 둘이면 대화에서 어느 번호인지 매번 되묻게 된다(2026-09-19 확정). 번호 잡는 법은 [local-numbering.md](local-numbering.md).
- **2026-08-19 이전에 만든 항목은 번호가 이슈 번호와 어긋날 수 있다.** 소급해서 다시 번호를 매기지 않는다(파일명·이슈 본문·상호 링크가 전부 깨진다). 기존 항목은 그대로 두고 신규 항목부터 일치시킨다.
- **사용자에게 보고할 때 번호만 쓰지 않는다.** to-do를 언급하는 답변은 맨 위에 `#007 : <제목>` 한 줄을 먼저 적고 본문으로 들어간다. 번호만 적힌 보고는 받는 사람이 파일이나 이슈를 열어야 무슨 일인지 안다. 여러 건이면 한 줄씩 나열한다.
- **md 상태 갱신은 `docs-branch`에 직접 커밋하고, 작업 브랜치에서는 `todo` 디렉터리를 건드리지 않는다** — Issue·Project는 이미 브랜치 밖에 있어 md만 병합을 기다리면 세 곳이 어긋난다 → [작업 인계](../handoff/SKILL.md).
- 최상위 `todo` 디렉터리엔 **남은 일만** 둔다. 완료되면 그 아래 `done/`으로 이동한다(날짜는 파일명이 아니라 파일 안에).
- 예정에 없던 후속 작업이 생기면 그 자리에서 새 to-do(md + 이슈)로 남긴다. 만들거나 제안하기 전에 같은 일이 이미 있는지부터 찾는다(→ 아래 워크플로 0번).
- 매 작업마다 **md, Issue 본문/라벨/열림 상태, Project 소속/Status를 같은 턴에** 최신 상태로 유지한다. 잡음 표시만 예외다(→ 아래 "spec/plan 연계").
- Issue 라벨과 Project의 `Status` 필드는 별개다. Auto-add는 Issue를 Project에 넣을 뿐 `status:*` 라벨을 `Todo / In Progress / Done`으로 자동 변환하지 않는다.
- Issue repo와 Project owner/number/title은 `issues`·`board` 파라미터에 실제 값으로 적는다. 에이전트가 Project를 이름으로 추측하게 두지 않는다.
- **완료 기준은 프로젝트마다 명시적으로 정한다.** 예: "`dev` 브랜치 머지 + `origin/dev` 푸시까지"를 완료로 보고 main 머지/운영 배포는 to-do 라이프사이클과 분리. 완료 처리 시 md 표기("머지 대기" 등)를 믿지 말고 **실제 git 상태로 검증**한다(예: `git log origin/dev..dev`가 비었는지).

## to-do md 파일 템플릿

`<todo>/<NNN>-<주제>.md`(`NNN` = 이슈 번호). 아래 골격이 정본이고, 복사해 쓸 실파일은 dev-conventions `project/todo-file.template.md`다. 템플릿 파일 자체는 `todo` 디렉터리에 두지 않는다(최상위엔 남은 일만).

```markdown
# TODO #000: <제목>    # 관찰만 하는 to-do면 `[관찰] <대상>`

- **번호:** #000 (= GitHub 이슈 번호, 3자리 zero-pad)
- **상태:** 대기 | 진행 | 완료 (YYYY-MM-DD)
- **이슈:** [<owner/repo>#N](https://github.com/<owner/repo>/issues/N) (미러 / 이 파일이 SSOT)
- **등록일:** YYYY-MM-DD
- **우선순위:** 상 | 중 | 하 (+한 줄 근거)

## 배경        # 왜 이 일이 생겼나
## 문제        # 구체적 시나리오 / 재현
## 손봐야 할 곳  # - [ ] 체크박스 액션들 (파일 경로 포함) · 날짜가 되면 볼 일은 - [ ] **확인 YYYY-MM-DD** <무엇> — <방법> · 사람 몫은 (사람), 사용자가 정할 일은 (결정) · 안 정해도 끝나면 (결정 · 선택)
## 참고        # 관련 파일, 연관 to-do 링크
```

**`손봐야 할 곳` 항목의 머리 표시** — 에이전트가 지금 할 수 없는 항목은 체크박스 바로 뒤에 표시를 단다. `next-work`가 이 표시를 읽어 「지금 할 일」에서 뺀다.
- `(사람)` — 사람만 할 수 있는 일(로그인·결제·콘솔 버튼·폰 확인).
- `(결정)` — 사용자가 정해야 이어갈 수 있는 일. `- [ ] (결정) <정할 것> — 안: … · 추천: <안>(근거)`. 정해지면 `[x]`로 바꾸고 결정과 날짜를 붙인 뒤, 그 결정으로 생긴 할 일은 새 줄로 단다. 「사용자 결정 대기」를 하위 줄 글로만 적으면 「지금 할 일」로 세어져 막힌 줄을 모른다(nowhere 2026-12-18 #199).
  - **정하지 않아도 그 to-do가 끝나는 결정은 `(결정 · 선택)`으로 단다** — 본문이 선택 항목으로 적었거나 원인·목표 후보에서 내린 갈래의 결정이다. `(결정)`만 달면 next-work가 최우선 후보로 읽고 kickoff가 개발거리로 센다(nowhere #083 2026-12-18). 선택 결정은 `brief.py`가 결정 대기 맨 뒤에 `(선택)`으로 낸다.
- to-do가 없는 결정(닫힌 to-do에서 남은 판단 등)은 handoff 색인의 표 밖에 `- 결정 대기: #NNN <정할 것>` 한 줄로 둔다. 정해지면 지우고, 할 일이 생기면 새 to-do로 만든다.

## 워크플로 (순서 중요)

0. **같은 일이 이미 있는지 먼저 찾는다.** `todo` 디렉터리(`done/` 포함)와 열린 handoff 전부(색인·갈래 문서 — 결정 대기로 올려 둔 항목까지)에서 같은 문제를 grep한다. 열린 항목에 있으면 새로 만들지 않고 그 항목에 붙인다. `done/`에만 있으면 다시 열지 않고 새 to-do를 만들어 `참고`에 그 번호를 건다 — 닫힌 항목의 완료 기록은 그대로 둔다. 사용자에게 새 to-do를 제안하기 전에도 같다(nowhere, 2026-12-08 — 이미 handoff 색인에 결정 대기로 올라 있던 일을 새 to-do로 제안했다).

번호를 GitHub에서 받아와야 하므로 **이슈를 먼저 만든다.** 내용의 SSOT는 여전히 md이고, GitHub가 맡는 건 발번뿐이다. 아래 1~4는 **같은 턴에 끝낸다** — `draft-` 파일이 커밋에 남으면 안 된다.

1. **초안 작성** — `docs/to-do/draft-<주제>.md`에 템플릿대로 내용을 채운다. 번호 자리(`#000`)와 `이슈:` 줄은 비워둔다.
2. **이슈 생성 → 번호 획득 → Project에 넣기** — 제목엔 아직 번호를 넣지 않는다(번호를 모르는 상태다). `--project`는 쓰지 않고 만든 뒤 `item-add`로 넣는다(→ 아래 "매 작업에서 에이전트가 확인할 것").
   ```sh
   # Project 권한이 없으면 사람에게 먼저 받게 한다 → github-setup.md
   URL=$(gh issue create --repo <owner/repo> \
     --title "<제목>" \
     --body-file docs/to-do/draft-<주제>.md \
     --label "status:대기" --label "priority:<상|중|하>")
   N=${URL##*/}                  # 이슈 번호 (예: 7)
   NNN=$(printf '%03d' "$N")     # 파일·문서 표기 (예: 007)
   ITEM=$(gh project item-add <project-number> --owner <project-owner> \
     --url "$URL" --format json --jq .id)   # Status를 바꿀 때 이 id를 그대로 쓴다
   ```
3. **번호 확정** — 파일을 rename하고 md 안의 번호를 채운다.
   ```sh
   mv docs/to-do/draft-<주제>.md "docs/to-do/$NNN-<주제>.md"   # draft는 보통 아직 untracked라 git mv가 아니다
   ```
   - 제목: `# TODO #$NNN: <제목>`
   - `번호:` `#$NNN`
   - `이슈:` `[<owner/repo>#$N](https://github.com/<owner/repo>/issues/$N) (미러 / 이 파일이 SSOT)`
4. **이슈에 반영** — 제목에 번호 접두사를 붙이고, 본문을 확정된 md로 덮어쓴다.
   ```sh
   gh issue edit "$N" --repo <owner/repo> --title "[ #$NNN ] <제목>"
   { printf '> **SSOT:** `docs/to-do/%s-<주제>.md` (이 이슈는 미러)\n\n' "$NNN"; \
     cat "docs/to-do/$NNN-<주제>.md"; } \
     | gh issue edit "$N" --repo <owner/repo> --body-file -
   ```

**`todo-numbering: local`이면 번호를 잡기 전에 [local-numbering.md](local-numbering.md)를 연다** — 위 2~4번의 「GitHub가 준 번호」 자리가 바뀐다.

## 상태 전환 (항상 md → Issue → Project 순서)

| 단계 | md | GitHub Issue | Project Status |
|---|---|---|---|
| 등록/대기 | `상태: 대기` | 라벨 `status:대기`, open | `Todo` |
| 착수 | `상태: 진행` | 라벨 `status:진행`, open | `In Progress` |
| 진행 중 | 체크박스 `- [x]` + 진행 근거 갱신 | Issue 본문도 최신 md로 갱신 | `In Progress` |
| PR 올림 | `상태: 진행 (… · PR [#N](<url>) 병합 대기)` | 라벨 `status:진행` 그대로, 본문 갱신 | `In Progress` |
| 병합됨 | `병합 대기`를 `PR [#N](<url>) 병합 MM/DD`로 | 본문 갱신 | 완료 기준이 남았으면 `In Progress` |
| 완료 | 체크박스 전부 `[x]` + `상태: 완료 (날짜)` → 파일을 `done/`으로 이동 | 본문 경로를 `done/`으로 갱신 + `status:완료` + close | `Done` |

**`병합 대기`는 새 상태가 아니라 `진행` 안의 표시다.** 라벨·보드 칸을 늘리지 않는다. 작업 세션이 달고 병합 세션이 뗀다 → [merge-pr](../merge-pr/SKILL.md). 「이 PR은 끝났으니 병합해도 된다」는 뜻이므로 고치는 중인 PR에는 달지 않는다. PR을 올렸다고 완료로 닫지 않는다 — 닫는 것은 「완료 기준」을 확인한 쪽이다.

완료 표시를 고친 뒤 `git mv`하면 이동만 스테이징된다(`R100`, doume 2026-12-03) — `git mv` 뒤 `git add <새 경로>`.

## 날짜 걸린 확인과 관찰 (해결이 아니라 지켜볼 일)

배포 1주 뒤 로그, 하룻밤 시험 결과, 외부 공지 변경처럼 **때가 되면 확인할 일도 to-do 한 곳에 적는다.** 따로 「관찰 목록」 문서를 두지 않는다 — 같은 일을 두 곳에 적어 한쪽만 고치면 어긋나고, 끝난 줄을 지울 때가 없어 쌓인다. 날짜를 handoff에만 두지도 않는다(색인엔 가장 가까운 날짜 하나만 되풀이한다). 왜: 진행 to-do 21개에 날짜 항목 19건이 제각각 표기로 흩어져, 오늘 볼 것을 찾으려면 21개를 다 읽어야 했다(nowhere 결정 026, 2026-12-08).

- **형식은 한 줄로 고정한다.** `손봐야 할 곳`에 `- [ ] **확인 YYYY-MM-DD** <무엇> — <방법>`. 날짜는 「그날부터 볼 수 있는 날」이다(기간이면 끝난 다음 날, 시각은 설명에). 사람이 할 몫이면 설명 앞에 `(사람)`. 끝나면 `[x]`로 바꾸고 결과 한 구절을 붙인다. 형식 밖 날짜는 아래 모아 보기에 안 잡힌다.
- **딸린 할 일이 없는 관찰**(「X 오류가 또 나면」, 외부 API 변경 감시)은 관찰만 하는 to-do를 만들고 **제목 머리말을 `[관찰]`** 로 단다(`# TODO #182: [관찰] <대상>` → 이슈 `[ #182 ] [관찰] <대상>`). 라벨은 쓰지 않는다 — 에이전트는 보드가 아니라 md를 읽고, 제목은 이슈·보드 카드까지 따라간다. 상태는 `대기`로 둔다(`진행`이면 세션마다 시작 목록에 뜬다).
  - **다음 점검일을 위 형식으로 꼭 달고, `배경`에 끝낼 조건을 적는다.** 날짜 없는 관찰은 어디에도 뜨지 않아 잊힌다. 점검일이 오면 다음 점검일 줄을 새로 달거나, 끝낼 조건이 됐으면 완료로 닫는다.
  - 조건이 실제로 일어나 할 일이 생기면 새 to-do로 만들고 `참고`에 관찰 to-do를 건다. `[관찰]` 머리말은 만들 때 정하고 바꾸지 않는다.
- **모아 보기는 저장하지 않고 뽑는다.** 공용 clone의 체크아웃과 상관없이 `docs-branch` 기준으로 본다(push 전이면 `origin/main` 대신 작업 트리).
  ```sh
  git fetch -q && git grep -nE '^\s*- \[ \] \*\*확인 [0-9]{4}-[0-9]{2}-[0-9]{2}\*\*' origin/main -- docs/to-do ':!docs/to-do/done' | sort -t'*' -k3
  ```

## GitHub Project 연결과 Status

라벨이 없거나 Project를 처음 연결할 때, `gh`가 Project 권한 오류(`not found`·`Resource not accessible`)를 내면 [github-setup.md](github-setup.md)를 연다 — 라벨 세트·권한 받기·Project 1회 셋업이 있다.

### 매 작업에서 에이전트가 확인할 것

- Issue를 만든 직후 `gh project item-add`로 Project 소속을 보장한다(위 워크플로 2번). Auto-add는 안전망이다. `gh issue create --project`는 gh가 Projects(classic)까지 조회하다 폐지 오류(`Projects (classic) is being deprecated`)로 **이슈 생성 자체가 실패하는** 버전이 있다(gh 2.45.0, Ubuntu 패키지 — money-fab, 2026-10-29). 두 단계 방식은 버전과 무관하게 된다.
- `대기 → 진행`처럼 Issue가 열린 채 상태만 바뀌는 경우 Project `Status`도 명시적으로 `In Progress`로 바꾼다. Issue 라벨 변경만으로 보드 컬럼이 이동했다고 가정하지 않는다.
- 완료/재오픈은 Project 기본 workflow 결과까지 확인한다.
- Project/필드 ID가 필요한 CLI 작업은 다음 조회 결과로 `gh project item-edit` 인자를 채운다(방금 `item-add`한 항목이면 그 `id`를 `--id`에 바로 쓴다 — `item-list`로 다시 찾지 않는다):
  ```sh
  gh project view <project-number> --owner <project-owner> --format json
  gh project field-list <project-number> --owner <project-owner> --format json
  gh project item-list <project-number> --owner <project-owner> --format json
  gh project item-edit --id <item-id> --project-id <project-id> \
    --field-id <status-field-id> --single-select-option-id <status-option-id>
  ```
- 마무리 전 `gh issue view <N> --repo <owner/repo> --json state,labels,projectItems`로 Issue와 Project 상태를 함께 검증한다.

## 주의

- **이슈를 못 만들면 번호도 없다.** `gh`가 실패하거나 오프라인이면 `draft-<주제>.md`로 남기고, 번호를 임의로 찍지 않는다. 이 상태로 손을 떼야 하면 draft 경로와 미발행 사실을 보고한다(브랜치 작업이면 handoff의 `다음 한 수`에).
- `gh project` 또는 `--project`가 `not found`, `Resource not accessible`로 실패하면 프로젝트가 없다고 단정하지 말고, 사람에게 권한 받기([github-setup.md](github-setup.md))를 요청한 뒤 재시도한다. 에이전트가 대화창에서 대신 실행하지 않는다.
- gh 토큰이 **Issues/Projects 전용 fine-grained PAT**면 코드(Contents) API는 접근 불가하다. 코드 변경은 기존 SSH/git 경로로만.
- Project 권한이나 UI 설정 때문에 세 곳을 모두 갱신하지 못했으면 정확한 실패 명령/대상을 보고하고 동기화 완료라고 말하지 않는다.

## spec/plan 연계 (무거운 to-do)

to-do는 **무엇을·왜·됐나**의 SSOT다. **어떻게 만들지**(설계·구현 분해)는 별도로 spec/plan(brainstorming→spec, writing-plans→plan; `docs/superpowers/`)이 맡는다. to-do가 척추, spec/plan은 무거운 to-do에만 느슨하게 매달린다.

- **언제 올리나:** 사소·기계적·자명한 to-do는 spec 없이 `손봐야 할 곳` 체크박스로 바로 처리한다. 설계 결정·여러 접근·교차 관심사·리스크가 있으면 brainstorming → spec → plan → 실행으로 간다.
- **어디에:** spec/plan은 `docs/superpowers/`에 그대로 둔다. to-do 파일 밑으로 옮기지 않는다(superpowers 스킬 동작과 충돌 방지).
- **연결(양방향):** to-do의 `참고` 섹션에 spec/plan 경로를, spec 상단에 대응 to-do(`docs/to-do/007-<주제>.md`, `#007`) 링크를 남긴다.
- **생성 순서 무관:** to-do를 먼저 잡고 나중에 brainstorm해도 되고, brainstorm하다 여러 조각으로 쪼개지면 각 조각을 새 to-do로 등록해도 된다.
- **상태는 언제나 to-do에서만** 판단한다(spec/plan은 상태를 추적하지 않는다). 실행 중 세션 내 task 체크리스트는 휘발성이라 백로그 to-do와는 별개 층이다.
- **진행 중 맥락은 to-do가 아니라 handoff에** 둔다. to-do는 *무엇을·왜·됐나*의 안정적 SSOT이므로 세션 단위의 휘발성 상태(어디까지 했나·뭘 시도했다 실패했나)를 섞지 않는다 → [작업 인계](../handoff/SKILL.md). 예외는 병합 뒤 배포·운영 확인을 기다리는 동안 `손봐야 할 곳`의 그 항목 끝에 붙이는 잡음 표시 하나다(→ [작업 인계](../handoff/SKILL.md)의 "잡음 표시"). 시각으로 만료되는 값이라 **Issue 본문엔 반영하지 않는다** — 찍고 지울 때마다 미러까지 고치면 표시 하나에 gh 호출이 따라붙는다.
- **개발 격리:** 워크트리는 to-do가 아니라 **병합 단위(plan)** 에 붙인다(에픽 to-do는 우산, 워크트리는 그 밑 plan 단위) → [에이전트 작업 규칙](../agent-workflow/SKILL.md)의 "작업 격리".

## 필요한 프로젝트 파라미터

- `issues` — `github:<owner>/<repo>`. 번호를 받아오는 곳이자 미러.
- `board` — `github-project:<project-owner>/<project-number>` + Project title. 에이전트가 Project를 이름으로 추측하게 두지 않으려고 값으로 박는다.
- `todo` — md SSOT 디렉터리(기본 `docs/to-do/`, 완료분은 그 아래 `done/`).
- `todo-numbering` — `issue`(기본) 또는 `local`. 위 번호 규칙이 이 값으로 갈린다. `local`은 기존 저장소 전용이다.
- `docs-branch` — to-do md를 직접 커밋할 브랜치(기본 `main`) → [작업 인계](../handoff/SKILL.md).
- **완료 기준**은 프로젝트마다 다르므로 `AGENTS.md`에 한 줄로 적는다(예: "`dev` 머지 + `origin/dev` push까지").
- 골격 파일은 dev-conventions `project/todo-file.template.md`다(위 "to-do md 파일 템플릿" 절과 같은 내용).
