# 새 to-do 만들기 — 이슈를 먼저 발행해 번호를 받는다

[TODO 관리](SKILL.md)의 보조 파일 — 새 to-do를 만들기로 했을 때 연다. 같은 일이 이미 있는지는 본문 「새 to-do를 만들거나 제안할 때」대로 먼저 찾았어야 한다. md 골격은 본문 「to-do md 파일 템플릿」.

번호를 GitHub에서 받아와야 하므로 **이슈를 먼저 만든다.** 내용의 SSOT는 여전히 md이고, GitHub가 맡는 건 발번뿐이다. 아래 1~4는 **같은 턴에 끝낸다** — `draft-` 파일이 커밋에 남으면 안 된다.

1. **초안 작성** — `docs/to-do/draft-<주제>.md`에 템플릿대로 내용을 채운다. 번호 자리(`#000`)와 `이슈:` 줄은 비워둔다.
2. **이슈 생성 → 번호 획득 → Project에 넣기** — 제목엔 아직 번호를 넣지 않는다(번호를 모르는 상태다). `--project`는 쓰지 않고 만든 뒤 `item-add`로 넣는다(→ 아래 「주의」).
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

**`todo-numbering: local`이면 번호를 잡기 전에 [local-numbering.md](local-numbering.md)를 연다** — 이 파일 2~4번의 「GitHub가 준 번호」 자리가 바뀐다.

## 주의

- Issue를 만든 직후 `gh project item-add`로 Project 소속을 보장한다(위 2번). Auto-add는 안전망이다. `gh issue create --project`는 gh가 Projects(classic)까지 조회하다 폐지 오류(`Projects (classic) is being deprecated`)로 **이슈 생성 자체가 실패하는** 버전이 있다(gh 2.45.0, Ubuntu 패키지 — money-fab, 2026-10-29). 두 단계 방식은 버전과 무관하게 된다.
- **이슈를 못 만들면 번호도 없다.** `gh`가 실패하거나 오프라인이면 `draft-<주제>.md`로 남기고, 번호를 임의로 찍지 않는다. 이 상태로 손을 떼야 하면 draft 경로와 미발행 사실을 보고한다(브랜치 작업이면 handoff의 `다음 한 수`에).
