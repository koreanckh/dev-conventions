---
name: long-running-jobs
description: When writing or running a collection, batch, or training job that runs for tens of minutes or more (bulk collection from an external API, background/nohup runs, heavy work on a shared server), or when setting up a loop that waits for a batch or deploy to finish (`until … do sleep`)
---

# Long-running jobs

Rules for collection, batch, and training jobs that take tens of minutes or more per run. Such jobs reveal failure late, and the moment it is revealed, all the time spent until then is gone. Every rule below aims to **make failure visible early and, even on failure, avoid starting over**. Nothing here differs per project — where it runs and its resource limits are facts of the host, not of the project.

## Principles

### Do not start over after a failure

- **Write intermediate results to a file every N items, and skip the items already received when it runs again (resumable).** Write the result only once at the end and dying on the last item loses everything. money-fab's dividend collection (3,562 stocks) died after running for 40 minutes and lost all its results, and fetching them again took 56 more minutes (2026-10-29).
- **Store the raw responses of an external API (at least the original rows of the fields you use), and separate summaries and derived values into a function that rebuilds them from the raw data.** Parsing rules almost always have to be fixed after collection, and without the raw data you fetch again for every fix. With an API that has a daily call limit, it even slips to the next collection schedule (money-fab: fixing the parsing of the OpenDART financial collection three times meant 1,277 calls × 3, 2026-10-29).

### Make failure visible early

- **Before the full run, run a small sample (a few dozen items) once, all the way to the end. Deliberately mix in "items with an empty result" (0 history entries, 0 rows in the response).** The cause of the 40-minute failure above (selecting columns with an empty list gives 0 columns) was not caught because the small-input test had no empty item.
- **If you `submit` all tasks to a thread pool up front, make it stop at the first exception, or catch exceptions per item and collect them in a failure list.** When an exception leaves a Python `with ThreadPoolExecutor() as ex:` block, `shutdown(wait=True)` raises it **only after waiting for all the remaining submitted tasks**. At the first exception, discard the remaining tasks with `ex.shutdown(cancel_futures=True)`. Do not expect the `with` block to raise the exception right away.
- **Run Python jobs whose output is redirected to a file with `PYTHONUNBUFFERED=1` (or `python -u`).** stdout going somewhere other than a terminal is block-buffered, so if the job dies midway the progress log left in the buffer disappears with it and you do not know how far it got (money-fab: three runs were lost, 2026-10-28). Put it in run commands you give the user as well, and make `print(..., flush=True)` the default in CLIs that print progress logs.

### Loops that wait for completion must not hide errors of the condition command

In `until <조건 명령> 2>/dev/null | grep -q …; do sleep N; done`, even when the condition command **fails**, it is indistinguishable from "not finished yet". `journalctl --since "today 15:49"` (a time journalctl cannot read) failed every time, but `2>/dev/null` hid it, and a job that had already finished at 15:50:05 was waited for for 1 hour 38 minutes (money-fab, 2026-11-11).

- **Before setting up the loop, just run the condition command once.** If it errors, fix the command, not the loop.
- **Do not hide errors, and end the loop if the condition command fails.** Separate "false" (not there yet) and "failure" (the command is broken) into different exits. The exit code of `grep -q` after a pipe covers up the failure of the earlier command.
- **Put an upper time limit on the loop.** For waits where "not ready yet" is itself a command failure, so that errors have to be hidden (DB readiness, etc.), the limit is the only safeguard → the postgres readiness check in [deployment](../deployment/SKILL.md).
- Write times as absolute values (`"2026-11-11 15:49"`), not relative expressions (`today 15:49`).

### Re-check measured assumptions over the whole period

- If you use a **property of the source** learned by measurement (missing values, range, format) as a design assumption, then after the full collection also run a **check of that assumption over the whole period** (e.g. the number of rows for that group per period) and leave the result in the measurement record. A measurement at one point in time is only a fact about that point.
- Why: "financial companies have 0 rows in DART's key accounts" was confirmed with the 2017 annual report alone, and the decision record said "financials drop out by themselves", but from the 2023 third-quarter report financial companies appeared too. Banks and insurers had mixed into the ranking, commentary on the results had already been written, and it was found only right before the merge (money-fab, 2026-10-29).

### On a shared server, confine it with a hard limit

Rules for servers where the agent's terminal and heavy jobs live in the same systemd user slice.

- Run heavy jobs with a **hard limit**. If it is exceeded, only that job is killed by the kernel OOM (exit 137).
  ```sh
  systemd-run --user --scope -p MemoryMax=<실측 최고치+여유> -p MemorySwapMax=0 -p CPUQuota=<n>% \
    nice <명령>
  ```
- **Do not use `MemoryHigh` or swap to "slow it down when exceeded".** When pressure rises, systemd-oomd picks **another** cgroup with a large amount to reclaim — on chois it was not the test process but two Claude Code terminal ptys that died (2026-10-27). `CPUQuota` only slowed things down and was safe.
- Even within a hard limit, pressure on the whole account rises. For long-running jobs attach a watchdog that periodically reads `memory.pressure` (cgroup v2) and stops the job if high pressure persists.

## Setup / values

- To set limits with `systemd-run --user` without sudo, the cpu and memory controllers must be delegated to the user slice. Check: `cat /sys/fs/cgroup/user.slice/user-$(id -u).slice/user@$(id -u).service/cgroup.controllers` contains `cpu`·`memory`.
- A measured example of watchdog thresholds (chois, dev account): read every 2 seconds and stop if `some` > 30 · `full` > 20 persists 3 times in a row. Measure again on other hosts.

## Cautions / known inconsistencies

- All observations come from money-fab (Python and shell, 2026-10-28~11-11). This document has not checked the default thread pool and buffering behaviour of other languages — the principles (resume, stop early, flush buffers) are the same, but check the API in that language's documentation.
- While a long run is reading the working tree, do not change that clone's checkout. Decide before the run where handoffs and to-dos will be edited in the meantime → [handoff — where to edit `docs-branch` documents](../handoff/docs-branch-edit.md).
- Do not use `pkill -f` to kill a process started on a server → "Shell scripts" in [coding-conventions](../coding-conventions/SKILL.md).

## Required project parameters

- None. The project code decides the paths for intermediate saves and raw responses, and resource limits are measured on the host that runs it.
