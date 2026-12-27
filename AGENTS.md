# dev-conventions repository guidance

This repo is the **single source of truth (SSOT) for development rules**. Rules are not copied into projects but **installed in the environment (globally)**; a project holds only the **values and facts** those rules refer to by name.
A document repo with no build/lint/test. The design rationale is `docs/specs/2026-09-18-engineering-system-v2.md`, and the rules below apply as they are when working in this repo.
(This block is a dogfooding example that applies the `project/AGENTS.template.md` pattern to this repo too.)

## Common rules

- Commits: Conventional Commits (`type(scope): 설명`, where scope is `skills`/`enforcement`/`project`/`install`/`readme`, etc.).
- **Write what agents read in English**: skills (including `description`), always-on, agent definitions, commands, templates, this file. Keep in Korean the strings that scripts, labels, and existing project documents match literally, the phrases the user types (triggers), and the formats shown to the user. `README.md` is for the user and stays in Korean; leave `inbox/` and `docs/specs/` as they were written (2026-12-27).
- Keep rule documents (skills) **self-contained within the skill folder** (principles + values + cautions inside that folder, not split into other skills). Put what is always needed in `SKILL.md`; move **sections needed only under a specific condition** (per-stack values, procedures for some repositories only, one-time setup) to a companion file in the same folder and leave one line in `SKILL.md` saying "when to open which file". The whole body of a frequently opened skill uses context every time (2026-12-09).
- Do not spell setting values out in prose; keep them as **real files** in `project/stacks/<stack>/`·`global/enforcement/`. Documents hold only the "why".
- **Do not write values that differ per project in the rule body.** Refer to them by parameter name, and keep the list under "Required project parameters" at the bottom of each skill and in `project/AGENTS.template.md`. When adding or changing a key, change both **in the same commit** — the key name is the contract between the global rules and the project.
- The "규칙 목록" table in `README.md` has one line per skill. Change it only when a skill is created or removed or its scope changes. Do not change it when fixing a single rule — appending history at every fix grew the table to 7,600 characters (2026-12-27).
- Do not casually delete comments that were left in place.
- If work on a branch spans several sessions, leave `docs/handoff/<브랜치명>.md` (→ `global/skills/handoff/SKILL.md`). **Push the work branch first, and commit the handoff document itself directly to `main`** (this repo's `docs-branch` is `main`). Do not create one for document work that finishes on main in one session.
- merge: direct — in this repo the work session gets approval and merges right away (→ `global/skills/merge-pr/SKILL.md`). There is no build, so batching saves nothing, and there are no to-dos, so there is no place to put the `병합 대기` mark a merge session would read.
- The default way of working is **lightweight mode**. Handle changes with clear scope and completion conditions that are local and easy to revert directly, without a separate spec/plan, and verify in proportion to the risk of the change. Use the heavy planning and subagent flow only on explicit request or for high-risk work, after approval.

## Structure

```
global/        installed in the environment (globally). Three layers of enforcement
  always-on.md          the few rules that are always loaded. 15-line budget
  skills/<name>/SKILL.md  rule body. `description` is the "read when" trigger
  skills/<name>/*.md      conditional companion files. `SKILL.md` decides when to open them
  skills/SKILL.template.md  skeleton for a new skill (used only inside this repo)
  agents/<name>.md      subagent definitions. Skills decide when to call them
  enforcement/<agent>/  real permission and hook files. The layer the model cannot bypass
project/       scaffolded into projects (templates + stack config)
install/       targets (install mapping) · lib/dc_install.py (install behaviour) · apply-conventions.md
inbox/         raw material from other projects. Normalized with `/import-conventions`. Processed items go to `inbox/processed/`
docs/specs/    design documents
bootstrap.sh   once per PC. Global install — `--dry-run`/`--check`/`--copy`/`--uninstall`
```

- `global/` gets installed, so **do not make relative links to paths outside it.** Only links between skills (`../<name>/SKILL.md`) remain valid after installation. Point to other files in the repo in words, as in "dev-conventions `<경로>`".
- For `project/*.template.md` (document skeletons), leave only the filled-in result in the target repo. Do not copy the template file itself.
- Do not edit global settings files (`~/.claude/settings.json`, etc.) directly. Change the original and reinstall.

Use `/import-conventions` to add rules in bulk and `/apply-conventions` to apply them to a target project. When defining a new rule, use the checklist below.

## Adding a new rule (in exactly this order)

1. **First decide which layer it belongs to** (design §4 Q2). Violating it is an incident → `global/enforcement/`. It applies to every piece of work and is not followed once forgotten → `global/always-on.md` (only within the 15-line budget). It is needed only in a specific situation, or is a procedure over 30 lines → skill. If it is a code design principle, do not create a new skill; add one file to `global/skills/dev-principles/`, and add one line each on when to open it to the table and `description` of its `SKILL.md` (2026-12-27 — a principle needed only for collection code was put in always-on, every session ended up reading it, and it was moved).
2. **Do not write from scratch.** Start with `cp global/skills/SKILL.template.md global/skills/<이름>/SKILL.md`. Keep the frontmatter (`name`·`description`), the section order, and "Required project parameters" at the bottom.
3. `description` is a **trigger**, not a table of contents. Write it in the form "When …" so that the agent can decide from that one line whether to open it.
4. References for style/depth: `global/skills/todo-workflow/SKILL.md`, `global/skills/coding-conventions/SKILL.md`.
5. If there are values/settings, use real files, not prose: stack config in `project/stacks/<이름>/` + a `README.md` in that folder (source, reference date/version), permissions and hooks in `global/enforcement/`. If taken from a real project, keep a byte-identical snapshot.
6. If you refer to a new parameter, add a line to `project/AGENTS.template.md` in the same commit.
7. Add one line to the "규칙 목록" table in `README.md`.

## Provider entrypoints

- Use `AGENTS.md` as the only original of the repository instructions.
- Keep `CLAUDE.md`, `GEMINI.md`, `.agents/rules/repository.md` as thin provider adapters that refer to `AGENTS.md`, and do not duplicate common instructions in them.
- Put instructions that work only in a specific provider in that provider's directory only when they cannot be expressed as common instructions, and document why they are provider-specific.
