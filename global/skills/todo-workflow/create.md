# Creating a new to-do — issue first, to get the number

Companion to [todo-workflow](SKILL.md) — open it once you have decided to create a new to-do. You should already have looked for an existing item for the same thing, following "Creating or proposing a new to-do" in the main file. The md skeleton is "To-do md file template" in the main file.

The number has to come from GitHub, so **create the issue first.** The SSOT for the content is still the md; GitHub only issues the number. **Finish steps 1–4 below in the same turn** — a `draft-` file must not remain in a commit.

1. **Write the draft** — fill in `docs/to-do/draft-<주제>.md` following the template. Leave the number slot (`#000`) and the `이슈:` line empty.
2. **Create the issue → get the number → put it in the Project** — do not put a number in the title yet (you do not know it). Do not use `--project`; add it afterwards with `item-add` (→ "Cautions" below).
   ```sh
   # without Project permission, have a person get it first → github-setup.md
   URL=$(gh issue create --repo <owner/repo> \
     --title "<제목>" \
     --body-file docs/to-do/draft-<주제>.md \
     --label "status:대기" --label "priority:<상|중|하>")
   N=${URL##*/}                  # issue number (e.g. 7)
   NNN=$(printf '%03d' "$N")     # form used in files and documents (e.g. 007)
   ITEM=$(gh project item-add <project-number> --owner <project-owner> \
     --url "$URL" --format json --jq .id)   # use this id as is when changing Status
   ```
3. **Fix the number** — rename the file and fill in the number inside the md.
   ```sh
   mv docs/to-do/draft-<주제>.md "docs/to-do/$NNN-<주제>.md"   # not git mv: the draft is usually still untracked
   ```
   - Title: `# TODO #$NNN: <제목>`
   - `번호:` `#$NNN`
   - `이슈:` `[<owner/repo>#$N](https://github.com/<owner/repo>/issues/$N) (미러 / 이 파일이 SSOT)`
4. **Update the issue** — prefix the title with the number and overwrite the body with the finalized md.
   ```sh
   gh issue edit "$N" --repo <owner/repo> --title "[ #$NNN ] <제목>"
   { printf '> **SSOT:** `docs/to-do/%s-<주제>.md` (이 이슈는 미러)\n\n' "$NNN"; \
     cat "docs/to-do/$NNN-<주제>.md"; } \
     | gh issue edit "$N" --repo <owner/repo> --body-file -
   ```

**With `todo-numbering: local`, open [local-numbering.md](local-numbering.md) before taking a number** — "the number GitHub returned" in steps 2–4 of this file is replaced.

## Cautions

- Right after creating the Issue, guarantee Project membership with `gh project item-add` (step 2 above). Auto-add is a safety net. With `gh issue create --project`, some gh versions query Projects (classic) as well and fail with the deprecation error (`Projects (classic) is being deprecated`), so that **issue creation itself fails** (gh 2.45.0, Ubuntu package — money-fab, 2026-10-29). The two-step way works regardless of version.
- **No issue, no number.** If `gh` fails or you are offline, leave it as `draft-<주제>.md` and do not make up a number. If you must let go in this state, report the draft path and the fact that it is unissued (for branch work, in the handoff's `다음 한 수`).
