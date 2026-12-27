# React / Vite frontend config scaffolding

> Source: snapshot of the real config of SuperMarkit `supermarkit-app` (2026-07-13). After copying, adjust to the installed versions and check with `pnpm lint`/`pnpm build`.

- `tsconfig.json` — project references root.
- `tsconfig.app.json` / `tsconfig.node.json` — app/tool split, strict set, `@/*` alias.
- `eslint.config.js` — flat. tseslint + react-hooks + react-refresh.
- `components.json` — shadcn (new-york) alias mapping. Keep the `@/*` alias matching in three places: tsconfig, `vite.config.ts`, and this file.

Snapshot reference versions: pnpm 10.26.x, TypeScript ~5.6, React 19, Vite 5.x, `@tanstack/react-query` 5.x + `@tanstack/react-router` 1.x, eslint 9.x, typescript-eslint 8.x.
