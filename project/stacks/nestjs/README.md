# NestJS backend config scaffolding

> Based on: Nest's official [`nestjs/typescript-starter`](https://github.com/nestjs/typescript-starter) `master` (checked 2026-07-29) + the dev-conventions type-safety and formatting rules.

Copy the files in this folder to the root of a new NestJS repo as a starting point. The template gives priority to the official starter and adds the team's common rules, such as `strictNullChecks`·`noImplicitAny` and 4-space for backends.

- `tsconfig.json` — based on the official starter: `nodenext` / ES2023 / `isolatedModules` / decorator metadata. By team rule, `strictNullChecks`·`noImplicitAny` on, `strictBindCallApply`·`noFallthroughCasesInSwitch` off.
- `tsconfig.build.json` — same as the official starter: extends `tsconfig.json` + excludes tests/specs (for nest build).
- `eslint.config.mjs` — based on the official flat config (`recommendedTypeChecked` + prettier), adding `no-explicit-any`/`no-unsafe-enum-comparison`/`require-await` off, `no-unsafe-*` warn, and the unused-argument rule.
- `.prettierrc` — 4-space, singleQuote, printWidth 200.

## To decide per project

- The basic template assumes an ordinary Nest app without `"type": "module"` in `package.json`. Only projects run as pure ESM consider `"type": "module"` together with import extensions and library compatibility.
- Full `strict: true` has a large effect on existing code and library types, so it is not turned on automatically. If needed, turn it on per project and resolve the build and test errors.
- Path aliases are not a default of the official starter, so they are not put in the template in advance. In a monorepo or a project that needs aliases, add `paths` together with the runtime resolution settings.

Reference versions: TypeScript 5.7.x, `@types/node` 22.x, NestJS 11.x, eslint 9.x, typescript-eslint 8.x. After copying, match the installed versions and check with `pnpm lint` and `pnpm build`.
