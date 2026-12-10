# enforcement — 하네스가 집행하는 층

모델이 우회할 수 없는 **강제 계층**(권한 규칙 + hook)의 실파일. 규칙 문서는 `global/skills/harness-engineering/SKILL.md`이고, 거기엔 "왜"만 있고 값은 전부 여기 있다.

```
claude/
  settings.fragment.json           # 공통 deny/ask/allow + PreToolUse guard 배선 → ~/.claude/settings.json에 키 단위 병합
  hooks/
    pre-tool-use-bash-guard.sh     # 인자 위치가 자유로운 위험 패턴 차단(exit 2) — rm -rf /, force push, --no-verify, pipe-to-shell, sudo(읽기 전용 prod 래퍼 제외)
    post-tool-use-audit.sh         # 선택. 툴 호출을 날짜별 JSONL로 append(관측용). 기본 미배선
    user-prompt-submit-session-title.py  # 세션 이름을 그 세션이 잡은 to-do 번호로(`#176 제목`). fail-open
codex/
  config.fragment.toml             # approval_policy / sandbox_mode 두 키만 → ~/.codex/config.toml에 병합
```

## 설치 계약

- **전역에 설치하고, 병합만 한다.** `bootstrap.sh`가 `permissions.deny/ask/allow` 배열에 없는 항목만 추가하고, 추가한 항목을 `.dev-conventions.lock`의 `managed`에 기록한다. 기존 항목·다른 도구가 넣은 hook은 건드리지 않는다(→ 설계 §7.3).
- 전역 `settings.json`의 hook 배열에는 **외부 도구가 관리하는 래퍼**가 이미 들어 있다. 배열을 교체하지 말고 항목만 append한다.
- `{{DEV_CONVENTIONS_DIR}}`는 설치 시점에 repo 절대경로로 치환된다(`bootstrap.sh`가 자기 위치로 감지). hook 스크립트는 복사하지 않고 repo 경로를 직접 참조한다 — repo를 `git pull`하면 곧 갱신이다.
- 프로젝트 고유 allow(그 프로젝트의 스크립트명, `rm -rf dist` 같은 exact 규칙)는 여기 넣지 않는다. 프로젝트 `.claude/settings.json`으로 간다(→ 설계 §6.4).

## 이 값들의 출처 (2026-09-18 역수집)

`settings.fragment.json`은 두 곳을 합쳐 만들었다.

1. **이 PC의 `~/.claude/settings.json`** — 실제로 쓰이고 있던 deny 10 / ask 20 / allow 96. 이게 사실상의 원본이었고, 저장소로 끌어온 게 이번 역수집이다.
2. **기존 프로젝트용 템플릿**(`templates/harness/claude/settings.json`, 권한 패턴 B) — 전역에 없던 항목(`rm -rf /*`, `rm -rf ~*`, 의존성 변경 ask, `.env` 세분화)을 더했다.

**버린 것**(머신 고유 값 — 설계 §7.7):

- 세션 중 누적된 일회성 allow 60여 개 — 절대경로(`/Users/kwanghun/...`), 특정 프로젝트 이름, 특정 파일 조회, `echo "…complete"` 류. 이식되지 않는다.
  - 그중 하나에는 로컬 개발용 DB 비밀번호가 문자열로 박혀 있었다. 저장소로 가져오지 않았다.
- `model`·`theme`·`statusLine`·`tui`·`effortLevel`·플러그인 목록 — 취향·UI.
- `permissions.additionalDirectories` — 머신마다 다른 절대경로.
- `permissions.defaultMode` — 이 PC는 `auto`, 템플릿은 `default`였다. 환경마다 고르는 값으로 보고 **설치 대상에서 뺐다**. bootstrap은 이 키를 읽지도 쓰지도 않는다.

**판단이 갈린 것**(설치 전에 알고 있어야 하는 차이):

| 항목 | 이 PC 현재 | 이 파일 | 왜 |
|---|---|---|---|
| `.env` 읽기 | `Read(**/.env.*)` 한 줄로 광범위 deny | `.env.local`·`.env.*.local`·`.env.production`을 열거 | deny는 allow 예외를 못 가져서 광범위 deny면 커밋되는 `.env.example`도 못 읽는다. 단 설치는 병합만 하므로 이 PC의 기존 광범위 deny는 그대로 남는다 — 좁히려면 직접 지워야 한다 |
| 의존성 변경 | ask 없음(`Bash(pnpm:*)` allow) | ~~`pnpm add`/`pnpm remove` ask~~ → 2026-10-22 해제 | 설계 §5.1이 요구했으나 아래 "2026-10-22 조정"에서 뺐다 |
| `curl`/`wget` | `Bash(curl:*)` allow | 어느 쪽에도 넣지 않음 | 이 PC는 allow, 프로젝트 템플릿은 ask였다. 어느 쪽이 모든 프로젝트에 공통이라고 볼 근거가 없어 전역에서 판정하지 않는다 |

## 2026-10-22 조정 — bypass 모드에서 "파괴적인 것만 묻기"

bypass 모드로 쓰면 allow는 의미가 없고 deny·ask·guard만 남는다. 그 상태에서 되돌릴 수 있는 작업까지 묻던 항목을 정리했다(설계 §5.1의 "push/의존성 변경 ask"를 뒤집는 결정).

| 변경 | 이유 |
|---|---|
| deny `Bash(sudo:*)` 제거 → guard의 sudo 패턴으로 이동 | deny는 allow 예외를 못 가져서 chois 서버의 읽기 전용 래퍼(`sudo prod-ps\|prod-stats\|prod-logs\|prod-inspect`)까지 막았다. guard는 이 래퍼만 통과시키고 나머지 명령 위치 sudo는 차단한다. 래퍼가 없는 PC에선 그냥 command not found |
| ask `rm:*`·`rmdir:*` → `rm -r`·`-R`·`-rf`·`-fr`·`-Rf`·`-fR`만 ask | 단일 파일 삭제는 묻지 않고 재귀 삭제만 묻는다. prefix 매칭이라 `rm -r -f x`, `rm x -rf` 같은 변형은 못 잡는다(루트/홈 대상은 deny·guard가 막음) |
| ask `git push:*` 제거 | 일반 push는 되돌릴 수 있다. force push는 deny + guard가 막는다. `git push origin --delete`는 prefix로 못 잡으니 주의 |
| ask `git branch -d:*` 제거 | 병합된 브랜치만 지워진다. `-D`는 유지 |
| ask `pnpm add/remove:*` 제거 | lockfile diff로 되돌릴 수 있다 |
| ask `psql:*` 제거 | 읽기 조회까지 묻고 있었다. 스키마 변경 경로(`db:push`·`db:migrate`·`supabase db reset`)는 유지 |

설치기는 **추가만** 하므로, 이미 설치된 PC는 `./bootstrap.sh --uninstall --agent claude && ./bootstrap.sh --agent claude`로 재설치해야 빠진 항목이 지워진다.

## 기준·대조 기록

- 기준 날짜: 2026-09-09. Claude Code 권한 규칙·hook 문법은 공식 문서(`code.claude.com/docs/en/permissions`, `/hooks`)와 대조했다.
  - 규칙 평가 순서 deny → ask → allow, 첫 매치. deny는 allow 예외를 못 가진다.
  - Bash 규칙은 `Bash(git push *)`(= `Bash(git push:*)`) 형태의 **prefix 매칭**. 복합 명령(`&&`, `;`, `|`)은 서브커맨드별로 매칭되며 deny/ask는 서브셸·치환 안까지 본다.
  - `Read(.env)`처럼 bare 파일명은 어느 깊이든 매칭. `Write(...)` 경로 규칙은 무시되므로 `Edit(...)`을 쓴다.
  - hook: `matcher`는 툴 이름(`"Bash"`, `"Edit|Write"`, 정규식). **exit 2 + stderr**가 차단 사유. exit 0은 판단 없음.
- 권한 3패턴(A/B/C)과 deny 기본 목록은 hidekazu-konishi "Claude Code Harness and Environment Engineering" 패턴 B를 기반으로 조정.
- Codex 키(`approval_policy`, `sandbox_mode`, 프로필, trust 모델, 우선순위)는 OpenAI Codex 설정 문서 기준. `hooks.json`·`rules/`는 스키마를 검증하지 못해 **제외**했다.

## 설계 메모

- **`--no-verify` 금지는 hook에 있다, deny 규칙이 아니다.** prefix 규칙 `Bash(git commit --no-verify *)`는 `git commit -m x --no-verify`를 못 잡는다. 인자 위치가 자유로운 플래그는 hook의 정규식으로 강제한다. 이게 "산문 규칙을 강제 계층으로 내리는" 예시다.
- guard는 커밋 메시지 안의 `-n` 같은 오탐을 막기 위해 git 플래그 패턴만 **따옴표 내용을 비운 문자열**에 매칭한다.
- guard는 `jq` → `python3` 순으로 payload를 파싱하고, 둘 다 없으면 **fail-closed(전부 차단)**. 안전장치가 조용히 무력화되는 것보다 낫다고 봤다. 이 동작이 싫으면 해당 분기에서 `exit 0`으로 바꾼다.
- allow의 패키지 매니저 스크립트명은 `Bash(pnpm:*)`처럼 도구 단위로 넓게 잡았다. 프로젝트별 스크립트명까지 전역에 박지 않는다 — 그건 프로젝트 `.claude/settings.json`의 일이다.
- 재귀 `rm`(`rm -rf:*` 등)은 ask다. `rm -rf dist` 같은 프로젝트 안 삭제가 잦으면 그 프로젝트의 `.claude/settings.json`에 `Bash(rm -rf dist)`처럼 **경로를 박은 exact 규칙**을 allow에 추가한다. deny `Bash(rm -rf /*)`·`Bash(rm -rf ~*)`가 먼저 평가되므로 안전.

## 세션 이름 hook (2026-12-10, nowhere)

여러 세션을 동시에 돌리면 어느 세션이 어느 갈래인지 헷갈린다. 프롬프트를 낼 때 to-do 번호를 잡아 세션 이름을 `#176 MOLA 통합 앱(Flutter)`처럼 붙인다. `hookSpecificOutput.sessionTitle`은 `/rename`과 같은 효과라 터미널 탭 제목과 `/resume` 목록에 보인다(Claude Code hooks 문서 대조, v2.1.341).

| 순서 | 언제 | 번호 |
|---|---|---|
| 1 | 언제나(이름이 있어도) | 프롬프트가 `#NNN `·`#NNN:`으로 시작하고 프롬프트의 to-do 번호가 그것 하나 — 사람이 이름을 바꾸는 길 |
| 2 | 이름이 없을 때 | 브랜치 이름의 `NNN-`(`todo/176-…`) |
| 3 | 이름이 없을 때 | 프롬프트의 `#NNN`·`NNN번`·`todo/NNN`이 딱 하나(붙여넣기·코드 블록·`PR #NNN`은 뺀다) |
| 4 | 이름이 없을 때 | 직전 답변 첫 줄이 `#NNN : 제목` — always-on의 to-do 보고 형식에 기댄다. 그 줄을 바꾸면 이 hook도 고친다 |

- 번호는 저장소 `AGENTS.md`의 `todo` 파라미터 경로(와 `done/`)에 `NNN-*.md`가 있을 때만 쓴다. 워크트리면 메인 작업 트리의 to-do도 본다(워크트리 쪽이 낡았을 수 있다). `todo` 파라미터가 없는 저장소에선 아무것도 안 한다.
- 이름은 to-do 첫 제목(`# TODO #NNN: …`)에서 접두를 뗀 것, 40자에서 자른다.
- 한 번 붙은 이름은 1번으로만 바뀐다. 작업 중에 다른 번호를 언급해도 흔들리지 않게 하려는 것이다. `/rename`으로 직접 붙인 이름도 같다.
- **fail-open이다** — guard와 반대로 오류·판단 불가면 출력 없이 exit 0. 모든 프롬프트·모든 저장소에서 돌고, 이름을 못 붙이는 건 사고가 아니다. 한 번에 ≈50ms(git 호출 둘).
- Claude Code 전용이다. Codex에는 세션 이름을 바꾸는 hook 출력이 없다.

## audit hook 배선 (선택)

전역 `settings.json`의 `hooks`에 추가. 매 툴 호출마다 실행되므로 필요할 때만.

```json
"PostToolUse": [
  {
    "matcher": "*",
    "hooks": [
      { "type": "command", "command": "<repo>/global/enforcement/claude/hooks/post-tool-use-audit.sh", "timeout": 5 }
    ]
  }
]
```

기본 경로 `~/.claude/audit/YYYY-MM-DD.jsonl`, `CLAUDE_AUDIT_DIR`로 변경. 한 줄 = `{"ts": ..., "payload": <hook 입력 전체>}`.

## 검증 방법

```sh
python3 -m json.tool claude/settings.fragment.json >/dev/null
bash -n claude/hooks/*.sh
printf '{"tool_input":{"command":"rm -rf /"}}' | bash claude/hooks/pre-tool-use-bash-guard.sh; echo $?   # 2
printf '{"tool_input":{"command":"git commit -m x --no-verify"}}' | bash claude/hooks/pre-tool-use-bash-guard.sh; echo $?   # 2
printf '{"tool_input":{"command":"pnpm test"}}'  | bash claude/hooks/pre-tool-use-bash-guard.sh; echo $?   # 0
printf '{"tool_input":{"command":"sudo id"}}'  | bash claude/hooks/pre-tool-use-bash-guard.sh; echo $?   # 2
printf '{"tool_input":{"command":"sudo prod-ps"}}'  | bash claude/hooks/pre-tool-use-bash-guard.sh; echo $?   # 0
# 세션 이름 — to-do가 있는 저장소에서. 출력이 없으면 이름을 안 바꾼다는 뜻
printf '{"cwd":"<repo>","prompt":"#176 시작"}' | claude/hooks/user-prompt-submit-session-title.py   # {"hookSpecificOutput": {…, "sessionTitle": "#176 …"}}
printf '{"cwd":"<repo>","prompt":"#143도 봐줘","session_title":"#176 …"}' | claude/hooks/user-prompt-submit-session-title.py   # (출력 없음)
printf 'not json' | claude/hooks/user-prompt-submit-session-title.py; echo $?   # 0, 출력 없음
```

세션 이름이 실제로 붙는지는 모델 한 턴이 필요하다. 프롬프트를 막는 hook을 붙여 공짜로 보려 하면 안 된다 — 차단된 프롬프트는 `sessionTitle`을 버리고, 먼저 끝난 차단은 아직 도는 다른 hook을 취소한다(2026-12-10 실측). to-do가 있는 저장소에서 `claude -p "#NNN ok라고만 답해" --model haiku --tools "" --strict-mcp-config`(≈$0.002) 뒤 그 세션 transcript에 `{"type":"custom-title","customTitle":"#NNN …"}`가 있으면 된다.
