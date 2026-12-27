---
name: <skill-이름>
description: <When this document must be opened — written as a situational trigger, in the form "When …". Keep phrases the user types in Korean.>
---

<!--
This file is the skeleton for a new global rule (skill). Copy it to `global/skills/<이름>/SKILL.md` and fill it in.
- `description` is a **trigger**, not a table of contents. From this one line the agent judges "should I open it now".
- Principles: (1) Self-contained — principles + values + cautions live inside this skill folder. Move sections needed only under a specific condition (per-stack values, procedures for some repositories only, one-time setup) to a companion file in the same folder (`<주제>.md`) and leave one line in the main file: "if <condition>, open `<주제>.md`". (2) Real config values go into real files under `project/stacks/<stack>/`·`global/enforcement/`, not into prose.
  (3) Do not hard-code values that differ per project; **refer to them by parameter name** and collect them under "Required project parameters" at the bottom.
- A rule that applies to every piece of work and is not followed once forgotten goes to `global/always-on.md`, not to a skill; a rule whose violation is an incident goes up to `global/enforcement/` (→ design §4 Q2).
- Delete this comment block when filling in, and keep the section order. Style references: `global/skills/todo-workflow/SKILL.md`, `global/skills/coding-conventions/SKILL.md`.
-->

# <Rule name>

<!-- One paragraph: what this rule covers + which parameters supply the values that differ per project. -->

## Principles

<!-- The non-negotiable core of this rule. A few short bullets. Do not write generalities the model already knows —
     acceptance test: "without this sentence, would the agent act differently?" -->
-

## Setup / values

<!-- If there are real setting values, keep them in real files and write only "what/why" here.
     If there are setup commands to copy and paste, use a code block. Otherwise delete this section. -->

## Cautions / known inconsistencies

<!-- Pitfalls, unresolved inconsistencies, version dependencies, and so on. If there are none, delete this section. -->

## Required project parameters

<!-- Only the parameters this rule refers to by name. If you create a new key, change `project/AGENTS.template.md` in the **same commit** — the key name is the contract between the global rules and the project. -->

- `<키>` — <what this rule does with that value>
