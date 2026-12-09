# Python (스택 config 스냅샷은 아직 없다)

[코딩 컨벤션](../SKILL.md)의 보조 파일 — `stack` 값에 이 스택이 있을 때 그 코드를 쓰거나 config를 정하기 전에 연다. 공통 규칙은 본문에 있다.

uv·ruff·mypy 기본값은 dev-conventions `inbox/held-python-stack-template.md`에 보류 후보로 있다. 승격되면 이 파일이 `project/stacks/python/`을 가리킨다. 아래는 언어·라이브러리 함정이다(전부 dub에서 밟았다).
- 시각·샘플·프레임 경계 변환에 `round()`를 쓰지 않는다 — Python `round()`는 짝수 쪽으로 반올림해서(45ms → 4, 55ms → 6 프레임) 같은 길이 구간의 프레임 수가 달라진다. 정수 half-up(`(x + d // 2) // d`)으로 쓰고, 정확히 절반인 경계값 테스트를 하나 둔다(2026-10-18, 같은 저장소에서 두 번째).
- pytest에서 마커로 테스트를 고를 때는 `item.get_closest_marker("<이름>") is not None`을 쓴다. `item.keywords`엔 노드·디렉터리·클래스 이름이 섞여 있어서, 마커 이름과 같은 디렉터리(`llm/`)가 생기는 순간 그 아래 테스트가 마커 없이도 걸려 조용히 전부 건너뛰어졌다(2026-10-19).
- pydantic 필드 이름이 `BaseModel`의 속성(`model_*`, `register`, `copy`, `json`, `dict` 등)과 겹치면 경고만 나고 그 필드의 기본값이 부모의 메서드로 바뀐다. pytest `filterwarnings = ["error::UserWarning:pydantic.*"]`로 그 경고를 오류로 올리거나, 필드 이름을 정할 때 겹치는지 본다(2026-10-19).
- torch 모델의 dtype·장치를 일괄로 바꾸는 코드는 `named_buffers(remove_duplicate=False)`나 모듈마다 `_buffers`를 돈다. 기본 `named_buffers()`는 여러 모듈이 공유하는 텐서를 한 번만 돌려줘서 나머지 모듈엔 옛 dtype이 남는다(MPS에 float64가 남아 `model.to("mps")` 실패, 2026-10-19). 더 나은 길은 텐서를 만드는 원천에서 dtype을 정하는 것이고, 바꾼 뒤엔 「모델 텐서의 dtype 집합」을 확인하는 테스트를 둔다(가중치 없이 모델만 만들어 검사할 수 있다).
