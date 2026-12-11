# 후보: NestJS `@Optional()` 생성자 인자를 `X | null`로 쓰면 조용히 null이 주입된다

- **출처:** nowhere #190 (2026-12-10) — juso 실패 알림 서비스
- **관찰:** `constructor(..., @Optional() private readonly alerts: JusoFailureAlertService | null = null)`.
  모듈 providers에 `JusoFailureAlertService`를 넣었는데도 컨테이너가 `null`을 넣었다. 서비스를
  직접 `new`로 만든 단위 테스트는 전부 초록이라 알림이 한 번도 안 나가는 상태로 병합될 뻔했다.
  Nest 컨테이너로 모듈을 띄워 주입된 인스턴스를 확인하는 테스트를 더한 뒤에야 드러났다.
- **원인:** TypeScript는 유니온 타입(`X | null`)의 `design:paramtypes`를 `Object`로 내보낸다. Nest가 토큰을
  `Object`로 찾다가 못 찾고, `@Optional()`이라 에러 대신 비워 둔다.
- **처방:** 선택 주입 인자에 유니온 타입을 쓰면 `@Optional() @Inject(X)`처럼 토큰을 명시한다. 선택 주입을 새로
  넣으면 컨테이너(`Test.createTestingModule`)로 띄워 실제로 인스턴스가 들어오는지 보는 테스트를 하나 둔다 —
  `new`로 만든 단위 테스트는 DI를 거치지 않아 이 버그를 못 본다.
- **들어갈 자리 후보:** `coding-conventions` → `stacks/nestjs.md` 함정 한 줄.

## 처리 (2026-12-11)

전역 미반영. 여러 방법 중 하나를 고르는 컨벤션이 아니라 TS 데코레이터 메타데이터·Nest DI 동작을 몰라서 틀린 코드라, 숙지 문제로 판정했다. 「선택 주입엔 항상 `@Inject(토큰)`」처럼 함정을 피하는 규칙으로 바꾸는 안도 있었지만 규칙 수를 줄이는 방향과 맞지 않아 하지 않았다. 기록은 nowhere 코드 주석(`juso-address-enrichment.service.ts`)에 있다.
