# TypeScript / NestJS (백엔드) → `project/stacks/nestjs/`

[코딩 컨벤션](../SKILL.md)의 보조 파일 — `stack` 값에 이 스택이 있을 때 그 코드를 쓰거나 config를 정하기 전에 연다. 공통 규칙은 본문에 있다.

- Nest 공식 `typescript-starter` 기준 Node 22.x / TS 5.7.x / `module: nodenext`(`moduleResolution: nodenext`) / `target: ES2023` / `isolatedModules` / 데코레이터 메타데이터 on. 범용 경로 alias는 미지정. NestJS 11.
- tsconfig strict 포인트: `strictNullChecks`·`noImplicitAny`·`forceConsistentCasingInFileNames` on. (`strictBindCallApply`·`noFallthroughCasesInSwitch`는 off.)
- ESLint(flat): `eslint.recommended` + `tseslint.recommendedTypeChecked`(`projectService: true`) + `prettier/recommended`. `no-explicit-any`·`no-unsafe-enum-comparison`·`require-await` off, `no-floating-promises`·`no-unsafe-*` warn, `no-unused-vars` error(`^_` 무시), `prettier/prettier` error.
- Prettier: 4-space(백엔드 공통 규칙 — 본문 "들여쓰기" 참조), `singleQuote`, `trailingComma: all`, `printWidth: 200`.
- 모듈 분기: 기본은 공식 스타터처럼 `nodenext`. 순수 ESM 프로젝트만 `package.json`의 `"type": "module"`과 import/라이브러리 호환성을 함께 검토한다. 전체 `strict: true`와 경로 alias도 프로젝트 단위로 결정한다.
- 폴더 구조: 기능별 모듈 `src/<feature>/`에 `.controller.ts`/`.service.ts`/`.module.ts` + `dto/`. 테스트 `.service.spec.ts`/`.unit.spec.ts`.
- 크로스커팅·인프라는 서비스(기능) 모듈과 분리해 `src/common/`에 묶는다: `config/`·`db/`·`storage/`·`interceptors/`·`filters/`·`guards/`·`decorators/`·`errors/`. `AppModule`의 import도 `[공통/인프라]`와 `[서비스]`로 그룹을 구분한다.
- 모듈 간 결합은 직접 import보다 이벤트버스 선호(`@EventHandler(EventName)`).
- 응답 envelope 통일(`TransformInterceptor`), 전역 `ValidationPipe(whitelist)`, 전역 `HttpExceptionFilter`, 에러 코드 enum 일원화, 인증 가드 전역 + `@Public()` 예외. 이 전역들은 `main.ts`에서 수동 등록하지 말고 **`@Global CommonModule`에서 `APP_PIPE`/`APP_INTERCEPTOR`/`APP_FILTER`/`APP_GUARD` provider로 등록**한다. CommonModule은 인프라 모듈(DB·Storage)을 import/export하는 단일 진입점 역할을 한다.
- 명령어: `pnpm build`(nest build), `pnpm lint`(`eslint --fix`), `pnpm format`, `pnpm test`(jest). DB(Drizzle): `schema.ts 수정 → db:generate → db:migrate`.
- 큰 JSON 본문을 받는 서버(로컬 우선 앱의 동기화 서버 등)는 본문 한도를 명시한다(`app.useBodyParser('json', { limit: … })`) — Express 기본값 100KB에서 오프라인에 쌓인 기록의 첫 push가 413으로 막힌다. 작은 본문만 쓰는 단위 테스트로는 못 잡으니 「큰 첫 push」 테스트를 둔다(sonmat-lab, 2026-11-03).
