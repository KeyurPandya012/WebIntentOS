# WebIntentOS

**From User Intent to Verified Action** · SpectoV National Hackathon 2026 · SNH-WD-05

A runnable intent-native operations workspace using React/TypeScript, Vite, FastAPI, SQLAlchemy and SQLite, hardened through Task 04. Task 02 adds deterministic offline interpretation, scoped clarification, genuine Dijkstra planning, verified registered actions, persistent history, ticket assignment, bounded net receipts reports/CSV and confirmed simulation refunds. No trained language model or external provider is used.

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

Task 05 is complete for review. No remote, deployment or submission exists. Task 06 has not started and requires subsequent authorization. See the [Task 05 report](docs/TASK_05_COMPLETION_REPORT.md) and [measured summary](docs/FINAL_EVALUATION_SUMMARY.md). See the [Task 03 completion report](docs/TASK_03_COMPLETION_REPORT.md) and [screenshot index](docs/TASK_03_SCREENSHOT_INDEX.md).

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

New APIs: POST `/api/v1/intents`, POST `/intents/{id}/clarify`; GET `/workflows`, GET `/workflows/{id}`; POST `/workflows/{id}/execute`, `/cancel`, `/ui-ack`; POST `/approvals/{id}/decision`; GET `/audit`; GET `/reports/{id}` and `/download`. All share `/api/v1`. POST `/actions/{registered_action_id}` is the manual-step dispatch boundary: it accepts an owned workflow ID, matching step ID and idempotency key, and uses the same execution gateway. It cannot execute arbitrary arguments or skip prerequisites. Task 03 adds POST `/manual-workflows`, a strict structured adapter into that same planner and dispatcher, plus scoped detail GETs for orders, payments, products, customers and tickets, `/eligible-agents`, `/report-artifacts` and `/dashboard/analytics`. Order/payment lists accept ISO `start` and exclusive `end`; products accept category and tickets accept priority.

Read results are capped at 100 rows; bounded monthly reports contain aggregate synthetic values, not raw customer exports. Supported dates: today, yesterday, this/last month, named month with optional year, or `YYYY-MM-DD to YYYY-MM-DD` with an exclusive end (maximum 366 days). Negated, conditional, compound and unsupported objectives are rejected/clarified. The parser is a limited deterministic grammar, not unrestricted natural-language understanding.

Evidence: [Task 02 report](docs/TASK_02_COMPLETION_REPORT.md), [actual plans and measured development observations](docs/evidence/task02-scenarios.json), and `docs/screenshots/task02-*.png`. TestClient evidence intentionally leaves presentation pending; live browser tests independently verify acknowledgment. No Task 05 benchmark or held-out accuracy claim exists.

## Task 03 workspace

Use **Ctrl+K / Cmd+K** to focus the global objective input. Examples opens a searchable, role-aware supported-command guide. Review the generated plan before execution. Workflow Intelligence Studio renders persisted sequential steps; select a node to inspect permissions, inputs, preconditions, modeled effects, actual output and verification/retry evidence. Execution history reopens owned workflows; Audit center shows owned events, not organization-wide audit access.

Manual controls provide product selection/comparison, payment investigation, ticket assignment, report preview/CSV and confirmed simulation refunds. Open a row's detail view for related records and authorized actions. Manual forms use the same workflow policies as intent commands. Refund amounts preserve paise and require exact confirmation; no real payment integration exists. Reports use Asia/Kolkata business boundaries with an exclusive end date. Dashboard labels distinguish gross receipts, simulated refunds and net receipts.

The Interaction comparison page starts an opt-in, memory-only practice trial. It counts completed text-field changes, selections, labeled clicks, submissions, clarification responses and confirmations. Submit-button clicks are represented by one submission; raw keystrokes, field values, passwords and actor identity are excluded. Trial start/end are markers, excluded from interaction totals. Finish records the operator's declared outcome and freezes collection. Reload/sign-out clears the trial; export saves only observed event types, control labels and elapsed times. Workflow timings are separate system measurements. Controlled human trials and efficiency claims remain Task 05 work.

Task 03 verification: 104 backend tests, 15 React tests and 8 browser tests passed; TypeScript/production build passed. Browser journeys cover all ten canonical scenarios using isolated data. Native startup and owner-data integrity checks are recorded in the completion report. No new dependencies were installed. Limits include bounded offline grammar, sequential synchronous execution, owner-only history, capped result sets and accessibility checks without a WCAG certification.

## Task 04 hardening and production-oriented configuration

Task 04 adds complete approval-field binding, strict result identity/value verification, checksum checks on workflow/history/cache paths, current-permission history redaction, bounded streamed request bodies, production Host/origin validation, and an evidence-driven Trust and Reliability panel in Studio. Production documentation endpoints are disabled. The cookie/session, approval and dispatcher architecture remains unchanged. See [security validation](docs/SECURITY_VALIDATION.md), [42-requirement matrix](docs/REQUIREMENT_VERIFICATION_MATRIX.md) and [failure matrix](docs/FAILURE_RECOVERY_MATRIX.md).

The optional same-origin strategy is implemented without public deployment:

1. Run `npm run build` in frontend; production browser code uses `/api/v1`, including CSV downloads.
2. Configure production environment using `.env.production.example` as a template: fresh secret, exact HTTPS origin, Secure cookies, absolute persistent SQLite path and `SERVE_FRONTEND=true`.
3. Apply Alembic migrations explicitly to that deployment database. Serve the API/build behind a trusted TLS reverse proxy preserving the configured Host. Restrict database/directory permissions and provide backups separately.

The built app and authentication/header/static configuration are tested locally; no public proxy/TLS deployment is claimed. SQLite write decisions use BEGIN IMMEDIATE and a 10-second busy timeout; this is single-node evidence. Process-local login throttling, cooperative deadlines, hashless dependency pins, owner-only audit and incomplete accessibility certification remain limitations. Full production readiness is not claimed.

A lost response after a committed write is recovered through persisted idempotency/step/artifact evidence on explicit authenticated resume. A lost browser acknowledgment leaves business verification intact and presentation pending; reopen history and use Open result view. Do not create a new financial request to repair presentation. The Trust panel reports only available persisted evidence; historical executions without new metadata show Evidence unavailable.

Task 05 now records scripted controlled trials and latency percentiles; its corpus is post-development rather than independently pre-frozen. The event collector excludes passwords even inside instrumented forms, freezes completed/failed/denied trials, and distinguishes observed interaction time from workflow system timing. No held-out corpus was opened or tuned. Task 04 ended at review; the separately authorized Task 05 results appear below.


## Task 05 measured evaluation

Application source remains `57364f1`; only evaluation infrastructure/evidence changed. [Reproduce benchmarks](benchmarks/README.md), [read results](docs/BENCHMARK_RESULTS.md), or use the [judge summary](docs/FINAL_EVALUATION_SUMMARY.md).

Post-development corpus: **21/30 goal recognition, 25/30 parameter exact match**. Nine scenarios / 54 scripted UI trials all met independent goals and three-way event-count validation. Manual versus intent used **111 versus 96 interactions**: **13.51% aggregate, 0% median paired reduction**, missing the proposed 30% median target. This is scripted behavior, not a human usability/speed study.

Returned planner paths matched the exhaustive optimum **60/60** (129 total bounded cases retained); actual context cost is **5→2**. Defined forbidden/unapproved requests blocked **17/17**, with zero unauthorized/extra duplicate effects, but only **3/17** correlated rejection audits. Recoverable faults **5/5**; independent integrity **21/21**, zero false successes. Latency profiles contain 30 samples for each of eight workflows; final tests remain **199 backend + 22 frontend + 10 browser**, build passed. These are limited measured results, not unrestricted language understanding, universal security or enterprise capacity. Task 06 remains unstarted.
