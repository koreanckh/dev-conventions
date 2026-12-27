# React / Vite (frontend app) → `project/stacks/vite-react/`

Companion to [coding-conventions](../SKILL.md) — open it when this stack is in the `stack` value, before writing code for it or deciding its config. The common rules are in the main file.

- React 19 / Vite 5 / TS ~5.6. `target: ES2020` / `module: ESNext` / `moduleResolution: Bundler` / `jsx: react-jsx`. project references (`tsconfig.app.json`/`tsconfig.node.json`).
- Strict set: `strict`, `noUnusedLocals`, `noUnusedParameters`, `noFallthroughCasesInSwitch`, `noUncheckedSideEffectImports`.
- Path alias `@/*` → `./src/*` (matching in tsconfig + `vite.config` + `components.json`).
- ESLint (flat): `js.recommended` + `tseslint.recommended` + `react-hooks` + `react-refresh` (`only-export-components: warn`, `allowConstantExport: true`).
- Naming/structure: component files are **PascalCase.tsx**. Shared ones in `components/shared/`, UI primitives in `components/ui/`. Stores are `<name>.store.ts`, APIs are `api/<resource>.ts` + a shared `api/client.ts`.
- Server state with TanStack Query, `queryKey` = `['리소스명', '필터/액션']`. Forms with `react-hook-form` + `zod`.
- API responses are `{ success: boolean, data: T }`. Token injection + 401 handling with an axios interceptor.
- Commands: `pnpm build` (`tsc -b && vite build`), `pnpm lint` (`eslint .`), `pnpm dev`.
