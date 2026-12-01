---
name: claude-headless
description: 프로그램·cron·systemd 같은 정기 작업에서 `claude -p`로 LLM을 부를 때(구독 로그인으로 분류·요약·점수 매기기를 돌릴 때)
---

# 정기 작업에서 `claude -p` 부르기

사람이 없는 작업(정기 배치·서비스)이 Claude Code CLI를 LLM 호출기로 쓸 때의 규칙. 대화형 기본값은 사람이 앞에 앉아 있다고 가정한다 — 저장소 지침·도구·MCP·hook·세션 저장이 다 켜져 있다. 그대로 부르면 입력이 오염되고 느려지고 결과 형식이 흔들린다. 관찰은 money-fab(매일 아침 공시 점수를 구독 로그인 Haiku로 매김, 2026-11-11)에서 나왔고, 플래그 설명은 Claude Code 2.1.333 `--help`로 다시 확인했다(2026-12-01). 프로젝트마다 달라지는 값은 없다.

## 원칙

- **구독 로그인으로 돌리려면 `--bare`를 쓰지 않는다.** `--bare`는 OAuth·Keychain을 읽지 않고 `ANTHROPIC_API_KEY`나 `apiKeyHelper`만 쓴다(`--help`: "OAuth and keychain are never read"). 대신 끌 것을 하나씩 끈다 → 아래 "셋업 / 값". API 키로 돌리는 작업이면 `--bare`가 가장 짧다.
- **입력은 stdin으로 보낸다.** 프롬프트를 인자로 주면 stdin을 3초 기다린 뒤 진행했다. 인자가 없으면 기다리지 않는다.
- **저장소 밖 빈 폴더에서 부른다**(예: `~/.cache/<앱>/claude-cwd`). 작업 폴더가 저장소 안이면 그 저장소의 CLAUDE.md가 입력에 섞인다. 확인은 결과 JSON의 입력 토큰 수로 한다 — 지침이 끼면 수천 토큰 뛴다.
- **출력은 스키마로 받고, 받은 쪽에서 다시 검사한다.** `--output-format json --json-schema <스키마>`로 받아도 id가 요청한 것인지, 값이 범위·enum 안인지는 호출하는 코드가 확인한다.
- **systemd 서비스에서 부르면 `claude` 절대 경로를 유닛에 박는다.** 유닛에는 로그인 셸의 PATH가 없다. 배포 스크립트가 `command -v claude`로 찾아 넣는다.

## 셋업 / 값

```sh
cd ~/.cache/<앱>/claude-cwd &&
  <claude 절대 경로> -p \
    --tools "" --strict-mcp-config --disable-slash-commands --no-session-persistence \
    --setting-sources project --settings '{"disableAllHooks":true}' \
    --model <모델> --output-format json --json-schema "$schema" < prompt.txt
```

| 플래그 | 끄는 것 |
|---|---|
| `--tools ""` | 내장 도구 전부. 분류·요약엔 도구가 필요 없다 |
| `--strict-mcp-config` | 사용자·프로젝트 설정의 MCP 서버(`--mcp-config`로 준 것만 쓴다 — 안 주면 없음) |
| `--disable-slash-commands` | skill·명령 |
| `--no-session-persistence` | 세션 저장(매 호출이 디스크에 쌓이지 않게) |
| `--setting-sources project` | 사용자 설정(`~/.claude/settings.json`). 빈 폴더라 프로젝트 설정도 없다 |
| `--settings '{"disableAllHooks":true}'` | 남은 hook |

## 주의 / 알려진 불일치

- 3초 대기·입력 토큰 수는 관찰 당시(2026-11-11) 버전의 동작이다. CLI를 올린 뒤엔 한 번 돌려 소요 시간과 입력 토큰 수를 다시 본다.
- 서버에서 도는 서비스 자체를 systemd로 띄우는 규칙(실행기 대신 실제 프로세스를 `ExecStart`에)은 → [배포](../deployment/SKILL.md).

## 필요한 프로젝트 파라미터

- 없음. 호출 폴더·스키마·모델은 그 작업의 코드가 정한다.
