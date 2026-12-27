# Next.js (public site) → `project/stacks/next/`

Companion to [coding-conventions](../SKILL.md) — open it when this stack is in the `stack` value, before writing code for it or deciding its config. The common rules are in the main file.

- Next 16 / React 19 / TS 5.x. `target: ES2017` / `module: esnext` / `moduleResolution: bundler` / `jsx: react-jsx` / `strict` / `noEmit` / `isolatedModules` / next plugin. alias `@/*`.
- ESLint (flat `eslint.config.mjs`): `eslint-config-next/core-web-vitals` + `/typescript`. ignore: `.next/**`, `out/**`, `build/**`, `next-env.d.ts`.
- **Caution:** Next.js scaffolding changes a lot between versions (this snapshot is for Next 16 · flat config) → before coding, check the docs/deprecations of the installed version. If possible, merge these values into the output of `create-next-app`.
