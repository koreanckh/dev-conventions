---
description: Analyze the raw material in inbox/ and normalize it into, or update, this repo's rule documents
---

# /import-conventions $ARGUMENTS

Analyze the raw material from other projects collected in `inbox/` (rule notes, configs, snippets) and turn it into rule documents that fit this repo's pattern, or **update existing documents**. Do not paste the raw material as is; rewrite it in this repo's style and structure, in English.

Take the "Adding a new rule" checklist in `AGENTS.md` and `global/skills/SKILL.template.md` as the basis.

## Procedure

1. **Collect the raw material** — read every file under `inbox/` (excluding `inbox/README.md`, `inbox/processed/`). If `$ARGUMENTS` gives a path, only that file/folder.
2. **Break it into topics** — split the content into rule topics (1 topic = 1 rule). If one file mixes several rules, separate them.
3. **Decide the layer + check for duplicates (important)** — for each topic, first decide the layer (enforcement / always-on / skill) by design §4 Q2, then compare with the existing `global/skills/*/SKILL.md`.
   - If the topic is already covered → **update** that document. Do not create a duplicate.
   - If values conflict (e.g. indentation 2 vs 4), do not overwrite arbitrarily; leave it under "Cautions / known inconsistencies" or check with the user.
   - If it is a new topic → create it with `cp global/skills/SKILL.template.md global/skills/<이름>/SKILL.md`.
   - **If it is a code design principle, do not create a new skill.** Add one file to `global/skills/dev-principles/`, and add one line each on when to open it to the table and `description` of its `SKILL.md`. Do not raise it as an always-on candidate (step 1 of "Adding a new rule" in `AGENTS.md`).
   - If it is an always-on candidate, first check whether it fits the 15-line budget of `global/always-on.md`. If it does not, move it down to a skill.
   - When putting it in a skill, consider **how often that skill is opened**. If it is opened often, add one line and leave the story of the incident only as project name and date. If it is needed only under a specific condition, send it to a companion file in the same folder ("self-contained" in `AGENTS.md`). Do not add generalizations that are not in the raw material (unobserved variants or alternatives) (2026-12-09).
4. **Separate values/settings** — real values such as config go into real files, not prose (stack config in `project/stacks/<이름>/`, permissions and hooks in `global/enforcement/`). If the raw material is an actual config, keep a byte-identical snapshot + a folder `README.md` (source, reference date/version).
   - **Refer to values that differ per project by parameter name**, and for a new key change `project/AGENTS.template.md` in the same commit.
5. **Follow the pattern** — each document: frontmatter (`name`·`description` as a "read when" trigger) + the template's section order + "Required project parameters" at the bottom.
6. **Update the index** — add or change one line in the "규칙 목록" table of `README.md` only when you created a new skill or its scope changed. Do not write single-rule fixes in the table. There is no separate pointer list — the skills' `description` is the index.
7. **Tidy the raw material** — move processed files to `inbox/processed/<YYYY-MM-DD>/` (do not delete them).
8. **Report** — summarize as a list: newly created / updated / conflicts that need the user's judgement.

## Principles

- If the topic classification or duplicate judgement is unclear, **check with the user before proceeding**.
- Do not copy the raw material as is — extract only the principles and separate the values into files.
- **Commit per topic (rule)** (always-on). Ask before pushing and before reinstalling with `./bootstrap.sh`.
