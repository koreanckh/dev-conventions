# GitHub labels, Project setup, and permissions

Companion to [todo-workflow](SKILL.md) — open it when labels are missing, when connecting a Project for the first time, or when `gh` reports a Project permission error (`not found`·`Resource not accessible`).

## Create the label set (once)

Change only `<owner/repo>` (= the `issues` parameter) and paste.

```sh
REPO=<owner/repo>
gh label create "status:대기"   --repo "$REPO" --color BFBFBF --description "대기 (다음에 진행)"
gh label create "status:진행"   --repo "$REPO" --color 1D76DB --description "진행 중"
gh label create "status:완료"   --repo "$REPO" --color 0E8A16 --description "완료"
gh label create "priority:상"   --repo "$REPO" --color D93F0B --description "우선순위 상"
gh label create "priority:중"   --repo "$REPO" --color FBCA04 --description "우선순위 중"
gh label create "priority:하"   --repo "$REPO" --color C2E0C6 --description "우선순위 하"
```

## Getting Project permission — a person does this in a regular terminal

The chat's `!` does not work (it is non-interactive, so it ends with `--hostname required when not running interactively`). The agent gives the person these instructions.

1. `gh auth refresh -h github.com -s project`
2. At `Press Enter to open ...`, **press Enter.** If you open the browser separately and approve without pressing it, gh never goes to collect the approval and the permission stays unchanged.
3. Enter the code in the browser and approve → it is done only when the terminal shows `✓ Authentication complete.`
4. Check: `X-Oauth-Scopes` in `gh api -i user` contains `project`.

The settings screen for fine-grained PATs does not offer Projects permission for personal accounts, but gh uses an OAuth token (`gho_`), so that is irrelevant — it is where the misconception "gh cannot handle Projects" comes from (dub, 2026-10-19).

## Project setup (once)

If `gh` cannot read the Project, first do "Getting Project permission" above → check with `gh project list --owner <project-owner>`.

1. In the Project's `Workflows` → `Auto-add to project`, select the target repository, set the filter to `is:issue`, and turn it on. If only some of the repo's Issues are TODOs, create a dedicated label and narrow the filter, as in `is:issue label:<전용라벨>`.
2. In the default workflows, turn on `Item added to project → Todo`, `Item closed → Done`, and `Item reopened → Todo`.
3. Issues that existed before Auto-add was turned on are not added retroactively, so add them once by hand:
   ```sh
   gh issue edit <N...> --repo <owner/repo> --add-project "<Project title>"
   ```
