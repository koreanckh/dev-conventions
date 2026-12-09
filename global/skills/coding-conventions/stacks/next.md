# Next.js (공개 사이트) → `project/stacks/next/`

[코딩 컨벤션](../SKILL.md)의 보조 파일 — `stack` 값에 이 스택이 있을 때 그 코드를 쓰거나 config를 정하기 전에 연다. 공통 규칙은 본문에 있다.

- Next 16 / React 19 / TS 5.x. `target: ES2017` / `module: esnext` / `moduleResolution: bundler` / `jsx: react-jsx` / `strict` / `noEmit` / `isolatedModules` / next plugin. alias `@/*`.
- ESLint(flat `eslint.config.mjs`): `eslint-config-next/core-web-vitals` + `/typescript`. ignore: `.next/**`, `out/**`, `build/**`, `next-env.d.ts`.
- **주의:** Next.js는 버전마다 스캐폴딩이 크게 바뀐다(이 스냅샷은 Next 16 · flat config 기준) → 코드 전에 설치된 버전 문서/deprecation 확인. 가능하면 `create-next-app` 산출물에 이 값들을 병합.
