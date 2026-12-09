# React / Vite (프론트 앱) → `project/stacks/vite-react/`

[코딩 컨벤션](../SKILL.md)의 보조 파일 — `stack` 값에 이 스택이 있을 때 그 코드를 쓰거나 config를 정하기 전에 연다. 공통 규칙은 본문에 있다.

- React 19 / Vite 5 / TS ~5.6. `target: ES2020` / `module: ESNext` / `moduleResolution: Bundler` / `jsx: react-jsx`. project references(`tsconfig.app.json`/`tsconfig.node.json`).
- strict 세트: `strict`, `noUnusedLocals`, `noUnusedParameters`, `noFallthroughCasesInSwitch`, `noUncheckedSideEffectImports`.
- 경로 alias `@/*` → `./src/*` (tsconfig + `vite.config` + `components.json` 일치).
- ESLint(flat): `js.recommended` + `tseslint.recommended` + `react-hooks` + `react-refresh`(`only-export-components: warn`, `allowConstantExport: true`).
- 네이밍/구조: 컴포넌트 파일 **PascalCase.tsx**. 공유 `components/shared/`, UI 프리미티브 `components/ui/`. 스토어 `<name>.store.ts`, API `api/<resource>.ts` + 공유 `api/client.ts`.
- 서버 상태 TanStack Query, `queryKey` = `['리소스명', '필터/액션']`. 폼 `react-hook-form` + `zod`.
- API 응답 `{ success: boolean, data: T }`. axios interceptor로 토큰 주입 + 401 처리.
- 명령어: `pnpm build`(`tsc -b && vite build`), `pnpm lint`(`eslint .`), `pnpm dev`.
