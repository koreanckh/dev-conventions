# GitHub 라벨·Project 셋업과 권한

[TODO 관리](SKILL.md)의 보조 파일 — 라벨이 없거나 Project를 처음 연결할 때, `gh`가 Project 권한 오류(`not found`·`Resource not accessible`)를 낼 때 연다.

## 라벨 세트 1회 생성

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

## Project 권한 받기 — 사람이 일반 터미널에서 한다

대화창 `!`로는 안 된다(비대화형이라 `--hostname required when not running interactively`로 끝난다). 에이전트는 아래를 사람에게 안내한다.

1. `gh auth refresh -h github.com -s project`
2. `Press Enter to open ...`에서 **Enter를 누른다.** 누르지 않고 브라우저를 따로 열어 승인하면 gh가 승인 결과를 받으러 가지 않아 권한이 그대로다.
3. 브라우저에서 코드를 넣고 승인 → 터미널에 `✓ Authentication complete.`가 떠야 끝이다.
4. 확인: `gh api -i user`의 `X-Oauth-Scopes`에 `project`가 있다.

설정 화면의 fine-grained PAT에선 개인 계정 Projects 권한을 고를 수 없지만, gh는 OAuth 토큰(`gho_`)이라 무관하다 — 「gh로는 Projects를 못 다룬다」는 오해의 출처다(dub, 2026-10-19).

## Project 1회 셋업

`gh`가 Project를 못 읽으면 먼저 위 "Project 권한 받기" → `gh project list --owner <project-owner>`로 확인.

1. Project의 `Workflows` → `Auto-add to project`에서 대상 repository를 선택하고 필터를 `is:issue`로 설정한 뒤 켠다. repo의 일부 Issue만 TODO라면 전용 라벨을 만들고 `is:issue label:<전용라벨>`처럼 좁힌다.
2. 기본 workflow에서 `Item added to project → Todo`, `Item closed → Done`, `Item reopened → Todo`를 켠다.
3. Auto-add를 켜기 전에 있던 Issue는 자동 소급되지 않으므로 한 번 직접 넣는다:
   ```sh
   gh issue edit <N...> --repo <owner/repo> --add-project "<Project title>"
   ```
