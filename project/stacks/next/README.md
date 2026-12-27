# Next.js public site config scaffolding

> Source: snapshot of the real config of SuperMarkit `supermarkit-web` (2026-07-13). After copying, adjust to the installed versions and check with `pnpm lint`/`pnpm build`.
> ⚠️ Next.js scaffolding changes a lot between versions. This snapshot is **for Next 16 (flat `eslint.config.mjs`)**. For another version, start from the output of `create-next-app` and merge these values into it.

- `tsconfig.json` — ES2017 / bundler / `jsx: react-jsx` / next plugin / `@/*` alias.
- `eslint.config.mjs` — flat. `eslint-config-next/core-web-vitals` + `/typescript`, ignoring `.next`/`out`/`build`/`next-env.d.ts`.

Snapshot reference versions: pnpm 11.x, Next 16.2.6, React 19, TypeScript 5.x, eslint 9.x, `eslint-config-next` 16.2.6.
