---
name: ui-color-tokens
description: When deciding a screen's colors, theme, dark mode, or design tokens, or when writing color classes in components, @apply, or cva variants
---

# UI color tokens

A rule to write screen colors as **pairs of role tokens** and to **protect those pairs with tests**. Apply it from the start even if you are not adding dark mode now — add dark mode after palette names have piled up and the defects all arrive in one commit (see "Cautions" below). Which colors to use (the visual direction) is decided not here but by the decision in the `design` parameter → "Decide the design first for work with a screen" in [agent-workflow](../agent-workflow/SKILL.md). Examples assume Tailwind CSS 3 + shadcn/ui (`cva`·`cn`).

## Principles

- **Use colors only through role tokens.** Define roles (page background, card background, text, accent, text on accent …) as CSS variables and expose only role names to Tailwind. **For every background role, provide the role for the text on it as a pair** (Material 3's `X` / `on-X`). Do not use palette names (`slate-900`, `white`) in components.
- **Name fixed colors too.** Where it is right not to follow the theme, such as an always-dark video background, use a named fixed color (e.g. `dark-surface`) instead of a palette name. Then the ban check below needs no exceptions.
- **A bundle holds the whole pair.** `@apply` classes and `cva` variants set background, text, and hover together. To set only the background and leave the text to inheritance, that background must be a role color.
- **States do not create new color pairs.** Use the same pair with opacity (`disabled:opacity-40`). A pair made separately to fix the dark disabled state (`disabled:text-white`) came out at 1.44:1 in light mode.
- **Choose colors only through variants.** Do not override with `className="bg-white"` at the call site — `cn` (tailwind-merge) replaces only the background and leaves the paired text (`text-accent-fg`), which gives white text on white.
- **Leave no blanks.** Declare `color-scheme` in every theme rule (otherwise form fields keep the browser's default colors). Give a color along with utilities that set only a size (`ring-offset-2 ring-offset-bg` — without a color it is Tailwind's default `#fff`).

## Setup / values — three tests that protect the pairs

The rules alone were not followed (see the failure table below). Put in all three together. For threshold values (contrast, ban regex) the test code is authoritative.

| Test | Fails when |
|---|---|
| Pair contrast | Reading the token file and computing light and dark contrast per pair, text is below 4.5:1 |
| Mixing check | The color classes of one element (bg·text·border·ring·ring-offset·outline …) contain both a color that follows the theme and a fixed color. "Does it follow the theme" is decided not from a list of color names but by whether the config points to a CSS variable and by comparing that variable's light and dark values. It also reads `@apply` in the global CSS |
| Palette name ban | A component contains a palette name. Include the end steps (`50`·`950`) and `white`·`black` in the regex — catching only 50–900 lets `slate-950`·`bg-black` through (widened in nskg `fe32322`) |

Reference implementation (nskg, Next.js 15.5 · Tailwind 3.4 · shadcn/ui): tokens in `lib/design/tokens.ts` and the variable block at the top of `app/globals.css`, contrast in `lib/design/__tests__/contrast.test.ts`, mixing and ring offset in `app/__tests__/theme-bridge.test.ts`, palette ban in `app/__tests__/token-adoption.test.ts`, a button that bundles the pair in `components/ui/button.tsx`.

## Cautions / known inconsistencies

**Repositories where palette names have already piled up — the trap of the "migration bridge".** Without a rule, nskg accumulated about 1,300 classes such as `bg-white`·`text-slate-900` (0 `dark:`). When dark mode was added, 43 files could not be moved at once, so a bridge was laid in the Tailwind config connecting some steps of `slate`·`indigo` to CSS variables. That single commit produced everything below at once, and review found one kind at a time, so it took six rounds to fix (nskg #039, 2026-09-04~07, contrast is the dark value).

| How it broke | Example | Contrast |
|---|---|---|
| Background follows the theme, text is fixed | `bg-indigo-600 text-white` button | 1.69:1 |
| Background follows the theme, text is a step missing from the bridge (`indigo-900`) | Pale accent notice box | 1.37:1 |
| Background is fixed (`bg-white/80`), text follows the theme | Header | 1.28:1 |
| The `@apply` bundle sets only the background (`bg-white`) and leaves the text to the call site | Global `.card` | 1.20:1 |
| Form fields without a background class + no `color-scheme` declared | Selects, inputs | 1.20:1 |
| Only `ring-offset-2` given, no color → Tailwind's default `#fff` | White edge on the focus ring | — |
| Connecting the missing step (`slate-950`) to a text role flipped the places that used the same name as a background | Code output pane | 1.27:1 |

If you have to lay a bridge, put in the three tests above first — do not leave review to find each kind of defect separately.

- Not checked on Tailwind 4 (CSS-first `@theme` config). The principles (role pairs, bundles, three tests) are the same; only the way to read "does the config point to a CSS variable" changes.

## Required project parameters

- `design` — the document with the visual direction decision. This document covers only how the decided colors are put into code.
- `stack` — examples assume Tailwind 3 + shadcn/ui. On another stack, take only the principles of role pairs, bundles, and the three tests.
