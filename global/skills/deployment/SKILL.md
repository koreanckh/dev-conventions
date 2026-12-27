---
name: deployment
description: When creating or changing Docker, GitHub Actions, production deploys, or rollbacks, when writing a systemd unit for a service that runs on a server, or when writing a script or healthcheck that waits for a DB container to be ready, locally or in CI
---

# Deployment conventions

Sets the **boundaries between build, release, production deploy, rollback, and verification** for services that use Docker images and GitHub Actions.
Concrete server addresses, ports, domains, and secret values differ per project, so record them in the operations document the `ops` parameter points to and in executable workflows/scripts. Below, `ops` means that document; its default is `DEPLOY.md` at the repo root.

## Principles

- **Separate the build from the production deploy.** The application repo's CI builds the image and pushes it to the registry; a separate job or an infra repo runs the production deploy explicitly.
- **Deployable artifacts must be immutable.** Do not rebuild the same commit; deploy and roll back by `sha-<short-sha>` or image digest. `latest` is a pointer for convenience, not evidence of deploy history.
- **Production deploys need explicit approval by default.** The basic flow is: a push to `main` creates the image → deploy a verified tag with the production `workflow_dispatch`. If fully automatic deploys are needed, state the impact of failure, rollback, and approval policy separately in `ops`.
- **Do not mix state boundaries.** Check `구현`, `로컬 검증`, `커밋`, `push`, `이미지 생성`, `운영 배포`, `공개 검증` (implementation, local verification, commit, push, image creation, production deploy, public verification) each on its own. Do not report the success of an earlier step as the success of a later one.
- **Do not put production secrets in the image.** Separate build-time values that may be public from server-only runtime values, and inject runtime secrets from the GitHub production Environment or an equivalent secret store.
- **Prepare the rollback before deploying.** The last good image tag, the command to revert, the healthcheck, and the DB compatibility range must be known before the deploy.
- **Maintain executable files and documents together.** When a workflow, compose file, or deploy script changes, update `ops` in the same change. If the document and the executable differ, report the difference on the basis of the current executable and correct the document.

## Standard deploy flow

```text
main push/tag
  → CI verification
  → Docker image build
  → registry push (:sha-xxxxxxx, plus :latest/:1.2.3 if needed)
  → manual production approval, tag selection
  → pull and start on the server
  → local healthcheck
  → nginx/ingress switch and verification
  → check the public URL and the actual version
  → clean up the previous instance/unused images
```

The recommended file layout is as follows. If the project structure differs, keep the roles and write the paths in `ops`.

```text
.github/workflows/
  build-image.yml          # only builds/pushes the image from verified source
  deploy.yml               # production deploy, tag input, and approval boundary
deploy/
  docker-compose.prod.yml
  nginx/
  scripts/
    deploy.sh
    healthcheck.sh
DEPLOY.md                  # per-project operations SSOT (= default of `ops`)
```

## Choices to state per project

The deployment conventions do not silently pick a default among the choices below. When starting a project or changing its deploy structure, leave the decision and the reason in `ops` (and `decisions`).

### Where the deploy runs

| Method | Fits when | Required cautions |
|---|---|---|
| Self-hosted runner on the production server | Deploying locally on a single trusted server without SSH transfer | Restrict who can access the runner, production Environment approval, dedicated user and work path, lock against concurrent deploys |
| GitHub-hosted runner → SSH/SCP | Separating the production server from the CI environment | Least privilege for the SSH key, host key verification, cleanup of temporary uploads, network access restriction |
| Separate CD/orchestrator | Several servers, clusters, or autoscaling are needed | Declarative state, rollout/rollback timeout, platform health probe |

Do not guess the actual server location from a `self-hosted` label or a variable name such as `LIGHTSAIL_HOST` alone. Check the actual runner settings and the workflow run log.

### Container replacement strategy

| Method | Choose when | Recovery on failure |
|---|---|---|
| Simple recreate | Single instance, a short interruption is acceptable, low traffic and complexity | pull/up again with the last good tag |
| blue/green | Minimizing interruption, several services, fast traffic return needed | If the new color fails health, do not switch; if it fails after switching, restore the previous upstream |
| rolling/canary | Several replicas, gradual exposure and observation needed | Define automatic rollback conditions and the metrics to watch before deploying |

In blue/green, start the new instance first, let it pass the healthcheck, and then switch nginx/ingress. Do not remove the previous instance before confirming the switch.

### Boundaries between repos and services

- In a single-service repo, the same repo may own both the image build and that service's deploy workflow.
- For a product with several independent images such as web/app/api, first consider having each code repo build its own image and a separate infra repo own compose, nginx, per-service tags, and the overall deploy order.
- If several repos use the same server, separate the root directory and loopback port per service. Assign one owner for nginx's `default_server`, shared `map`s, and certificate/ACME paths.
- Even if each service can be deployed independently, mark in the release document the boundaries that must move together, such as contract changes, DB schema, and shared nginx changes.

## Image versions and releases

- Create a `sha-<short-sha>` tag for every `main` image. If possible, put the full Git SHA, application version, and build time in OCI labels too.
- `latest` on the default branch may exist for development convenience, but use immutable tags or digests in production deploy and rollback records.
- If you use a `v1.2.3` Git tag, generate the image tag by a consistent rule, such as `1.2.3`. With independent versions per repo, it must be possible to choose a tag per service.
- Leave the requested tag and the digest actually pulled, or the runtime version, in the deploy log. Do not assume it is the same image just because the tag string is the same.
- The image build job and the deploy job each use least privilege. In general `contents: read`, `packages: write` is enough for build, and `contents: read`, `packages: read` for deploy.

## Settings and secrets

### Build-time values

- Pass values baked into the image, such as the browser bundle, sitemap, canonical, OG, and public API URL, as build args or CI variables.
- `NEXT_PUBLIC_*`, `VITE_*` can become public in the final bundle even if the name contains a word that looks like a secret. Do not put sensitive values in them.
- Write in `ops` that when a build-time value changes, the image must be rebuilt for it to take effect.

### Runtime values

- Inject the DB URL, API secrets, service-role key, and encryption keys into the server env from the GitHub production Environment or an equivalent secret store.
- If the env file is regenerated on every deploy, restrict its permissions to `600` and check that no required value is empty before replacing the container.
- Do not leave secret values themselves in workflow logs, `ops`, compose, or example env files. Record only the names needed and where they are issued.
- Distinguish the update policy of public/default env from that of secret env. Do not leave it unclear whether the existing file is preserved or regenerated on every deploy.

## Deploy safeguards

- The production job uses GitHub `environment: production` or an equivalent approval and secret boundary.
- Have a concurrency policy or a server-side lock that prevents concurrent deploys of the same service.
- Before starting the deploy, check that the target tag exists in the registry and has passed CI verification.
- Bind containers only to `127.0.0.1` where possible and route external traffic through nginx/ingress.
- For nginx changes, reload after `nginx -t` succeeds. If the new config fails, restore the previous link/config and keep the existing healthy container.
- For healthchecks, check at least a server-internal endpoint and the public domain separately. For services that need authentication, use a dedicated non-public health endpoint or a TCP check.
- If a failed public healthcheck is tolerated because of initial DNS/TLS setup, limit that condition to the first deploy procedure. Do not ignore it unconditionally in everyday deploys.
- **Judge whether a postgres container is ready by an actual query, not by `pg_isready`** (locally, in CI, and in compose `healthcheck` alike). The official image's entrypoint starts a temporary server to run `docker-entrypoint-initdb.d`, takes it down, and starts the real server again, and `pg_isready` responds to that temporary server too — the wait loop exited immediately and the following `psql` failed with `the database system is shutting down` (rawtolaw, 2026-10-21). Only by connecting to the DB that initdb creates is it guaranteed that init has finished. In this wait "not ready yet" is itself a command failure, so in exchange for hiding errors, **set an upper limit** — get the user or DB name wrong and it runs forever (→ "Loops that wait for completion" in [long-running-jobs](../long-running-jobs/SKILL.md)).
  ```sh
  n=0
  until docker compose exec -T db psql -U <user> -d <initdb가 만드는 DB> -tAc 'select 1' >/dev/null 2>&1; do
    n=$((n + 1)); [ "$n" -ge 60 ] && { echo 'db: not ready within 60 seconds' >&2; exit 1; }
    sleep 1
  done
  ```
- **The `ExecStart` of a systemd `Type=notify` unit points to the actual process, not to a launcher (`uv run`, etc.).** The default `NotifyAccess=main` accepts only notifications sent by the main PID, but `uv run` starts python as a **child**, so `READY=1`·`WATCHDOG=1` are discarded (journal: `… only permitted for main PID`). Left as is, it is killed at the start timeout and restarts over and over (money-fab #022, uv 0.13.4 · systemd 255, 2026-11-21).
  - Start it with `ExecStart=<프로젝트>/.venv/bin/<콘솔 스크립트>` (the deploy creates the venv with `uv sync --frozen`). State `NotifyAccess=main` explicitly. Do not loosen it to `NotifyAccess=all` — then any child can send ready and liveness signals.
  - A unit test that looks at the unit file's strings cannot catch this. **Actually start a new notify unit once** and check that `systemctl --user status` shows `active (running)` and that the journal has no `main PID` line. To compare launchers, run them side by side with `systemd-run --user --wait -p Type=notify -p WatchdogSec=10 <명령>`.
  - Other launchers that start a child, such as `poetry run`·`npm run`, are likely the same (not verified).
- Do not delete the previous image before the deploy has finished. Clean up per the retention policy after the new version and the public path are confirmed.

## DB migration and rollback

- An image rollback reverts only the code; it does not automatically revert data or schema.
- The basic principle is **DB forward-only, code can roll back**. Prefer backward-compatible changes such as adding a column, nullable, or a new table.
- Split dropping a column, renaming, enforcing NOT NULL, and changing a type into several deploys: expand → compatible with both → remove.
- Write when migrations run, who approves them, backups, failure recovery, and the compatibility range with the previous code in `ops` or a separate runbook.
- Do not mix production migrations implicitly into an ordinary image deploy. If you automate them, use a separate step and a clear failure policy.

## Deploy verification and reporting

Before reporting a deploy as complete, actually check the boundaries that apply.

1. **Source:** does the commit to deploy match the SHA of the remote branch?
2. **Image:** did the build workflow succeed, and does the `sha-*` tag or digest exist?
3. **Deploy job:** did the production workflow succeed, and did it use the requested tag?
4. **Inside the server:** are the container state, the actual image digest/version, and the internal healthcheck normal?
5. **Proxy:** did the nginx/ingress config check and reload succeed?
6. **Public service:** are the HTTPS URL, the key endpoints/pages, and, where needed, the sitemap and static assets normal?
7. **Ability to roll back:** do the last good tag and the procedure remain?

Write boundaries you could not check as `미확인` (unverified) or `차단` (blocked). Do not call a successful local build a successful deploy, and do not report the public service as normal on the success of the workflow alone.

## Items that must be recorded in `ops`

- Triggers of the build workflow and the deploy workflow
- Rules for the image registry/name/tag and how to deploy a specific version
- Where the deploy runs (self-hosted/SSH/CD) and the production root
- Loopback port per service, public domain, ownership of nginx/ingress
- **Names and purposes** of the required GitHub Variables/Secrets (excluding actual values)
- Distinction between build-time and runtime values
- Procedure for preparing the server, DNS, and TLS the first time
- Commands for an ordinary deploy, healthcheck, viewing logs, and rollback
- The choice of recreate/blue-green/rolling and the acceptable downtime
- DB migration policy and whether it is automated
- Known operating constraints and steps not yet automated

## Required project parameters

- `ops` — the operations SSOT document/directory (default `DEPLOY.md`). Everywhere this document says "write", it means here.
- `verify` — the verification entry point that must pass before a deploy.
- Workflows, compose files, and deploy scripts are not parameters but **files that actually exist** in the project. Do not create missing deploy files out of habit — decide the form of the service and the production topology first, then add only what is needed.
- If an existing deploy differs from these rules, do not change everything at once. Record the current differences and risks in `ops`, and align them as separate work, starting with the reversible items.
