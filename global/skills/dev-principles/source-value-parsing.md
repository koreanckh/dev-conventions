# Interpreting values from external sources — separate principles from exceptions

Principles for code that interprets values received from an external source (data collection, external API) and **stores** them. Validation of request bodies and user input is out of scope. For the side that sends requests → [external-request-discipline](../external-request-discipline/SKILL.md); for why the raw response is stored → [long-running-jobs](../long-running-jobs/SKILL.md).

## Why this document exists (observed failures)

nowhere's jeonse/monthly-rent collection (the Ministry of Land's real-transaction API) stopped three times within a month because of odd values from the source (2026-12-03 · 12-05 · 12-27). One stop leaves a whole month of data for a district without an update. All three exposed the same weaknesses.

- **The problem was fixed without ever seeing the value.** The failure record said only "this field is not a number"; the value itself was not kept.
- **Nothing announced that the job had stopped.** The 12/27 case was found by chance while doing something else.
- **The handling was scattered across the parsing code.** Each fix added a branch on the spot, so nobody could tell the basic rule from handling bolted on after an incident.
- **The agent recommended "loosen every field by the same rule" and the user rejected it.** The right handling differed per case — a deposit of 0 was a real transaction and had to be accepted, for the previous deposit it was enough to blank that field, and for the area that row had to be skipped. One rule for all would silently discard even values never seen before.

## Principles

- **Principles live in the parsing code.** Define strictly, per field, the accepted format and the handling.
- **Exceptions live in one list, in one place.** Only values that do not fit the principle but have been checked and given a handling go there. For each entry write its name, when and where it occurred, and the handling (skip the row · blank only that field), and give each one a test.
- **A value never seen before, covered by neither, stops that processing unit (a month of data, etc.).** Do not guess it through or skip it. A value whose handling the principle already defines, such as "an empty required field skips the row and is counted", is not a value never seen before.
- **When stopping, leave the raw values of that row in the failure record.** Only by seeing the value can you decide whether to fix the principle or add an exception.
- **Make a stop show up where a person looks.**
- **Handle a new problem in one of two ways.** If the value is in fact normal, fix the principle. If the value is wrong, add an exception entry. Do not loosen the principle just to let that one case through.

## Cautions / known inconsistencies

- The observations come from a single repository, nowhere (to-do #169), and this principle was written before that implementation merged (2026-12-27). Check the result of fixing it with this structure in that PR.
- The means for "where a person looks" is not decided here. The project decides it.
