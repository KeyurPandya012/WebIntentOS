# Owner-authorized cloud deployment procedure

**Current Task 07B exception:** the owner selected a Free ephemeral demo. Use [RENDER_FREE_DEMO.md](RENDER_FREE_DEMO.md) and its actual repair report. The persistent instructions below are historical/optional and use **deploy/render.persistent.yaml**, not the current root Free Blueprint. No paid deployment is authorized.

**Status: prepared and locally checked, not publicly deployed.** Baseline b1f590c and application 57364f1 remain intact. [Hosting comparison](HOSTING_COMPARISON.md) recommends Render paid single-service plus persistent disk, estimated base US$7.25/month. Do not purchase/provision until the owner approves the account and cost. Do not push until the exact repository destination is approved.

## Prepared files

| File | Purpose |
| --- | --- |
| `Dockerfile` | Node 24 builds locked frontend; Python 3.13 runtime serves built same-origin assets and backend |
| `.dockerignore` | Default-deny build context; owner config/data, tests, benchmarks, virtualenvs and logs are excluded |
| `render.yaml` | Reviewable paid candidate, 0.5c-512mb, Singapore, 1 GB `/var/data` disk, `/ready`, auto-deploy off |
| `deploy/production.env.example` | Blank secret/password fields and required production/mount variables |
| `deploy/bootstrap.py` | Guarded first-time synthetic initialization, migrations, privilege drop and one-worker startup |
| `deploy/verify_preparation.py` | Reproducible isolated initialization/security/write/restart/startup checks |
| `deploy/evidence/` | Sanitized actual local observations; no passwords or session values |

The production frontend uses `/api/v1` and same-origin CSV endpoints. No localhost backend URL is injected into production configuration. Runtime contains only app/migrations/built frontend/bootstrap/notices, with no test-server fixture or injected fault. Dependency locks are unchanged, including tooling packages already pinned; no new application package is installed.

Task 06 ZIPs retain their original archived source checkpoint and do not contain this new cloud bootstrap. Build the current reviewed Git source with the Task 07 Dockerfile rather than presenting an older archive as the new deployment image.

## 1. Account and destination approval

Obtain owner approval for the exact GitHub HTTPS/SSH repository URL, visibility and branch, and the Render workspace/account plus estimated charge. Authenticate in the owner's own browser/account. Do not paste passwords, API keys, billing details or signing secrets into chat or tracked files. [GitHub publishing instructions](GITHUB_PUBLISHING.md) give the exact owner-run commands.

No Render/Railway/Azure CLI was installed or authenticated during preparation; no Git remote is configured. Existing browser/account authentication was not assumed. Log into `https://dashboard.render.com/` manually when ready. Review the actual bill before accepting a paid plan.

## 2. Build/deployment creation after approval

Publish only the approved reviewed source branch, then create a Render Blueprint from that repository with `render.yaml`. Alternatively create one Docker Web Service manually with the exact same settings. Keep automatic deploys off. Select Singapore only if available for the account; otherwise choose a reviewed nearby region before provisioning. Confirm compute **0.5c-512mb**, a single instance and a **1 GB persistent disk mounted at `/var/data`**. Mounting a disk at another path without updating both environment fields risks nonpersistent data or an intentional startup refusal.

Use the Dockerfile entrypoint as the start command. Do not add an automatic reset, `seed.ps1 -ResetDemo`, development browser server or benchmark server. Do not upload the owner DB or `.env`. Node build and Python runtime are in separate stages. A Docker Linux engine is unavailable locally, so the first real image build must be reviewed on the authorized provider or an owner-enabled local engine. A successful static check is not an image-build guarantee.

## 3. Private runtime variables

Use the hosting dashboard secret fields. Render Blueprint generates a fresh `SESSION_SECRET`; keep it stable across ordinary restarts so sessions and signed evidence remain valid. Other hosts need a fresh high-entropy value of at least 32 characters. Set three distinct private passwords of at least 12 characters:

- `JUDGE_ANALYST_PASSWORD`: Analyst `analyst.a@webintent.example`.
- `JUDGE_OPERATIONS_PASSWORD`: Operations Manager `ops.a@webintent.example`.
- `JUDGE_SUPPORT_PASSWORD`: Support Agent `support.a@webintent.example`.

The account emails are synthetic; the passwords are never committed or printed. Grant the operations credential only through an owner-approved private judge channel. Do not give an administrator credential to judges.

Required fixed fields: `APP_ENV=production`, `COOKIE_SECURE=true`, `SERVE_FRONTEND=true`, `SIMULATED_PAYMENTS_ONLY=true`, `PUBLIC_DEMO_DEPLOYMENT=true`, `PUBLIC_DATA_DIR=/var/data`, `DATABASE_URL=sqlite:////var/data/webintentos.db`. `PORT` is provided by Render (default 10000); one Uvicorn worker is enforced. `WEB_CONCURRENCY` must remain 1.

Leave `FRONTEND_ORIGIN` unset/blank only on Render: bootstrap resolves the actual platform-supplied HTTPS `RENDER_EXTERNAL_URL` and exports that exact origin to the server. It never invents a domain. On other hosts set the actual assigned HTTPS origin explicitly, without path, slash, wildcard or credentials. For a custom domain set that exact origin and confirm Render probes use the same Host. No additional Host aliases or arbitrary proxy headers are trusted by this candidate.

Set **`INITIALIZE_PUBLIC_DEMO=true` for first boot only**. Before creating the SQLite file, startup requires the explicit public-demo gate, safe absolute data path and all three distinct judge passwords. It rejects the owner's `data/` path and any unrecognized existing DB. It applies migrations and creates only the approved deterministic synthetic fixture. After successful initialization, set the flag to **false**, redeploy/restart and verify state preservation. Removing judge password environment fields after initialization is allowed: existing hashes are preserved. Changing those environment values later does not silently rotate existing passwords.

Administrator, Ops B and Analyst B start inactive. Support B stays active with a random unretained credential as the canonical ticket-assignment target. Only the three listed judge accounts receive configured known passwords. No public password-reset, reseed or fault-injection endpoint is added. The standard seed/password CLI continues to refuse production mode.

## 4. Persistence and permissions

Only `/var/data` is durable. SQLite includes workflow/report artifacts and CSV content, so the DB and its journal companions must remain together. The container bootstrap starts with permission to initialize ownership of the exact mount directory only, then drops to UID/GID **10001** before DB work or the API. It never recursively changes ownership. Existing DBs owned by an incompatible UID intentionally fail; have the owner inspect the volume and grant that service identity access, without resetting or making files world-writable. This Linux container permission path still needs actual image/host verification.

On Linux, startup also checks `/proc/self/mountinfo` and refuses a data directory that is not an actual attached mount. Forgetting the persistent disk therefore cannot silently initialize an ephemeral cloud DB. Windows preparation checks do not claim to validate a Linux provider mount. A 512 MB instance is a light-demo candidate, not a proven public-load capacity; inspect real memory/traffic before allowing broader use and obtain approval before any paid upgrade.

Existing recognized databases receive migrations but are **never reseeded, reset, password-rotated or stripped of workflows** on restart, even if the initialization flag remains true. Existing unrecognized or half-initialized files are preserved and cause a refusal. Investigate a failed first initialization privately; do not automatically delete or reset a file to force startup. Use a new explicitly reviewed empty path only when intentional. Future migrations are also explicit deployment changes requiring backup/review.

Recognition requires both the deterministic fixture marker and **public_demo_profile=task07-restricted-v1**, written transactionally by this bootstrap on first creation. An ordinary owner or local recording fixture lacks that public profile and is refused even if someone accidentally places a copy in the deployment mount. This does not replace the rule against uploading local DBs.

Use one service/worker/replica with the disk. Do not scale across replicas sharing this SQLite file. Disk-backed deployments can have a brief restart gap; no zero-downtime claim applies. Back up through SQLite's backup API or a stopped-service consistent copy and test restore on a separate private path. Never publish volume backups or credentials. Judge writes remain visible across sessions/restarts, so coordinate repeated assignment/refund demonstrations.

## 5. Security and health verification

TLS must be valid from a separate browser with certificate verification enabled. Confirm HTTPS redirection/provider certificate, Secure HttpOnly SameSite=Lax cookies, exact Origin and CSRF checks, Analyst denial, current RBAC, approval/idempotency and absence of `.env`, source files and production docs. `/ready` must return HTTP 200 with the actual service Host. Render HTTP health checks use its service/custom hostname; no broad TrustedHost exception is necessary. `/health` reports process health. The app uses explicit HTTPS origin and Secure cookies; Uvicorn does not trust arbitrary forwarded headers in this candidate.

The application remains synthetic and simulation-only. No real financial integration exists. Shared demo credentials are not production tenancy; distribute the least-privilege Analyst credential first and restrict Operations access. Existing process-local login throttle and partial rejection auditing remain documented limits.

## 6. Independent live acceptance before declaring success

Follow [LIVE_DEMO_VERIFICATION.md](LIVE_DEMO_VERIFICATION.md) in a new signed-out/private browser session. Record the actual URL, approved Git commit, provider deploy ID, date/time, browser/device and genuine screenshots. Execute a safe synthetic ticket assignment, export a report, then restart the same service with its same disk and signing secret. Verify that assignment version, history, CSV artifact and account access survive. No cloud evidence exists yet; local TestClient HTTPS simulation is not live TLS evidence.

If login/repository permission/payment is required, the owner performs those steps privately. Do not create accounts, accept a charge, link an unapproved repository or submit the hackathon entry as a shortcut. Stop after the prepared files until the necessary destination/account/cost approvals arrive.

## Native alternative during review

`scripts/start.ps1` remains the ordinary native launcher. `scripts/start.ps1 -Demo` is the separate local recording environment. Neither is the cloud bootstrap. See [Task 06 runbook](DEMO_RUNBOOK.md) for local recording; no cloud action changes the owner configuration or data.
