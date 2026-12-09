# doume 계획 3(2026-12-03)에서 실제로 밟은 것 — 후보 4건

출처: doume `todo/007-tree` 실행(executing-plans inline). 모두 관찰된 실패다.

1. **검사 뒤 커밋을 `;`로 이었다** — `scripts/check; git commit …`이라 검사가 실패했는데 커밋이 나갔다(경계 위반 import가 커밋에 섞임, 다음 커밋에서 고침). 검사 → 커밋은 `&&`로만 잇는다. coding-conventions의 커밋 절이나 executing-plans 운용 메모 후보.
2. **워크트리의 ruff 캐시가 낡은 「통과」를 돌려줬다** — 워크트리에서 `scripts/check` 통과, main에 병합한 결과로 다시 돌리니 I001 2건. 워크트리에서도 `ruff check --no-cache`면 재현됐다. 병합 직후 push 전에 **병합 결과로 verify를 다시 돌린 것**이 잡았다. 후보: 「병합 뒤 push 전 병합 결과로 verify」를 todo-workflow/handoff의 병합 절차에 명시, verify 스크립트의 ruff는 `--no-cache`.
3. **고친 파일을 `git mv`로 옮기면 이동만 스테이징된다** — to-do를 완료 표시로 고친 뒤 `git mv … done/`하고 커밋하니 R100(내용 변경 0). 커밋 뒤 `git show --stat`에서 잡았다. 후보: todo-workflow 완료 단계에 「`git mv` 뒤 `git add <새 경로>`」.
4. **Anthropic Python SDK(2.16) 스트리밍의 `get_final_message()`에는 `_request_id`가 없다** — 비스트림 응답에만 붙는다. 요청 id는 스트림 객체의 `stream.request_id`(응답 헤더 `request-id`). 테스트 가짜가 메시지에 `_request_id`를 달아 SDK에 없는 모양을 검증하고 있었다. claude-api 쪽 메모 후보.

## 처리 (2026-12-09)

컨텍스트 비용을 따져 한 줄씩만 올렸다. 관찰 없이 넓힌 내용(`set -e` 대안, 줄바꿈 변형, 캐시 허용 범위 등)은 넣지 않았다.

- 1번 → `coding-conventions` 「검증 게이트」의 파이프 줄(dub)에 한 구절로 합쳤다: 검사 뒤 커밋은 `&&`로. bash-guard에 `; git commit` 차단을 더하는 안은 줄바꿈·파이프 변형을 못 잡아 하지 않았다.
- 2번 → 「로컬 병합 뒤 push 전에 병합 결과로 `verify`」만 `agent-workflow` 「작업 격리」에 한 줄로 넣었다. ruff `--no-cache`는 설정값이라 skill에 넣지 않고 `held-python-stack-template.md` 심사 메모에 남겼다. 장난감 저장소 재현(ruff 0.16.4): first-party 패키지 디렉터리를 지우면 캐시를 쓴 실행은 통과하고 `--no-cache` 실행은 I001을 낸다. doume에서도 같은 경로였는지는 확인하지 않았다.
- 3번 → `todo-workflow` 「상태 전환」 표 아래에 한 줄로 넣었다. 장난감 저장소 재현: `git mv` 직후 staged `R100`, `git status --short`는 `RM`.
- 4번 → 전역에 넣지 않았다. 모든 코드 작업이 비용을 내는데 Anthropic SDK 스트리밍에서 요청 id를 다룰 때만 필요하다. doume엔 이미 `engine/src/doume/llm.py`(스트림 처리부)와 `engine/tests/test_llm.py` 주석에 남아 있어 따로 옮기지 않았다. 확인한 사실(SDK 2.16.0): `_request_id`는 `TYPE_CHECKING` 아래에만 선언돼 mypy는 통과한다. 응답 최상위 객체에만 `add_response_ids`로 붙는다. 스트림 쪽은 `stream.request_id`가 `request-id` 헤더를 읽는다. 응답이 아닌 `Message`에서 `_request_id`를 읽으면 `AttributeError`가 난다. 다른 프로젝트에서도 밟으면 다시 심사한다.
