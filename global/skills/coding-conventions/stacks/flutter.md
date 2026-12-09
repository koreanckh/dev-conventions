# Flutter (스택 config 스냅샷은 아직 없다)

[코딩 컨벤션](../SKILL.md)의 보조 파일 — `stack` 값에 이 스택이 있을 때 그 코드를 쓰거나 config를 정하기 전에 연다. 공통 규칙은 본문에 있다.

- drift를 쓰는 위젯 테스트는 기본 설정이면 끝나지 않는다 — drift 스트림이 닫힐 때 쓰는 타이머가 위젯 테스트의 가짜 시계에서 돌지 않아 `flutter test`가 멈춘다. 테스트 DB를 여는 공용 도우미에 기본값으로 둔다(sonmat-lab, Flutter 3.47.9, 2026-11-03):
  - `DatabaseConnection(NativeDatabase.memory(), closeStreamsSynchronously: true)`로 열고, 끝에 위젯을 내린 뒤 `tester.runAsync(db.close)`.
  - 스트림이 살아 있을 때 `runAsync` 하나에 DB 쓰기는 한 번만(여러 행은 `batch`). 두 번이면 첫 쓰기로 깨어난 화면 쪽 조회가 잠금을 쥔 채 가짜 시계를 기다려 교착한다.
