---
name: external-request-discipline
description: When writing or fixing code that sends HTTP requests to an external source (scraping), or when the agent probes a source to take measurements
---

# External request discipline

How code that scrapes pages meant for people, without a service key, sends requests to the source. Official OpenAPIs (service key, quota) are out of scope — there the quota is the discipline. Values that differ per source (interval, headers, block phrases) live in the axis declaration in the project code; this document sets only the principles that declaration must follow. For intermediate saves and resuming in collection that runs for tens of minutes or more → [long-running-jobs](../long-running-jobs/SKILL.md). For the side that interprets and stores the received values → [dev-principles](../dev-principles/source-value-parsing.md).

## Principles

- **One source = one axis.** For each axis, **declare speed (interval, concurrency) and shape (UA, headers, session) in one place**, and send requests only through the gate that applies that declaration. Do not call `fetch`·`httpx.get` directly around the code.
- **Blocking is not only about speed.** However slowly you send, you get blocked if the shape differs from a browser. Always set `Accept` explicitly — in nowhere the court auction site blocked a scripted client **after a single request**, although the body, cookies, and URL matched the browser and it was not an IP ban. Resending header by header showed that `Accept` alone was the trigger (blocked 2026-09-04, confirmed 09-07).
- **A timeout on every request.** Without one, a whole run hangs on a single request (nowhere, 2026-09-07: over 10 minutes). Fetching robots.txt is a request too.
- **Add jitter to the interval.** A perfectly constant interval is itself a bot fingerprint, and it remains however well the headers match. Jitter is only added upward — the declared interval is the lower bound. Let tests inject the source of randomness.
- **Blocks also arrive with HTTP 200.** Do not look only at the status code; check the body for block phrases and open the circuit (stop requests on that axis).
- **Do not swallow the gate's refusal.** It is a signal to stop the run, not the failure of one target. Do not record a blocked target as failed either — that eats into its retry limit, and the target is no longer scraped even after the block is lifted.
- **Manual and comparison scripts, and the agent's own measurements, use the same gate.** Bypass it and that is where the block happens.

## Cautions / known inconsistencies

- The source is nowhere `docs/conventions/external-request-discipline.md` (127 lines tied to nowhere's implementation); only the general principles were extracted here. Implementation such as header values and block phrases differs per source, so look at that repository's code.
- At the 2026-09-18 review this was held back until "scraping code appears in a second repository"; news-compare (collecting news publishers' HTML, 2026-10-22~) met that condition, and it was promoted on 2026-12-02.

## Required project parameters

- None. The axis declaration in the project code decides speed and shape per source.
