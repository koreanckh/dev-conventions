# doume 계획 3(2026-12-03)에서 실제로 밟은 것 — 후보 4건

출처: doume `todo/007-tree` 실행(executing-plans inline). 모두 관찰된 실패다.

1. **검사 뒤 커밋을 `;`로 이었다** — `scripts/check; git commit …`이라 검사가 실패했는데 커밋이 나갔다(경계 위반 import가 커밋에 섞임, 다음 커밋에서 고침). 검사 → 커밋은 `&&`로만 잇는다. coding-conventions의 커밋 절이나 executing-plans 운용 메모 후보.
2. **워크트리의 ruff 캐시가 낡은 「통과」를 돌려줬다** — 워크트리에서 `scripts/check` 통과, main에 병합한 결과로 다시 돌리니 I001 2건. 워크트리에서도 `ruff check --no-cache`면 재현됐다. 병합 직후 push 전에 **병합 결과로 verify를 다시 돌린 것**이 잡았다. 후보: 「병합 뒤 push 전 병합 결과로 verify」를 todo-workflow/handoff의 병합 절차에 명시, verify 스크립트의 ruff는 `--no-cache`.
3. **고친 파일을 `git mv`로 옮기면 이동만 스테이징된다** — to-do를 완료 표시로 고친 뒤 `git mv … done/`하고 커밋하니 R100(내용 변경 0). 커밋 뒤 `git show --stat`에서 잡았다. 후보: todo-workflow 완료 단계에 「`git mv` 뒤 `git add <새 경로>`」.
4. **Anthropic Python SDK(2.16) 스트리밍의 `get_final_message()`에는 `_request_id`가 없다** — 비스트림 응답에만 붙는다. 요청 id는 스트림 객체의 `stream.request_id`(응답 헤더 `request-id`). 테스트 가짜가 메시지에 `_request_id`를 달아 SDK에 없는 모양을 검증하고 있었다. claude-api 쪽 메모 후보.
