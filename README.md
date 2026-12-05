# WebIntentOS

**From User Intent to Verified Action** · SpectoV National Hackathon 2026 · SNH-WD-05

A runnable enterprise operations foundation using React/TypeScript, Vite, FastAPI, SQLAlchemy and SQLite. Sign in under four roles, navigate the workspace and inspect actual synthetic database records. Intent interpretation, workflow execution, advanced reports and refund operations are **not implemented in Task 01**; their routes display development states.

![Database-backed dashboard](docs/screenshots/dashboard.png)

## Native Windows quick start

Requirements: Python 3.13, Node 24/npm, and free ports 8000/5173. Docker is unnecessary. Run from PowerShell in `B:\SpectoVX`. Scripts stop on errors and do not terminate unrelated processes or change global settings.

```powershell
cd B:\SpectoVX
.\scripts\setup.ps1
.\scripts\seed.ps1
```

Setup creates `backend/.venv`, installs locked dependencies, creates an ignored `.env` with a fresh secret, and applies Alembic migrations. npm cache is tried first, then public npm with a command-specific offline override; Python uses public PyPI. No paid service or model is needed. If PowerShell policy blocks scripts, review them and use equivalent commands below; respect organization-managed policy.

Seed prompts for a password of at least 12 characters without echoing it. It initializes an empty migrated database and refuses populated databases. **This delivered workspace already contains the full dataset with an unretained random password. Set your own password now:**

```powershell
.\scripts\passwords.ps1
```

This prompts twice, updates all seven recognized demo accounts and revokes sessions while preserving business records. It refuses production/non-demo databases. No passwords are printed or stored in source. Setup preserves existing `.env`; edit it locally only when intentionally changing configuration.

Open two terminals from the repository root:

```powershell
# Terminal 1
.\scripts\backend.ps1
```

```powershell
# Terminal 2
.\scripts\frontend.ps1
```

Application: **http://localhost:5173** · API: **http://localhost:8000** · OpenAPI: **http://localhost:8000/docs**. Use `localhost` consistently; mixing `127.0.0.1` with cookie/origin settings fails authentication. Stop servers with Ctrl+C. Backend startup never resets data; restart preserves records.

| Account email | Role |
| --- | --- |
| admin@webintent.example | Administrator |
| ops.a@webintent.example / ops.b@webintent.example | Operations Manager |
| support.a@webintent.example / support.b@webintent.example | Support Agent A / B |
| analyst.a@webintent.example / analyst.b@webintent.example | Analyst |

All use the password you set locally. Addresses are synthetic. Support users receive assigned tickets and minimum associated customer/order/payment context. Analysts cannot access customer/ticket detail and receive masked customer fields in orders. Roles come from server sessions.

## Data maintenance

Fixture `webintentos-demo-v1.1`: 4 roles, 7 users, 120 customers, 60 products/inventory rows, 600 orders, 1,200 items, 700 payment attempts, 100 tickets and 3 historical simulated refunds. About 12 months of business activity; fixed demo clock 5 December 2026 at 12:00 Asia/Kolkata. Real UTC time governs sessions. Canonical Task 00 fixtures are preserved.

```powershell
.\scripts\seed.ps1 -ValidateOnly
# Explicitly replaces recognized demo records/history; prompts for a new password:
.\scripts\seed.ps1 -ResetDemo
```

Reset requires the exact demo marker and development/test mode and is transactional. It refuses unrecognized databases. Do not reset while collecting benchmark evidence. Password setup is the non-destructive alternative for account access.

Schema is Alembic-backed at `0001_foundation`; startup does not call `create_all`. Foreign keys are enabled on every connection. Integer money, status/stock checks, uniqueness and ORM optimistic versions are implemented. Seed/tests validate cross-row invariants; no financial mutation API exists. PostgreSQL is untested.

## Verification

```powershell
.\scripts\test.ps1
# With both app servers stopped and Microsoft Edge installed:
.\scripts\test.ps1 -Browser
```

Browser tests start their own servers on 8000/5173 with separate fresh `.tmp/browser-*.db` files, then stop their own processes. They refuse occupied ports. Test credentials live only in isolated fixtures. [Screenshots](docs/screenshots) come from that actual app and equivalent synthetic data.

Equivalent commands, from the repository root unless noted:

```powershell
python -m venv backend/.venv
backend/.venv/Scripts/python.exe -m pip install -r backend/requirements.lock.txt --index-url https://pypi.org/simple
backend/.venv/Scripts/python.exe scripts/configure_local.py
backend/.venv/Scripts/python.exe -m alembic -c backend/alembic.ini upgrade head
$env:PYTHONPATH = (Resolve-Path backend).Path
backend/.venv/Scripts/python.exe -m app.db.seed
backend/.venv/Scripts/python.exe -m pytest backend/tests -q
# In frontend/:
npm ci --offline=false --registry=https://registry.npmjs.org/ --no-audit --no-fund
npm test
npm run build
npm run smoke
```

Actual results: [Task 01 completion report](docs/TASK_01_COMPLETION_REPORT.md). Exact versions: [dependency inventory](docs/DEPENDENCIES.md), `backend/requirements.lock.txt` and `frontend/package-lock.json`. Python lock freezes all transitive versions but does not provide package hashes. Production deployment/hardening is future work.

## API and task boundaries

Implemented: `/health`, `/ready`; `/api/v1/auth/login`, `/auth/logout`, `/auth/me`, `/dashboard/summary`, `/customers`, `/products`, `/inventory`, `/orders`, `/payments`, `/tickets` (all business/auth routes share `/api/v1`). Lists have bounded `page`, `page_size`, `q`; orders/payments/tickets accept status, inventory accepts `low_stock`. OpenAPI documents typed schemas.

API login requires JSON email/password and `Origin: http://localhost:5173`. Preserve the HttpOnly cookie. `/auth/me` returns a per-session CSRF token; logout requires the cookie, exact Origin and `X-CSRF-Token`. Blank/short secrets and insecure production settings fail validation. Refund execution stays unavailable until approval/idempotency controls are implemented and tested.

[Requirements](docs/REQUIREMENTS.md) · [Architecture](docs/SYSTEM_ARCHITECTURE.md) · [Data baseline](docs/DATA_MODEL.md) · [Security](docs/SECURITY_DESIGN.md) · [Scenarios](docs/DEMO_SCENARIOS.md) · [Task 01 decisions](docs/TASK_01_ARCHITECTURE_NOTES.md) · [AI disclosure](docs/AI_USE_DISCLOSURE.md) · [Roadmap](docs/DEVELOPMENT_ROADMAP.md) · [Compliance](docs/HACKATHON_COMPLIANCE.md).

Task 01 stops at the review gate. No remote, deployment or submission exists. Task 02 requires subsequent authorization.
