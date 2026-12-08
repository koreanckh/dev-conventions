---
name: todo-workflow
description: TODO/백로그를 만들거나 새로 만들자고 제안하거나 상태를 바꿀 때, 또는 무거운 항목을 spec/plan으로 올릴지 판단할 때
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
- **`todo-numbering: local`은 기존 저장소의 잔존 예외다.** 그 저장소는 to-do 번호를 자체 배정하고 이슈 번호와 다르며, 이유가 `decisions`에 있다. 두 번호를 md의 `이슈:` 줄로 잇고, 어느 쪽 번호를 말하는지 항상 밝힌다. **신규 저장소에는 `local`을 쓰지 않는다** — 한 항목에 번호가 둘이면 대화에서 어느 번호인지 매번 되묻게 된다(2026-09-19 확정). 번호 잡는 법은 아래 "`todo-numbering: local`일 때 번호 잡기".
- **2026-08-19 이전에 만든 항목은 번호가 이슈 번호와 어긋날 수 있다.** 소급해서 다시 번호를 매기지 않는다(파일명·이슈 본문·상호 링크가 전부 깨진다). 기존 항목은 그대로 두고 신규 항목부터 일치시킨다.
- **사용자에게 보고할 때 번호만 쓰지 않는다.** to-do를 언급하는 답변은 맨 위에 `#007 : <제목>` 한 줄을 먼저 적고 본문으로 들어간다. 번호만 적힌 보고는 받는 사람이 파일이나 이슈를 열어야 무슨 일인지 안다. 여러 건이면 한 줄씩 나열한다.
- **md 상태 갱신은 작업 브랜치가 아니라 `docs-branch`(기본 `main`)에 직접 커밋한다.** 워크트리/브랜치에서 작업 중이어도 마찬가지다 — Issue와 Project는 이미 브랜치 밖에 있는데 md만 병합을 기다리면 세 곳이 어긋난다. 따라서 **작업 브랜치에서는 `todo` 디렉터리를 건드리지 않는다**(충돌도 같이 사라진다) → [작업 인계](../handoff/SKILL.md)의 "문서는 `docs-branch`로".
- 최상위 `todo` 디렉터리엔 **남은 일만** 둔다. 완료되면 그 아래 `done/`으로 이동한다(날짜는 파일명이 아니라 파일 안에).
- 예정에 없던 후속 작업이 생기면 그 자리에서 새 to-do(md + 이슈)로 남긴다. 만들거나 제안하기 전에 같은 일이 이미 있는지부터 찾는다(→ 아래 워크플로 0번).
- 매 작업마다 **md, Issue 본문/라벨/열림 상태, Project 소속/Status를 같은 턴에** 최신 상태로 유지한다. 잡음 표시만 예외다(→ 아래 "spec/plan 연계").
- Issue 라벨과 Project의 `Status` 필드는 별개다. Auto-add는 Issue를 Project에 넣을 뿐 `status:*` 라벨을 `Todo / In Progress / Done`으로 자동 변환하지 않는다.
- Issue repo와 Project owner/number/title은 `issues`·`board` 파라미터에 실제 값으로 적는다. 에이전트가 Project를 이름으로 추측하게 두지 않는다.
- **완료 기준은 프로젝트마다 명시적으로 정한다.** 예: "`dev` 브랜치 머지 + `origin/dev` 푸시까지"를 완료로 보고 main 머지/운영 배포는 to-do 라이프사이클과 분리. 완료 처리 시 md 표기("머지 대기" 등)를 믿지 말고 **실제 git 상태로 검증**한다(예: `git log origin/dev..dev`가 비었는지).

## to-do md 파일 템플릿

`<todo>/<NNN>-<주제>.md`(`NNN` = 이슈 번호). 아래 골격이 정본이고, 복사해 쓸 실파일은 dev-conventions `project/todo-file.template.md`다. 템플릿 파일 자체는 `todo` 디렉터리에 두지 않는다(최상위엔 남은 일만).

```markdown
# TODO #000: <제목>

- **번호:** #000 (= GitHub 이슈 번호, 3자리 zero-pad)
- **상태:** 대기 | 진행 | 완료 (YYYY-MM-DD)
- **이슈:** [<owner/repo>#N](https://github.com/<owner/repo>/issues/N) (미러 / 이 파일이 SSOT)
- **등록일:** YYYY-MM-DD
- **우선순위:** 상 | 중 | 하 (+한 줄 근거)

## 배경        # 왜 이 일이 생겼나
## 문제        # 구체적 시나리오 / 재현
## 손봐야 할 곳  # - [ ] 체크박스 액션들 (파일 경로 포함)
## 참고        # 관련 파일, 연관 to-do 링크
```

## 워크플로 (순서 중요)

0. **같은 일이 이미 있는지 먼저 찾는다.** `todo` 디렉터리(`done/` 포함)와 열린 handoff 전부(색인·갈래 문서 — 결정 대기로 올려 둔 항목까지)에서 같은 문제를 grep한다. 열린 항목에 있으면 새로 만들지 않고 그 항목에 붙인다. `done/`에만 있으면 다시 열지 않고 새 to-do를 만들어 `참고`에 그 번호를 건다 — 닫힌 항목의 완료 기록은 그대로 둔다. 사용자에게 새 to-do를 제안하기 전에도 같다(nowhere, 2026-12-08 — 배포 뒤 검사의 robots.txt 오탐을 고칠 to-do를 새로 만들자고 했는데, 이미 #163의 「검사를 고칠지 끌지」 결정 대기로 handoff 색인에 올라 있었다).

번호를 GitHub에서 받아와야 하므로 **이슈를 먼저 만든다.** 내용의 SSOT는 여전히 md이고, GitHub가 맡는 건 발번뿐이다. 아래 1~4는 **같은 턴에 끝낸다** — `draft-` 파일이 커밋에 남으면 안 된다.

1. **초안 작성** — `docs/to-do/draft-<주제>.md`에 템플릿대로 내용을 채운다. 번호 자리(`#000`)와 `이슈:` 줄은 비워둔다.
2. **이슈 생성 → 번호 획득 → Project에 넣기** — 제목엔 아직 번호를 넣지 않는다(번호를 모르는 상태다). `--project`는 쓰지 않고 만든 뒤 `item-add`로 넣는다(→ 아래 "매 작업에서 에이전트가 확인할 것").
   ```sh
   # Project 권한이 없으면 사람에게 먼저 받게 한다 → 아래 "Project 권한 받기"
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

### `todo-numbering: local`일 때 번호 잡기

저장소가 번호를 매기므로 위 2~4번의 「GitHub가 준 번호」 자리를 아래로 바꾼다. 번호는 **원격 `docs-branch`에 push돼야 확정**된다. 로컬 `docs-branch`의 마지막 번호 +1로 잡고 커밋만 해 두면 그사이 다른 세션이 원격에 같은 번호를 올린다(nowhere, 2026-12-02 — 번호 두 개가 동시에 겹쳤고, 코드 PR을 push하기 직전에야 드러나 브랜치명·코드 주석·이슈 제목 등 13곳을 고쳤다).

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

여러 세션이 같은 clone을 쓰면 그 체크아웃에서 커밋·rebase하지 않는다 → [작업 인계](../handoff/SKILL.md)의 "`docs-branch` 문서를 어디서 고치나"(세션 전용 워크트리). 위 명령은 그 워크트리에서도 그대로 돈다(`main`은 공용 clone의 로컬 브랜치를 가리킨다).

## 상태 전환 (항상 md → Issue → Project 순서)

| 단계 | md | GitHub Issue | Project Status |
|---|---|---|---|
| 등록/대기 | `상태: 대기` | 라벨 `status:대기`, open | `Todo` |
| 착수 | `상태: 진행` | 라벨 `status:진행`, open | `In Progress` |
| 진행 중 | 체크박스 `- [x]` + 진행 근거 갱신 | Issue 본문도 최신 md로 갱신 | `In Progress` |
| 완료 | 체크박스 전부 `[x]` + `상태: 완료 (날짜)` → 파일을 `done/`으로 이동 | 본문 경로를 `done/`으로 갱신 + `status:완료` + close | `Done` |

## GitHub Project 연결과 Status

### 라벨 세트 1회 생성

`<owner/repo>`(= `issues` 파라미터)만 바꿔 붙여넣는다.

```sh
REPO=<owner/repo>
gh label create "status:대기"   --repo "$REPO" --color BFBFBF --description "대기 (다음에 진행)"
gh label create "status:진행"   --repo "$REPO" --color 1D76DB --description "진행 중"
gh label create "status:완료"   --repo "$REPO" --color 0E8A16 --description "완료"
gh label create "priority:상"   --repo "$REPO" --color D93F0B --description "우선순위 상"
gh label create "priority:중"   --repo "$REPO" --color FBCA04 --description "우선순위 중"
gh label create "priority:하"   --repo "$REPO" --color C2E0C6 --description "우선순위 하"
```

### Project 권한 받기 — 사람이 일반 터미널에서 한다

대화창 `!`로는 안 된다(비대화형이라 `--hostname required when not running interactively`로 끝난다). 에이전트는 아래를 사람에게 안내한다.

1. `gh auth refresh -h github.com -s project`
2. `Press Enter to open ...`에서 **Enter를 누른다.** 누르지 않고 브라우저를 따로 열어 승인하면 gh가 승인 결과를 받으러 가지 않아 권한이 그대로다.
3. 브라우저에서 코드를 넣고 승인 → 터미널에 `✓ Authentication complete.`가 떠야 끝이다.
4. 확인: `gh api -i user`의 `X-Oauth-Scopes`에 `project`가 있다.

설정 화면의 fine-grained PAT에선 개인 계정 Projects 권한을 고를 수 없지만, gh는 OAuth 토큰(`gho_`)이라 무관하다 — 「gh로는 Projects를 못 다룬다」는 오해의 출처다(dub, 2026-10-19).

### Project 1회 셋업

`gh`가 Project를 못 읽으면 먼저 위 "Project 권한 받기" → `gh project list --owner <project-owner>`로 확인.

1. Project의 `Workflows` → `Auto-add to project`에서 대상 repository를 선택하고 필터를 `is:issue`로 설정한 뒤 켠다. repo의 일부 Issue만 TODO라면 전용 라벨을 만들고 `is:issue label:<전용라벨>`처럼 좁힌다.
2. 기본 workflow에서 `Item added to project → Todo`, `Item closed → Done`, `Item reopened → Todo`를 켠다.
3. Auto-add를 켜기 전에 있던 Issue는 자동 소급되지 않으므로 한 번 직접 넣는다:
   ```sh
   gh issue edit <N...> --repo <owner/repo> --add-project "<Project title>"
   ```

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
- `gh project` 또는 `--project`가 `not found`, `Resource not accessible`로 실패하면 프로젝트가 없다고 단정하지 말고, 사람에게 "Project 권한 받기"를 요청한 뒤 재시도한다. 에이전트가 대화창에서 대신 실행하지 않는다.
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
