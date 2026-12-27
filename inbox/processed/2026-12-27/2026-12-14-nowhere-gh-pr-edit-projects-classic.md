# `gh pr edit`가 `--project` 없이도 Projects(classic) 폐지 오류로 실패한다 — 본문은 REST로 고친다

출처: nowhere #202 (2026-12-14) · gh 2.45.0 (Ubuntu 패키지)

**관찰:** `gh pr edit 457 --repo koreanckh/nowhere --body-file pr.md`가 아래 오류로 실패했다. `--project`는 주지 않았다.
`GraphQL: Projects (classic) is being deprecated in favor of the new Projects experience … (repository.pullRequest.projectCards)`.
gh가 PR을 고치기 전에 `projectCards`를 조회하다 실패한다. 같은 세션에서 `gh issue edit <N> --body-file -`은 됐다. 이 오류는 이슈 생성 때 `--project`에서 이미 한 번 관찰됐다(processed/2026-11-09, money-fab). 이번 일로 PR 편집 자체도 막힌다는 것이 드러났다.

**우회:** `gh api -X PATCH repos/<owner>/<repo>/pulls/<N> -F body=@pr.md`. PR 병합도 같은 이유로 `gh api -X PUT repos/<owner>/<repo>/pulls/<N>/merge -f merge_method=merge`를 썼고, 이것은 됐다. `gh pr merge`는 시험하지 않았다.

**후보 규칙:** PR 본문을 고치거나 병합하는 안내(예: todo-workflow, handoff, 배포 절차)에서 gh 2.45 환경이면 `gh pr edit` 대신 REST(`gh api`)를 쓴다. 또는 gh를 올린다. 이 오류는 gh 버전에 달린 문제라 다른 저장소에서도 되풀이된다.
