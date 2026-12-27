# Handoff file template

Companion to [handoff](SKILL.md) — open it when writing or updating a handoff.


**The skeleton in this file is authoritative.** It must be possible to write the file from the project AGENTS.md `handoff` line alone, even where the global install is absent, so use the skeleton exactly as is, headings in Korean. The real file to copy is dev-conventions `project/handoff.template.md` (same content — when you change one, change the other); do not keep the template file itself in the `handoff` directory.

```markdown
# Handoff: <브랜치명>

- **갱신:** YYYY-MM-DD HH:MM · <home|office>
- **브랜치:** <branch> (base: main|dev) · 마지막 **push된** 커밋 `<sha>`
- **워크트리:** <경로|없음> — 복원: `git worktree add <경로> <branch>`
- **TODO:** <todo>/NNN-<주제>.md (#NNN)
- **먼저 읽을 것:** <spec/plan 경로 · 핵심 파일 path:line 2~3개>

## 다음 한 수
<The one thing to do right away when you sit down now. One sentence.>

## 지금 상태
<3–5 lines. Do not write what is already in commits, issues, or the spec; reference it by path.>

## 이미 해봤고 안 된 것
- <접근> → <왜 실패했나>

## 대화에서만 나온 결정
- <결정> — <이유>

## 검증 상태
- 마지막 실행: `<명령>` → 통과 | 실패(<한 줄>)
- 아직 안 돌림: <...>

## 환경 (PC 간)
<Names of required .env keys, ports, containers to start. Never write the values.>
```

`이미 해봤고 안 된 것` is the real, greatest value of this document. It is the only thing that keeps the next hand from repeating the same dead ends, and the information survives in neither commits nor issues.

**Completion conditions** — do not claim you handed off unless all of these hold.

- Within one screen (≈50 lines)
- No placeholders such as `<...>` or `TODO:` left
- No secrets
- No pasted file contents (use path:line)
- `다음 한 수` is not empty
