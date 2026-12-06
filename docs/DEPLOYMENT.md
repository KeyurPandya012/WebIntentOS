# Deployment preparation and actual status

Task 07 adds a researched cloud candidate, guarded public-synthetic bootstrap and explicit owner gates: see [CLOUD_DEPLOYMENT_GUIDE.md](CLOUD_DEPLOYMENT_GUIDE.md), [HOSTING_COMPARISON.md](HOSTING_COMPARISON.md) and [live verification checklist](LIVE_DEMO_VERIFICATION.md). This earlier Task 06 guide remains the local baseline. Public deployment has not occurred.

**Actual release status: native Windows localhost only. No public deployment, paid hosting, remote push or hackathon submission has occurred.** The tested application revision remains 57364f1. Docker is optional; its previously unavailable engine is not a release prerequisite. No Docker troubleshooting was needed for this task.

## Feasible options

| Option | Fit | Evidence / gap |
| --- | --- | --- |
| Native two-service Windows | Owner demo and development | Launcher and genuine browser flows verified on localhost |
| Built frontend served by FastAPI behind HTTPS proxy | Simplest proposed hosted topology | Local production configuration/static/cookie/header tests pass; public proxy/TLS deployment untested |
| Ephemeral/serverless filesystem | Poor fit for this SQLite MVP | Data and artifacts need durable writable storage; no such deployment validated |
| Multi-worker / distributed deployment | Future work | SQLite, process-local login throttling and synchronous execution require separate design/validation |

Prefer a single API process with same-origin built assets and durable local storage for any future controlled deployment. This is an architectural recommendation based on the app's persistence constraints, not a hosting purchase or a verified cloud deployment.

## Configuration and persistence

Use `.env.production.example` as a field reference. Do not copy the owner `.env` or demo database into a public repository or image. Provision production configuration privately through the host's secret mechanism or a file readable only by the service account.

| Setting | Required behavior |
| --- | --- |
| `APP_ENV=production` | Disables public OpenAPI/docs and enables production host/header policy |
| `SESSION_SECRET` | Fresh high-entropy secret, at least 32 characters; no example value supplied |
| `DATABASE_URL` | Absolute SQLite path on persistent writable storage; memory/relative production paths rejected |
| `FRONTEND_ORIGIN` | Exact `https://` origin, no path, credentials, wildcard or query |
| `COOKIE_SECURE=true` | Secure, HttpOnly, SameSite=Lax session cookie over HTTPS |
| `SIMULATED_PAYMENTS_ONLY=true` | Required in every environment; no real payment capability |
| `SERVE_FRONTEND=true` | Requires existing `frontend/dist/index.html` |
| Session / approval TTL | 28,800 / 300 seconds by default, validated bounded settings |

Business records, sessions, workflows, approvals, report artifacts/checksums, audits and idempotency evidence are in the SQLite database. CSV responses derive from stored verified artifacts; no separate authoritative export filesystem is required. Persist and back up the database as a unit, and preserve application build/source and configuration separately. Use SQLite backup facilities or a coordinated stopped-service copy; do not copy a live DB file casually. Test restore on a separate private path before relying on backups.

Do not initialize hosted storage by copying confidential owner records. The public package contains only source and the synthetic generator, with no DB or real credential. Seeding and demo-password tools explicitly refuse production mode. A controlled synthetic demonstration deployment, if later approved, would need a separate migrated recognized fixture prepared in development, passwords configured privately, then switched to validated production settings. Actual production account provisioning, operations and backup policy require owner review and are not claimed complete.

## Build and migrate (future host procedure)

Install the existing locked dependencies, then build from `frontend/` with `npm ci` and `npm run build`. Production browser code uses same-origin `/api/v1`, including CSV downloads. The release archive includes the complete `frontend/dist` path expected by Settings.

With the private deployment environment loaded, apply migrations explicitly:

```powershell
backend/.venv/Scripts/python.exe -m alembic -c backend/alembic.ini upgrade head
backend/.venv/Scripts/python.exe -m alembic -c backend/alembic.ini check
backend/.venv/Scripts/python.exe -m uvicorn app.main:create_app --factory --app-dir backend --host 127.0.0.1 --port 8000 --no-access-log
```

The native `start.ps1` deliberately requires development/test two-service settings. It is not a production service manager. Run the future production backend under an approved service manager with restart policy, account permissions, logs and backup monitoring. Use one worker for this evaluated design.

Terminate TLS at a trusted reverse proxy. Forward the exact configured Host to the backend, route all paths to the same application, allow only the intended origin, bind backend privately and configure request limits/timeouts. The frontend uses hash routes, so preserve root `/`, assets and `/api/v1`. Do not disable Secure cookies or production origin validation to make an HTTP public demo work. Never place the signing secret in a `VITE_` variable. Runtime settings are not meant to become browser build constants.

`GET /health` reports process health. `GET /ready` checks DB availability and migration 0002_engine. Production TrustedHost rejects unknown hosts, so a proxy/health checker must send the configured Host. Static root serving, authenticated same-origin API, Secure cookie, CSP/HSTS and disabled docs are locally exercised by `test_production_cookie_docs_headers_and_same_origin_static`. No external certificate, TLS endpoint, proxy forwarding or public accessibility was tested.

## Public release gate

Before any separately authorized hosting: inspect secrets, assign domain and TLS, provision durable storage/accounts privately, test restart/restore, verify correct Host/origin/cookies and read/write behavior on isolated data, examine log privacy and run load/accessibility checks appropriate to that deployment. Do not infer production certification from localhost tests. No purchase or deployment is authorized by this document.
