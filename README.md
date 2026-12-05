# WebIntentOS

**From User Intent to Verified Action** · SpectoV National Hackathon 2026 · SNH-WD-05

A runnable intent-native operations workspace using React/TypeScript, Vite, FastAPI, SQLAlchemy and SQLite. Task 02 adds deterministic offline interpretation, scoped clarification, genuine Dijkstra planning, verified registered actions, persistent history, ticket assignment, bounded net receipts reports/CSV and confirmed simulation refunds. No trained language model or external provider is used.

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

Schema is Alembic-backed at `0002_engine`; startup does not call `create_all`. Run setup (or Alembic upgrade head) before launching an older checkout. The workflow migration preserves existing business data. Foreign keys, money/stock checks, uniqueness and optimistic versions are enforced. Simulation-only refund writes require exact approval and transactional idempotency; PostgreSQL is untested.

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

Actual results: [Task 02 completion report](docs/TASK_02_COMPLETION_REPORT.md), with the earlier [Task 01 baseline](docs/TASK_01_COMPLETION_REPORT.md). Exact versions: [dependency inventory](docs/DEPENDENCIES.md), `backend/requirements.lock.txt` and `frontend/package-lock.json`. Python lock freezes all transitive versions but does not provide package hashes. Production deployment/hardening is future work.

## API and task boundaries

Implemented: `/health`, `/ready`; `/api/v1/auth/login`, `/auth/logout`, `/auth/me`, `/dashboard/summary`, `/customers`, `/products`, `/inventory`, `/orders`, `/payments`, `/tickets` (all business/auth routes share `/api/v1`). Lists have bounded `page`, `page_size`, `q`; orders/payments/tickets accept status, inventory accepts `low_stock`. OpenAPI documents typed schemas.

API login requires JSON email/password and `Origin: http://localhost:5173`. Preserve the HttpOnly cookie. `/auth/me` returns a per-session CSRF token; every mutation endpoint requires the cookie, exact Origin and `X-CSRF-Token`. Blank/short secrets and insecure production settings fail validation. Refund execution is simulation-only and cannot bypass the persistent approval/idempotency gateway.

[Requirements](docs/REQUIREMENTS.md) · [Architecture](docs/SYSTEM_ARCHITECTURE.md) · [Data baseline](docs/DATA_MODEL.md) · [Security](docs/SECURITY_DESIGN.md) · [Scenarios](docs/DEMO_SCENARIOS.md) · [Task 01 decisions](docs/TASK_01_ARCHITECTURE_NOTES.md) · [AI disclosure](docs/AI_USE_DISCLOSURE.md) · [Roadmap](docs/DEVELOPMENT_ROADMAP.md) · [Compliance](docs/HACKATHON_COMPLIANCE.md).

Task 02 stops at the review gate. No remote, deployment or submission exists. Task 03 requires subsequent authorization.

## Using the intent engine

Enter an objective in the command bar, review the generated plan and modeled cost, then choose **Execute workflow**. Examples:

- `Find why the payment for ORD-0101 failed`
- `Compare SKU-001, SKU-002 and SKU-003`
- `Show products below their reorder point`
- `Export last month net receipts report as CSV`
- `Open my unresolved tickets for customer CUS-007`
- `Show Asha Demo's tickets` (requires authorized customer selection)
- `Assign TKT-002 to support agent B` (Operations Manager or Administrator)
- `Simulate a refund of INR 500 for PAY-0102 because of a damaged item` (exact self-confirmation required)

Comparison from dashboard costs 5 in the current model; repeating it on Products with a validated actor-owned cache costs 2. These are modeled operation weights, not human click counts or measured latency. Route/selection alone cannot prove freshness. Changing product/inventory versions forces retrieval again.

Business status and presentation status are separate. The browser acknowledges only after a matching result is rendered on the issued route. A disconnected browser can leave verified business state with presentation pending. Open the persisted workflow from Workflow center to resume/display it. Stale-state replanning increments the revision and requires another explicit execute; changed refund approvals are invalidated and must be confirmed again. Retries are bounded to two, replans to two, search to 5,000 states / 12 actions / 500ms. Handler deadlines are cooperative checks, not interruptible worker timeouts.

New APIs: POST `/api/v1/intents`, POST `/intents/{id}/clarify`; GET `/workflows`, GET `/workflows/{id}`; POST `/workflows/{id}/execute`, `/cancel`, `/ui-ack`; POST `/approvals/{id}/decision`; GET `/audit`; GET `/reports/{id}` and `/download`. All share `/api/v1`. POST `/actions/{registered_action_id}` is the manual-step dispatch boundary: it accepts an owned workflow ID, matching step ID and idempotency key, and uses the same execution gateway. It cannot execute arbitrary arguments or skip prerequisites. Full manual mutation forms and advanced graphs remain Task 03 work.

Read results are capped at 100 rows; bounded monthly reports contain aggregate synthetic values, not raw customer exports. Supported dates: today, yesterday, this/last month, named month with optional year, or `YYYY-MM-DD to YYYY-MM-DD` with an exclusive end (maximum 366 days). Negated, conditional, compound and unsupported objectives are rejected/clarified. The parser is a limited deterministic grammar, not unrestricted natural-language understanding.

Evidence: [Task 02 report](docs/TASK_02_COMPLETION_REPORT.md), [actual plans and measured development observations](docs/evidence/task02-scenarios.json), and `docs/screenshots/task02-*.png`. TestClient evidence intentionally leaves presentation pending; live browser tests independently verify acknowledgment. No Task 05 benchmark or held-out accuracy claim exists.
