# 후보: NestJS 종료 훅은 진행 중인 일을 기다려야 한다 (coding-conventions › stacks/nestjs.md)

출처: nowhere #174, 2026-12-10 (NestJS 11.1, `enableShutdownHooks()`, Docker compose 재배포)

**관찰한 실패.** 정기 수집 회차를 도는 스케줄러의 `onApplicationShutdown(): void`가 `AbortController.abort()`만 보내고 돌아왔다. Nest는 훅을
`onModuleDestroy → beforeApplicationShutdown → onApplicationShutdown` 순으로 부르고, 같은 단계의 다른 provider(`DatabaseService`)가 그 사이 `pool.end()`로
DB 풀을 닫는다. 훅이 다 끝나면 Nest는 받은 신호를 자기에게 다시 보내(`process.kill(process.pid, signal)`) 바로 종료한다. 그래서 재배포로 끊긴 회차는
요약 로그 한 줄도 못 남기고 사라졌고, 운영 판정을 「그날 마지막 줄」 같은 우회 규칙으로 버텨야 했다. SIGTERM 재현으로 확인했다(옛 코드: 요약 없이 종료 143 /
고친 코드: 약 0.4초 뒤 요약 줄 → 풀 닫힘 → 종료 143). `stop_grace_period`를 늘리는 안은 소용없다 — 훅이 기다리지 않으면 Nest가 먼저 끝낸다.
같은 저장소의 다른 워커 18곳도 같은 꼴(동기 훅, 진행 중 틱을 안 기다림)이었다.

**왜 재사용 가능한가.** `enableShutdownHooks()` + 컨테이너 재배포 + 백그라운드 워커(스케줄러·큐 소비자) 조합이면 어느 NestJS 프로젝트에서나 같다.
단위 테스트는 `new Scheduler(...)`로 훅을 부르지 않아 못 잡는다.

**승격안 (stacks/nestjs.md에 한 항목).**
- 백그라운드 일을 도는 provider는 종료 때 **`beforeApplicationShutdown`**(DB 풀 등 자원이 아직 열려 있는 단계)에서 끊기 신호를 보내고 **진행 중인 실행의 Promise를 기다린다**.
  `onApplicationShutdown`은 자원을 닫는 provider의 자리다.
- 기다림엔 상한을 둔다 — 컨테이너 stop 유예(Docker 기본 10초)보다 짧게. 넘기면 「끝내지 못하고 종료한다」 경고 한 줄을 남긴다.
- 실행 중 Promise를 필드로 들고 있게 한다(`running: boolean` 대신 `current?: Promise<…>`). 시험: 훅이 끊긴 실행을 기다림 · 상한에서 경고(가짜 타이머) · 실행이 없으면 바로 끝남(타이머 0).
- 끊긴 실행은 무거운 마무리(대량 재작성 등)를 건너뛰고 진행값만 로그로 남긴다 — 유예 안에 끝내기 위해서다.

## 처리 (2026-12-14)

전역 미반영. 사용자가 필요 없다고 판단했다.
