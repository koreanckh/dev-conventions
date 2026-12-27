---
name: dev-principles
description: When writing or fixing code that interprets values received from an external source (data collection, external API) and stores them, or when a collection job or batch stopped because of a value from the source and you are fixing it — the index of development principles. One file per principle; open only the one that applies
---

# Development principles

An index of principles for **how code is designed**. There is one file per principle; open only what applies to the current situation from the table below. Do not read them all. For format, tools, and commit rules → [coding-conventions](../coding-conventions/SKILL.md); for work procedure → [agent-workflow](../agent-workflow/SKILL.md).

## Principles

| When | Open |
|---|---|
| Writing or fixing code that interprets values received from an external source (data collection, external API) and stores them · fixing a collection job that stopped because of a value from the source | [source-value-parsing.md](source-value-parsing.md) |
| Merging duplicates or moving structure · making a `refactor` commit | [refactoring-principles](../refactoring-principles/SKILL.md) |
| Writing or fixing code that uses DB/transactional resources | [transaction-management](../transaction-management/SKILL.md) |

## Required project parameters

- None.
