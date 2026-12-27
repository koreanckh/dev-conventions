---
name: coding-conventions
description: When writing code (including log levels and test isolation), or when setting stack defaults such as lint, formatting, tsconfig, commits, staging, and version pinning
---

# Coding conventions

Rules on how code is written in a project. (Domain/product logic rules do not go here.)
The **common rules** below apply to every project as they are; for the **per-stack defaults**, start by placing the actual config files from dev-conventions `project/stacks/<stack>/` in the project (→ the `stack` parameter).
Per-stack values record their source and reference version in each stack folder's README. NestJS starts from the official starter and adds the team's type-safety and formatting rules; Vite/React and Next.js are based on real project configs.

## Common rules (apply to every project)

### Package manager · workspace
- Use the package manager in the `package-manager` parameter (the default suggestion for node projects is pnpm). Pin the version with the `packageManager` field in `package.json`. Read `pnpm` in the command examples below as this parameter's value.
- When several repos sit in one workspace: treat each repo as an independent Git repo, and for code changes `cd` into that repo and run Git inside it. Do not `git add` files of a sub-repo from the root.
- For pins that **only check** a tool version (uv `required-version`, `engines`, etc. — they merely fail on a mismatch and do not install anything), use **a version every development machine can get through its actual install path**. Do not take the version currently installed on this machine as the reference. If the path gives only the latest stable release, as Homebrew does, that stable release is the reference; when it moves up and the check breaks, raise the pin and the lock together and then align all machines with the same command (`brew upgrade <도구>`). Pins that fetch the exact version themselves (corepack's `packageManager`, the Python that uv downloads) are not covered (dub, 2026-10-17 — another machine could not get a pin matched to one machine).
- Projects that check the licenses of new dependencies look **down to the transitive dependencies in the lock**. After updating the lock, go through all the license metadata of the installed distributions (License-Expression·License·classifier), and where it is empty or `Other`·`UNKNOWN`, read the original LICENSE in the repository (dub, 2026-10-18 — one transitive dependency with empty metadata had internal-evaluation-only terms).

### Commit messages — Conventional Commits
- Format: `type(scope): 설명`.
- type: the list in the `commit-types` parameter. The default suggestion is `feat`, `fix`, `chore`, `refactor`, `style`, `docs`, `wip`.
- `wip` is **only for commits that interrupt a session** (leave it on the work branch, and upload the matching handoff separately to `docs-branch`) → [handoff](../handoff/SKILL.md). When merging the branch, squash it or rewrite it with a proper type.
- scope is the module/feature name (`feat(notification):`, `fix(auth):`, `refactor(db):`).
- The description may be in Korean. Append issue references in the form `(#12)`.
- Not enforced with commitlint; **kept as a convention** (not installing the tool is the default).

### Staging
- Write **the paths you changed one by one**. Do not use `git add -A`·`git add .` — artifacts produced by verification and builds, and untracked files the user left behind, get carried along.
- **After running verification, look at `git status` again before committing.** Verification tools sometimes modify tracked files. If you see a change you did not make, do not include it; find out the cause.
- Why: the user's untracked files, and files created or modified by verification, ended up in commits (nowhere·mulzipsa, 2026-09-18). If it leaks again, raise it to a permission `ask`.

### pre-commit hook — husky + lint-staged
- `.husky/pre-commit` is the single line `pnpm exec lint-staged`.
- Install the hook through the `"prepare": "husky"` script in `package.json`.
- lint-staged runs `eslint --fix` only on changed files (+ `prettier --write` if there is prettier).
- **Before** editing code, check the target repo's `eslint.config.*`/`.prettierrc` and follow its formatting rules (e.g. `tabWidth`). Commit while ignoring the settings and a reformatting diff appears at review/merge time.
- In a repo that has adopted the hook, bypassing it (`--no-verify`) is **forbidden**.

### Verification gate (when code changes)
- Before reporting "passed", **actually run** the command in the `verify` parameter (`verify-quick` for small changes) and leave the result. No claims of completion without running it.
- For logic that suits TDD: failing test → minimal implementation → pass, in that order.
- When you add a check (a guard, the failure branch of a verification script), **make it fail on purpose once** and see that it gets as far as the failure message. Run only the normal path and a bug remains where the code that should report failure breaks only on failure — the same reason as seeing the failing test first.
- **Chain the commit after the check with `&&`** — with `;` it commits even if the check fails (doume, 2026-12-03). Also **do not filter the output at the end of a pipe.** A pipe's exit code is that of the last command (`grep`, etc.), so even if the check fails, `| grep … && git commit` goes ahead. Send the output to a file, judge by the exit code, and then look at only the lines you need (`./scripts/check > <로그> 2>&1 && grep … <로그>`), or use `set -o pipefail` (dub, 2026-10-18).
- **Do not skip verification even if only documents changed.** Documents can be subject to lint/format too — ruff 0.17 also format-checks Python code blocks inside Markdown (dub, 2026-10-18). Run the formatter on documents where you put code blocks, or let the project decide whether to take docs out of the checks.
- Keep changes in small, verifiable units.

### Test isolation
- Tests **do not use the app's default state and log paths (production files).** In the test setup (an autouse fixture for pytest), redirect the default paths to a temporary directory, and close and detach log handlers a test attached when it ends. Have a regression test for "even when run without arguments, no file handler points under the repository's state", and once, after running the whole suite in an empty checkout, check that no production directory (`state/`, etc.) appears.
- Why: tests run in a production checkout left fake `ERROR`s in the production log, nearly mistaken for an outage (news-compare, 2026-11-09).

### Log levels
- Decide the level by **the event at the moment that line is written**, not by the final outcome of the request — at reception the outcome is unknown, and a failure is logged separately where it fails. Connect lines through a request identifier (trace_id, etc.).
- **ERROR** = our system or an external dependency failed and a person has to act. **WARNING** = a request refused according to the rules (4xx), or something that failed but was carried on by fallback handling. **INFO** = major events of the normal flow (request received, state change, completion). **DEBUG** = per-item details (turned off in production).
- Refusing client input according to the rules is not an ERROR. A problem found by a validation API (a duplicate, etc.) is that API's normal result, so it is INFO.
- Do not record failures with `print` — it has no level, so it shows up in neither the error panel nor the error log. Wherever you catch an exception and only return a response, always leave a log.
- Log input values needed for reproduction in production (request bodies, etc.) at INFO, not DEBUG (mask secrets and personal data).
- Before lowering a level, check **who actually looks at that level**. If no one looks at WARNING, keep external dependency failures that need action at ERROR and leave a to-do to create a place that watches WARNING — lowering it by the book nearly lost the only signal that had revealed an external API outage.
- Why: 4xx refusals filled the error panel and buried the real errors, and failures left with `print` were not caught anywhere (company Django API, 2026-11-09).

### Comments
- Comment the **non-obvious parts**: business intent, invariants, queues/idempotency, payment semantics, integration constraints, and so on.
- **Do not casually delete comments that were left in place.**

### Generated files
- **Do not directly edit** auto-generated files covered by the `generated` parameter (e.g. route trees, schema gen output).

### Indentation
- **Backends use 4-space indentation uniformly, regardless of language/framework** (fixed at 4-space for the backend layer, whether Nest/TS or another language). If there is a formatter, enforce it with that value (e.g. Prettier `tabWidth: 4`).
- Frontends use 2-space (convention). Why: keeping one indentation value across the backend codebase even as stacks change removes noise from diffs and reviews.

### Shell scripts
- When a non-ASCII character (Korean, etc.) comes right after a variable, wrap it as `${var}` (`"${pin}이 없다"`; `$pin이` is forbidden). When in doubt, always `${var}`. Why: the default bash 3.2 on macOS reads the first byte of the Korean character as part of the variable name, so the value goes missing or the script dies under `set -u`. It does not reproduce on Linux bash, so CI cannot catch it (dub, 2026-10-16).
- When killing a process such as a dev server, do not use `pkill -f '<패턴>'`. Find the PID by port (`ss -ltnp 'sport = :<포트>'`) and kill only processes of your own uid. Why: sent by an agent through its tool shell, that command line itself matches the pattern, and the tool shell dies with it (ending without output). A production process running under another uid on the same host may match the pattern too (sonmat-lab, 2026-11-03).

## Per-stack defaults (`project/stacks/<stack>/` for the `stack` parameter)

Actual config is kept as **files**, not prose. The summary and pitfalls per stack are in `stacks/<스택>.md` in this folder, and for values the template files linked there are authoritative.
> The source, reference date, and version are recorded in each `project/stacks/<stack>/README.md`. After copying, adjust to the installed versions and check once with `pnpm lint`/`pnpm build`.

**For each stack in the `stack` value, open its file before writing code for that stack or deciding its config.** If there are several stacks, open each. Stacks not in the list (fastify, Godot, etc.) follow only the common rules.

- NestJS (backend) → [stacks/nestjs.md](stacks/nestjs.md)
- React / Vite (frontend app) → [stacks/vite-react.md](stacks/vite-react.md)
- Next.js (public site) → [stacks/next.md](stacks/next.md)
- Flutter → [stacks/flutter.md](stacks/flutter.md)
- Python → [stacks/python.md](stacks/python.md)
- No build (Chrome Extension MV3, etc.) → [stacks/no-build.md](stacks/no-build.md)

## Known inconsistencies (worth cleaning up)
- Only the backend (api) has a Prettier config file. Frontends (app/web) rely on ESLint alone → formatting rules are not unified across repos.
- Indentation: 4-space for the backend is settled as a common rule (see "Indentation" above, enforced by Prettier). 2-space for the frontend is only a convention, not enforced by a formatter → whether to enforce frontend formatting is undecided.
- commitlint is not installed, so the commit convention relies on custom. If you adopt it, be sure to include `wip` in the allowed types — leave it out and session-interrupting commits are blocked by the hook, while `--no-verify` is forbidden too, so there is no way out.

## Required project parameters

- `package-manager` — commands, the lockfile, and the `packageManager` field all come from this value. The default suggestion for node projects is pnpm.
- `stack` — which `project/stacks/<stack>/` config the project started from. This value picks the file to open in "Per-stack defaults" above.
- `commit-types` — the list of Conventional Commits types this repository uses. Without `wip`, write session-interrupting commits with a proper type too.
- `generated` — the list of auto-generated artifacts not to edit directly.
- `verify` / `verify-quick` — the commands actually run at the verification gate.
