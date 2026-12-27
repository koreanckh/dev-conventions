# Track units (`handoff-unit: todo`)

Companion to [handoff](SKILL.md) — open it before reading or writing a handoff in a repository with `handoff-unit: todo`.


The default form relies on "delete when merged", but that moment never comes in repositories where **most work is committed directly to `main` so there is no merge point, or where one track spans several branches and weeks while several tracks live at once**. Only then change the unit to the to-do track, and record the reason in `decisions`.

- **Two files.** `<handoff>/handoff.md` is the **index** (≈30 lines) — one line per open track (to-do, status in a phrase, next move, track document). `<handoff>/handoff-<todo번호>.md` is the **track document** (≈80 lines, exactly [template.md](template.md); `브랜치` in the header is the track's current branch). A track that will not outlive 2–3 sessions needs only its index line.
- **Split index lines for sub-tracks that run at the same time.** There is one claim mark per line, so with two parallel tracks on one line neither session can mark. Mark each line separately — "running" written in the track document does not count as a mark, because other sessions do not look for marks there (nowhere #176, 2026-12-11).
- **Do not write history, figures, or production state in the index.** Do not record quickly-stale values such as "the sha now in production"; keep only **the command to check it**. The one exception is the claim mark, which expires by time (→ the principles in the main file).
- **Figures, observations, and deploy records go only into the to-do.** The track document points to that section by path.
- **Delete when the to-do closes, not on merge.** In the same commit that moves the to-do to `done/`, delete the track document and the index line. Do not "keep it with a closed mark" — the authoritative copy is the to-do in `done/`, and old content remains in `git log -p`. When several to-dos point to one track document (a `/kickoff` bundle), do not delete it when one of them closes. Move it to a remaining to-do's number (`git mv`), fix the index lines, and delete it when the last to-do closes.
- Overwriting, conversation-only content, no secrets, and going straight to `docs-branch` are the same as in the default form.

## Failure mode — the handoff becomes a record store

Once there is no deletion point, the handoff grows by doubling as a **session journal** (each session adds a 「▶ 날짜」 section at the top = effectively append), an **observation log** (nightly figures), and a **production status board and lessons collection**. Then **the authoritative copy flips** — records appear that exist only in the handoff and not in the to-do.

- Signals: the track document exceeds 80 lines or the index 30 · "now" differs within the same document · dated sections pile up · figures are in both the to-do and the handoff · a handoff file remains for a to-do that went to `done/`.
- Measured (nowhere, 2026-10-02): a merged file of 1,311 lines. The production sha and track states differed from reality, and some production records existed only in the handoff. The cause was a single project exception: "do not delete even when finished".
- Order of repair: move figures and decisions that exist only in the handoff into to-dos → move reusable pitfalls into project documents (pitfall list etc.) or inbox candidates → overwrite the index and track documents → delete files of closed tracks.
