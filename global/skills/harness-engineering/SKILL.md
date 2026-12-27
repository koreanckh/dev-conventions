---
name: harness-engineering
description: .claude/·.codex/·hooks·권한·skills·서브에이전트를 만들거나 바꿀 때, 또는 지침 파일에 "매번/절대" 류 규칙을 추가하려 할 때
---

# 하네스 설정

`Agent = Model + Harness`. 모델은 못 바꾸니까, 모델을 감싸는 것 — 지침 파일·권한·hook·skill·서브에이전트·검증 루프 — 을 어디에 어떻게 두는가가 결과를 결정한다. 이 문서는 그 **배치 규칙**이다. 에이전트가 *어떻게 일하는가*(절차)는 [에이전트 작업 규칙](../agent-workflow/SKILL.md), 상태를 세션 밖에 남기는 법은 [작업 인계](../handoff/SKILL.md)·[TODO 관리](../todo-workflow/SKILL.md)에 이미 있으므로 여기선 참조만 한다. 프로젝트마다 바꿀 값(allow-list의 스크립트명, 보호할 env 파일 경로)은 맨 아래 "필요한 프로젝트 파라미터"에, 공통 값의 원본은 dev-conventions의 `global/enforcement/`에 있다.

## 원칙

### 규칙은 강제력이 가장 높은 계층에 둔다

```
지침       AGENTS.md / CLAUDE.md          권고. 모델이 잊거나 무시할 수 있다
프로세스 안 permissions · hook · lint · test  Claude Code/Codex가 강제. 모델이 우회할 수 없다
프로세스 밖 컨테이너 · OS 사용자 · 네트워크    환경이 강제. 프로세스가 뚫려도 막힌다
```

- **`AGENTS.md`엔 "그 줄이 있다는 걸 잊어도 지킬 문장"만.** 잊으면 안 지킬 규칙이면 아래 계층으로 내린다.
- **"매번 X하면 Y해라" / "절대 하지 마"는 지침이 아니다.** hook(`PreToolUse` exit 2)이나 `permissions.deny`로. 프롬프트 규칙은 압박 상황에서 깨진다.
- 같은 규칙을 여러 계층에 두는 건 모순이 아니라 **백스톱**이다. `.env`를 지침(만지지 마) + deny(`Read(.env)`) + hook + 컨테이너 미마운트로 겹쳐 두는 게 정석.
- 권한 규칙과 hook은 **모델이 아니라 하네스가** 집행한다. `CLAUDE.md`에 뭘 쓰든 허용 범위는 바뀌지 않는다.

### 지침 파일은 목차다

- `AGENTS.md`는 **~100줄 목차, 200줄 상한.** 백과사전이 아니다. 오너를 두고 코드처럼 리뷰한다.
- 30줄 넘는 절차(배포·리뷰 체크리스트)는 skill로, 특정 경로에만 해당하는 제약은 `rules/`에 `paths:`로, 세부 설명은 `docs/`로. 지침 파일엔 포인터 + "언제 읽어라" 힌트만 → 전역 `always-on.md`와 skill의 `description`이 그 형태다.
- 항상 로드되는 것은 컨텍스트 비용이 높다. **매 작업에 적용되는 소수 규칙만 인라인**, 나머지는 on-demand.

### 무엇을 어디에 (레이어 선택표)

| 넣을 것 | 위치 | 왜 |
|---|---|---|
| 빌드/테스트 명령, 디렉터리 구조, 코딩 컨벤션 요약 | 루트 지침 파일 | 매 작업에 필요. 압축 후에도 다시 로드됨 |
| 특정 디렉터리에서만 유효한 컨벤션 | 하위 디렉터리 지침 파일 | 그 경로에 들어갈 때만 로드 |
| 경로에 묶인 하드 제약(예: `migrations/` 수정 규칙) | `.claude/rules/*.md` + `paths:` | 관련 파일을 만질 때만 비용 지불 |
| 절차·체크리스트(배포, 릴리스, 리뷰) | `.claude/skills/<name>/SKILL.md` | 호출 시에만 본문 로드. 이름·설명만 상시 |
| 격리가 필요한 탐색·분석(코드베이스 검색, 로그 분석) | `.claude/agents/*.md` 서브에이전트 | 별도 컨텍스트. 요약만 돌아옴 |
| "매번/절대" 류 결정론적 규칙, lint·포맷 자동 실행 | `hooks` (settings.json) | 코드가 집행. 모델 판단 불개입 |
| 위험 명령·보호 경로·승인 필요 작업 | `permissions.deny/ask/allow` | 하네스가 집행. 가장 싸고 확실 |
| 외부 시스템 접근(이슈 트래커, 브라우저, DB) | `.mcp.json` + 툴별 allow/deny | 툴 단위 스코프 제어 |
| 아키텍처 경계·의존 방향 | **커스텀 lint / 구조 테스트** | 문서 대신 기계 강제. 에러 메시지에 수정법을 담아 에이전트 교육 자료로 |

### 생성자와 평가자를 분리한다

- 에이전트의 가장 흔한 실패: **코드 쓰고 → 자기 코드 다시 읽고 → "괜찮아 보임" → 종료. 실제 테스트 없음.** 자기평가는 항상 낙관적이다.
- 검증은 자기 코드 재독이 아니라 **스펙·테스트·실행 결과**에 대해 한다. 가능하면 사용자처럼(E2E, 브라우저 자동화).
- 테스트는 **지우거나 약화시켜 통과시키지 않는다**(test ratchet). 실패하면 원인을 고친다.
- 리뷰가 중요한 변경은 생성한 세션이 아닌 **별도 평가자**(리뷰 서브에이전트, 다른 모델)에 맡긴다. 리뷰 강도는 위험에 비례 → [에이전트 작업 규칙](../agent-workflow/SKILL.md).

### 상태는 컨텍스트 밖에 둔다

- 에이전트는 기억이 없다. 진행 상태·결정·실패한 접근은 **파일**에 → [작업 인계](../handoff/SKILL.md). 완료 조건은 **미리 적어둔 목록**에 → [TODO 관리](../todo-workflow/SKILL.md).
- 긴 작업은 compaction보다 **구조화된 handoff + 깨끗한 리셋**이 낫다. 컨텍스트 한계가 가까워지면 조급하게 마무리하는 경향(context anxiety)이 있다.
- 세션 시작 의식: handoff 읽기 → 미완 항목 1개 선택 → **새 작업 전에 현재 상태 검증** → 작업. 한 번에 하나씩.

### 최소로 시작, 실패한 뒤에 추가

- hook 50개짜리 하네스는 유지가 안 된다. **실제로 실패가 발생한 규칙만** 추가한다.
- hook이 액션의 80% 이상을 막으면 규칙이 비현실적인 것이다. 우회 습관이 생기기 전에 고친다.
- 모델이 좋아지면 구성요소를 **하나씩 빼보며** 뭐가 실제로 load-bearing인지 확인한다. 하네스는 모델의 약점을 메우는 것이고, 약점은 줄어든다.

## 셋업 / 값

값은 전부 dev-conventions의 `global/enforcement/` 실파일. 여기선 무엇을/왜만.

### 권한 — 3패턴과 이행 기준

| 패턴 | 하네스 | 환경 | 승인 빈도 | 용도 |
|---|---|---|---|---|
| **A. approval-first** | 무거운 deny/ask (`Bash(*)`·`Edit(**)`까지 ask) | 없음 | 매 액션 | 프로덕션 repo, 처음 붙이는 프로젝트 |
| **B. curated allow-list** ← 기본값 | deny/ask/allow 균형 | (선택) OS 사용자 분리 | 파괴적 작업만 | 일상 개발 |
| **C. sandboxed full-auto** | `bypassPermissions` | **컨테이너 + non-root + 네트워크 필터 필수** | 거의 없음 | 야간 배치, 대규모 리팩터 |

- 기본은 **B**. `global/enforcement/claude/settings.fragment.json`이 B이고, 전역 설치본이 이 패턴을 모든 프로젝트에 깐다.
  - deny: 루트/홈 삭제, `mkfs`, gitignore되는 env 파일과 `~/.ssh`·`~/.aws` 읽기. `sudo`는 읽기 전용 래퍼 예외가 필요해 guard hook에서 막는다.
  - ask: 재귀 `rm`, `git reset --hard`, `git clean`, `git branch -D`, publish, DB 스키마 변경, `docker rm`. 되돌릴 수 있는 일반 push·의존성 변경은 묻지 않는다(2026-10-22, dev-conventions의 `global/enforcement/README.md`).
  - allow: 도구 단위로 넓게 허용한다(git·gh·패키지 매니저·런타임·docker·파일 조작 명령). 위험한 것은 위 deny·ask와 guard hook이 막는다. 목록은 실파일이 정본이다.
- **A → B 이행 기준**: 한 주 승인 프롬프트의 80%가 같은 5개 작업이면, 그 5개를 allow에 이름 박아 넣는다.
- **B → C 이행 기준**: 셋 다 만족할 때만 — (1) 컨테이너 등 프로세스 밖 경계가 있다 (2) audit hook이 JSONL을 영속 저장소로 보낸다 (3) 롤백 전략이 사전 정의돼 있다. C는 프로세스 안 게이트를 끄는 대신 아래 계층이 막는 구조라서, 컨테이너 밖 C는 패턴이 아니라 사고다.
- 평가 순서는 **deny → ask → allow, 첫 매치.** deny는 allow 예외를 못 가진다(`Bash(aws *)` deny면 `Bash(aws s3 ls)` allow도 무효). 광범위 deny는 신중히.
- 인자 위치가 자유로운 플래그(`--no-verify`, `--force`)는 prefix 규칙으로 못 잡는다 → hook.

### Hook — 이벤트별 용도

| 이벤트 | 용도 | 차단 |
|---|---|---|
| `SessionStart` | handoff·TODO 상태 주입, 세션 ID 로깅 | 불가 |
| `UserPromptSubmit` | 의도 분류, 계획 힌트 주입, 세션 이름 — **`global/enforcement/claude/hooks/user-prompt-submit-session-title.py`**(to-do 번호, fail-open) | exit 2 |
| `PreToolUse` (`Bash`) | 위험 명령 정규식 차단 — **`global/enforcement/claude/hooks/pre-tool-use-bash-guard.sh`** | exit 2 |
| `PreToolUse` (`Edit\|Write`) | 보호 경로·워크트리/plan 준비 상태 검사 | exit 2 |
| `PostToolUse` (`Edit\|Write`) | 변경 파일 lint/format 자동 실행, 변경 저널 | 불가(결과 주석만) |
| `PostToolUse` (`*`) | JSONL audit — `post-tool-use-audit.sh`(선택) | 불가 |
| `Stop` | "정말 끝났나" 검증 스크립트, handoff 갱신 강제 | exit 2 = 종료 거부 |

- **exit 2만 차단한다. exit 0은 로깅.** 로그만 남기고 exit 0인 "안전장치"는 안전장치가 아니다.
- 차단 사유는 stderr에 **에이전트가 읽고 우회로를 찾을 수 있게** 구체적으로. "금지"만 쓰면 다른 변형으로 재시도한다.
- hook 스크립트는 `${CLAUDE_PROJECT_DIR}/.claude/hooks/`에 두고 커밋한다. 개인용은 `~/.claude/settings.json`.
- 배치 원칙: **빠른 검사는 커밋 전**(lint, 경량 guard), **무거운 검사는 통합 후**(mutation testing, 상세 리뷰 → CI), **상시 모니터링**(dead code, 드리프트 → 스케줄된 janitor 에이전트).

### 툴별 파일 매핑

벤더들이 서로의 파일을 읽기 시작해서(Copilot이 `CLAUDE.md`·`.claude/rules/`·`.claude/skills/`를, Cursor가 `.claude/agents/`를) 공식 표준보다 이 상호 호환이 실질적 이식성을 만든다. `AGENTS.md`를 SSOT로 두고 provider 파일은 얇은 어댑터로 — dev-conventions `AGENTS.md`의 Provider entrypoints 규칙 그대로.

| 기능 | Claude Code | Codex | 커밋 |
|---|---|---|---|
| 저장소 지침 | `CLAUDE.md` → `AGENTS.md` 참조 | `AGENTS.md` (root→cwd 순 concat, 하위 `AGENTS.override.md`면 부모 대체, 합산 32 KiB 상한) | ✅ |
| 권한·hook | `.claude/settings.json` | `.codex/config.toml`(`approval_policy`, `sandbox_mode`) + `.codex/hooks.json` | ✅ |
| 개인 오버라이드 | `.claude/settings.local.json`, `~/.claude/settings.json` | `~/.codex/config.toml`, `--profile` | ❌ |
| 스코프 규칙 | `.claude/rules/*.md` | `.codex/rules/*.toml` | ✅ |
| skill | `.claude/skills/*/SKILL.md` | `.agents/skills/*/SKILL.md` | ✅ |
| 서브에이전트 | `.claude/agents/*.md` | `.codex/agents/` | ✅ |
| MCP | `.mcp.json` | `.codex/config.toml` 안 | ✅ (토큰은 env로) |

- Codex는 `.codex/` 안의 것을 **프로젝트를 명시적으로 trust한 뒤에만** 로드한다. 악성 repo clone이 승인 정책을 몰래 바꿀 수 없게 하는 경계. 새 PC에서 hook이 안 돌면 trust부터 확인.
- 우선순위(Codex): CLI 플래그 > `--profile` > `.codex/config.toml` > `~/.codex/config.toml` > `/etc/codex/config.toml` > 기본값.

## 주의 / 알려진 불일치

- **`--dangerously-skip-permissions` / `bypassPermissions`를 홈 디렉터리 자격증명(`~/.ssh`, `~/.aws`, 토큰)이 닿는 호스트에서 켜지 않는다.** 컨테이너 안에서만. 프로덕션 repo에서 "이번 한 번만"도 금지.
- **비밀값 deny를 `Read(**/.env.*)`처럼 넓게 두면 `.env.example`까지 막힌다.** 읽기만이 아니라 Edit/Write와 `sed -i`도 `File is covered by a Read deny rule`로 거부되고(`cp`는 통과해서 같은 파일이 경로마다 다르게 취급된다), 에이전트가 템플릿을 관리하지 못해 실제 설정과 어긋난다(rawtolaw, 2026-10-21). deny는 allow 예외를 못 가지므로 **열거형**(`.env`·`.env.local`·`.env.*.local`·`.env.production`)으로 둔다 — 전역 fragment가 그 형태다. 설치기는 추가만 하므로 예전 광범위 deny가 남은 PC는 직접 지운다. 좁힐 수 없는 환경이면 프로젝트 문서에 「`.env.example`은 사람이 고친다」를 적는다.
- **Claude Code도 프로젝트 `.claude/settings.json`의 `permissions.allow`를 워크스페이스 trust 전엔 무시한다**(`Ignoring 6 permissions.allow entries from .claude/settings.json: this workspace has not been trusted.`). 새 환경에서 프로젝트 백스톱은 자동이 아니다 — 첫 대화형 실행의 trust 수락(또는 `.claude.json`의 `hasTrustDialogAccepted`)이 필요하다(2026-09-18 실측).
- **Claude Code 자격증명은 설정 디렉터리 경로마다 Keychain 항목이 갈린다**(기본 `Claude Code-credentials`, `CLAUDE_CONFIG_DIR`을 주면 경로 해시가 붙은 별도 항목). 빈 `CLAUDE_CONFIG_DIR`로는 로그인 없이 `claude -p`가 안 돈다. 「전역 설치 없는 환경」을 흉내 내려면 인증된 프로필에서 설치분만 걷어낸다(2026-09-18 실측).
- **지침 파일끼리의 우선순위 싸움은 실제로 일어나고, 빠진 쪽이 진다.** 같은 과제에서 always-on의 lightweight 정책이 있는 세션은 절차 skill을 부르지 않았고, 없는 세션은 Superpowers의 SessionStart 주입(「1% 확률이라도 skill을 불러라」)을 따라 시작하자마자 `systematic-debugging`을 불렀다(n=1, 2026-09-18). 덮어쓰는 지침을 옮기거나 지울 땐 그 덮어쓰기도 같이 사라진다.
- `Write(경로)` 규칙은 Claude Code가 무시한다(경고만). 파일 쓰기 제한은 `Edit(경로)`로.
- `Bash(command:...)`처럼 인자 필드를 직접 제약하는 규칙은 복합 명령으로 우회 가능해서 무시된다. `Bash(rm *)` 형태로.
- 권한 규칙 표기는 블로그마다 다르다(`:*` vs ` *`, `tool == "Edit"` 같은 비공식 matcher). 공식: `Bash(git push *)`(`:*`와 동등), hook `matcher`는 툴 이름/정규식. `global/enforcement/README.md`에 대조 기록.
- Codex `hooks.json`·`rules/` 스키마는 이 문서 기준일(2026-09-09)에 검증하지 못했다. 템플릿엔 `config.toml`만 있고, hook은 Claude Code 쪽만 제공한다.
- auto mode(분류기가 액션을 심사)는 A와 B 사이의 중간 옵션이다. 분류기는 보수적으로 튜닝돼 있어(FP 0.4%, FN 17%) `--dangerously-skip-permissions` 대비 개선이지만 사람 리뷰의 대체는 아니다. 쓸 땐 기본 차단 규칙을 **처음부터 쓰지 말고 baseline을 편집**한다.

## 필요한 프로젝트 파라미터

공통 deny/ask/allow와 guard hook은 **전역 설치본**이 깐다(원본: dev-conventions `global/enforcement/`). 프로젝트에 두는 건 그 프로젝트 고유분뿐이다.

- `verify` — 검증 게이트·Stop hook이 부를 단일 진입점.
- `generated` — Edit guard로 보호할 경로.
- 어느 프로젝트에서나 같은 서브에이전트 역할(예: 읽기 전용 `reviewer`)은 **전역 설치본**이 `~/.claude/agents/`에 깐다(원본: dev-conventions `global/agents/`). 프로젝트 `.claude/agents/`에는 그 프로젝트에만 있는 역할만 둔다. 정의는 같은 작업자를 반복해서 띄우게 됐을 때 만든다 — 미리 역할을 나열하지 않는다. `memory` 필드를 켜면 Write·Edit 도구가 자동으로 붙으니 읽기 전용 역할엔 쓰지 않는다.
- 프로젝트 `.claude/settings.json`에는 **그 프로젝트 고유 allow만** 둔다(스크립트명, `rm -rf dist` 같은 exact 규칙). 전역이 없는 환경을 대비해 최소 deny를 겹쳐 두는 것은 허용한다(백스톱).
- 전역 설정 파일(`~/.claude/settings.json` 등)은 직접 고치지 않는다. 고칠 일이 생기면 dev-conventions 원본을 고치고 `bootstrap.sh`로 재설치한다.
