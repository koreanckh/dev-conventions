# TypeScript / NestJS (backend) → `project/stacks/nestjs/`

Companion to [coding-conventions](../SKILL.md) — open it when this stack is in the `stack` value, before writing code for it or deciding its config. The common rules are in the main file.

- Based on Nest's official `typescript-starter`: Node 22.x / TS 5.7.x / `module: nodenext` (`moduleResolution: nodenext`) / `target: ES2023` / `isolatedModules` / decorator metadata on. No general-purpose path alias. NestJS 11.
- tsconfig strict points: `strictNullChecks`·`noImplicitAny`·`forceConsistentCasingInFileNames` on. (`strictBindCallApply`·`noFallthroughCasesInSwitch` are off.)
- ESLint (flat): `eslint.recommended` + `tseslint.recommendedTypeChecked` (`projectService: true`) + `prettier/recommended`. `no-explicit-any`·`no-unsafe-enum-comparison`·`require-await` off, `no-floating-promises`·`no-unsafe-*` warn, `no-unused-vars` error (ignoring `^_`), `prettier/prettier` error.
- Prettier: 4-space (common backend rule — see "Indentation" in the main file), `singleQuote`, `trailingComma: all`, `printWidth: 200`.
- Module choice: the default is `nodenext`, as in the official starter. Only pure ESM projects consider `"type": "module"` in `package.json` together with import/library compatibility. Full `strict: true` and path aliases are also decided per project.
- Folder structure: a module per feature in `src/<feature>/`, with `.controller.ts`/`.service.ts`/`.module.ts` + `dto/`. Tests are `.service.spec.ts`/`.unit.spec.ts`.
- Separate cross-cutting concerns and infrastructure from the service (feature) modules and gather them in `src/common/`: `config/`·`db/`·`storage/`·`interceptors/`·`filters/`·`guards/`·`decorators/`·`errors/`. Group the imports in `AppModule` as `[공통/인프라]` and `[서비스]` too.
- For coupling between modules, prefer the event bus over direct imports (`@EventHandler(EventName)`).
- A unified response envelope (`TransformInterceptor`), global `ValidationPipe(whitelist)`, global `HttpExceptionFilter`, a single enum for error codes, a global auth guard + `@Public()` exceptions. Do not register these globals by hand in `main.ts`; **register them as `APP_PIPE`/`APP_INTERCEPTOR`/`APP_FILTER`/`APP_GUARD` providers in a `@Global CommonModule`**. CommonModule is the single entry point that imports/exports the infrastructure modules (DB, Storage).
- Commands: `pnpm build` (nest build), `pnpm lint` (`eslint --fix`), `pnpm format`, `pnpm test` (jest). DB (Drizzle): `schema.ts 수정 → db:generate → db:migrate`.
- A server that receives large JSON bodies (the sync server of a local-first app, etc.) sets the body limit explicitly (`app.useBodyParser('json', { limit: … })`) — with Express's default of 100KB, the first push of records accumulated offline is blocked with 413. Unit tests that use only small bodies cannot catch it, so have a "large first push" test (sonmat-lab, 2026-11-03).
