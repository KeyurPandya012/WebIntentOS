# Task 01 completion report

Date: 5 December 2026 (Asia/Kolkata). Project: WebIntentOS, SNH-WD-05. **Task 01 implemented and verified; ready for Project Manager review. Task 02 has not started.**

## 1. Executive summary

Delivered a working React/TypeScript and FastAPI/SQLite foundation with seven accounts across four roles, opaque cookie sessions, central RBAC and resource scope, real business read APIs, database-derived dashboard metrics, a responsive enterprise shell and reproducible synthetic data. All required core list pages are integrated. Intent execution and financial mutations are unavailable, as required for this task.

| Classification | Delivered status |
| --- | --- |
| Implemented and verified | Core schema/migration, seed/invariants/reproducibility, authentication/authorization, all read APIs, dashboard, business tables, login/navigation, build, automated tests, native setup/startup |
| Implemented but not exhaustively verified | HTTPS production configuration branches are unit-checked, not deployed; keyboard checks are basic, not a full accessibility audit |
| Partially implemented | Audit persistence records auth events and role denials; full execution history and browsing are subsequent-task work |
| Not implemented | Intent interpreter/planner/executor, approval/idempotency gateways, business mutations, advanced report/export tools, full audit UI and workflow persistence tables |
| Blocked | No remaining blocker to the local Task 01 foundation; Docker is unavailable but unnecessary |

No performance benchmark, full ten-scenario execution, PostgreSQL support or production-readiness claim is made. Test and screenshot evidence uses isolated synthetic databases.

## 2. Baseline Git checkpoint

Verified all sixteen Task 00 deliverables before implementation and checked secret exclusions. Existing Git identity was configured and was used without changes. Created baseline commit **`73d5954`**, `docs: preserve approved Task 00 baseline`.

Approved REQUIREMENTS.md, DEMO_SCENARIOS.md, DATA_MODEL.md and SECURITY_DESIGN.md remain unchanged from that commit. Implementation differences are recorded concisely in TASK_01_ARCHITECTURE_NOTES.md. No remote was configured or push attempted.

## 3. Dependency resolution and exact installed versions

Created isolated `backend/.venv` with system-site-packages disabled. Python is 3.13.6; Node 24.16.0; npm 11.13.0. Initial environment creation was blocked by sandbox temporary-directory permissions; installation succeeded under authorized sandbox escalation. npm's offline attempt reported `ENOTCACHED` for `@playwright/test`; the command-local public-registry override succeeded. Global npm offline settings were preserved.

| Backend direct dependency | Version |
| --- | --- |
| FastAPI / Pydantic / pydantic-settings | 0.128.0 / 2.12.5 / 2.13.1 |
| SQLAlchemy / Alembic | 2.0.44 / 1.17.2 |
| Uvicorn / argon2-cffi | 0.40.0 / 25.1.0 |
| HTTPX / Pytest | 0.28.1 / 9.2.0 |

| Frontend direct dependency | Version |
| --- | --- |
| React / ReactDOM | 19.3.1 / 19.3.1 |
| TypeScript / Vite / Lucide React | 5.9.3 / 7.3.8 / 0.468.0 |
| React types / ReactDOM types | 19.3.3 / 19.3.0 |
| Vitest / jsdom | 4.1.12 / 27.4.0 |
| Testing Library React / jest-dom | 16.3.3 / 6.9.1 |
| Playwright test | 1.65.2 |

`backend/requirements.txt` pins direct dependencies; `backend/requirements.lock.txt` freezes all 33 installed transitive/direct packages. `frontend/package-lock.json` locks the npm tree, installed successfully with `npm ci --offline` during setup verification. Python lock is version-pinned, not hash-verified. `pip check` reports no broken requirements. See [license metadata inventory](DEPENDENCIES.md). No model, paid API or private registry was used.

## 4. Repository structure and implemented components

- `backend/app/core`: validated settings and development/test/production separation.
- `backend/app/db`: declarative models, connection controls, UTC timestamp adapter, deterministic seed and integrity checker.
- `backend/app/auth`: password/session primitives, explicit permissions, actor dependency, CSRF and authorization.
- `backend/app/api`: authentication and paginated business routes; `domain/queries.py` owns reusable support scoping.
- `backend/app/schemas`: strict typed input, user, list-row, pagination and dashboard contracts.
- `backend/migrations`: actual initial Alembic migration.
- `backend/tests`: isolated API/database tests and dedicated live browser server fixture.
- `frontend/src`: protected workspace, login/dashboard/business pages, reusable API/status components, responsive scoped CSS and interface tests.
- `frontend/e2e`: live Edge browser tests; `scripts`: setup, configuration, seed/reset/validation, password setup, startup and tests.

Used Lucide icons and plain CSS rather than adding optional Tailwind/shadcn/chart/graph libraries. Payment chart includes an exact-value table. No empty directories were created merely as deliverables. The shared action dispatcher is deferred, with central query/policy boundaries prepared for reuse.

## 5. Backend APIs and verification

| Route | Actual behavior / evidence |
| --- | --- |
| GET /health | Live HTTP 200; isolated health test passes |
| GET /ready | Live HTTP 200; missing/unmigrated DB returns 503 in tests |
| POST /api/v1/auth/login | All four roles authenticate in tests; wrong credentials 401; wrong origin 403; throttle 429 |
| POST /api/v1/auth/logout | Valid session/CSRF revokes and clears cookie; replayed session rejected |
| GET /api/v1/auth/me | Database-derived role, permissions and per-session CSRF; absent/expired/revoked session 401 |
| GET /api/v1/dashboard/summary | SQL-derived totals, captured values, failures, stock signals, recent records and calendar-month values |
| GET /api/v1/customers | Database list; support scoped/minimized; analyst 403 |
| GET /api/v1/products | Database catalog, SKU/name search and pagination |
| GET /api/v1/inventory | Real stock/reservations, derived availability and low-stock filter |
| GET /api/v1/orders | Database orders/customer context; analysts masked; support scoped |
| GET /api/v1/payments | Database attempts and recorded failure reasons; support scoped |
| GET /api/v1/tickets | Assigned-ticket scope for support; analyst 403 |

Live OpenAPI returned 200 and includes exactly these twelve required paths. Structured error responses include correlation IDs; input values/passwords are excluded from validation error payloads. Structured request logs record method/path/status/timing, not credentials or query strings. Lists bound page size to 100 with stable ordering; invalid bounds/statuses return 422. No refund endpoint exists; direct attempts return 404 even for Administrator.

## 6. Database schema and migration status

Applied actual Alembic revision **`0001_foundation`**. Tables: roles, users, sessions, customers, products, inventory, sales_orders, order_items, payments, refunds, support_tickets, action_audit_logs and demo_metadata, plus Alembic's version table. `alembic check` reports no new upgrade operations.

Connections always enable SQLite foreign keys and busy timeout. Models include unique keys, indexed query fields, checked statuses, non-negative stock/money constraints, integer minor-unit columns and UTC-aware timestamps. Mutable records use SQLAlchemy version columns; a concurrent stale update is rejected in tests. Seed/reset and auth changes have explicit transaction boundaries. Order totals, captured/refunded balances and ticket/customer relationships are independently validated.

Exact omissions deferred to Task 02: intent_requests, workflow_executions, workflow_steps, step_attempts, approval_requests, idempotency_records and report_artifacts. Audit rows currently lack execution/step links and before/after envelopes; refunds lack execution linkage. No dummy workflow records or false completed migrations for these entities were added. Future mutation invariants require the approved transactional gateway; current business APIs are read-only.

## 7. Synthetic dataset and integrity verification

| Entity | Actual count |
| --- | --- |
| Roles / users | 4 / 7 |
| Customers | 120 |
| Products / inventory | 60 / 60 |
| Orders / items | 600 / 1,200 |
| Payment attempts | 700 |
| Tickets | 100 |
| Historical simulated refunds | 3 |

Fixture version `webintentos-demo-v1.1`, seed `20261205`, fixed business instant `2026-12-05T06:30:00Z`. Activity spans roughly one year, with November 2026 populated. IDs use a committed UUIDv5 namespace and stable fixture keys. Independent seeded order item plans produce coherent order/payment values.

Validated every order total, FK, available stock, cumulative refund balance, one-capture/order condition and ticket/order customer relationship. Canonical fixtures preserved: ORD-0101/PAY-0101 with `insufficient_funds`; PAY-0102 captured 500,000 minor units with zero refunds; SKU-001/002/003; SKU-004 at 3 on hand, 1 reserved, reorder point 5; CUS-007/008 named Asha Demo with tickets; TKT-001 assigned to Support Agent A; TKT-002 open/unassigned; active eligible Support Agent B.

Repeated generation after guarded reset produced the same canonical business hash:

`129eaeab0a65a416d9cd6b621d1ddd441ad6c57c9e44cc3b04bf092abbefbcd4`

Hash excludes randomized password hashes, sessions and runtime audit. Real authentication time is separate from demo time. Reset refuses an unrecognized marker or non-demo environment; no existing non-demo database was deleted. The delivered local database has these validated records and no retained generated login password; owner sets a chosen password through the local command below.

## 8. Authentication and role-permission matrix

Argon2id uses time_cost=2, memory_cost=19,456 KiB, parallelism=1 and random salts. Opaque random tokens are stored only as SHA-256 digests. Cookie is HttpOnly, SameSite=Lax, path `/`; Secure is required in production. Sessions expire on real UTC time and revoke on logout/password setup. Per-session HMAC CSRF protects logout, with exact Origin enforcement. Login itself requires configured Origin. One-process limiter enforces 5 attempts/account/minute and 20/IP/minute.

| Capability | Administrator | Operations Manager | Support Agent | Analyst |
| --- | --- | --- | --- | --- |
| Dashboard | Organization | Organization | Scoped ticket metrics | Organization, no ticket detail |
| Products/inventory | Read | Read | Read | Read |
| Orders/payments | Read | Read | Assigned-ticket association only | Read with customer context masked |
| Customers/tickets | Read | Read | Assigned scope; customer email omitted | Denied |
| Reports route | Placeholder | Placeholder | Hidden/denied in UI | Placeholder |
| Refund execution | Unavailable | Unavailable | Unavailable | Unavailable |

Permissions are explicit sets including Administrator; there is no unrestricted administrator bypass. Future permission names do not imply implemented endpoints. Tests verify role enforcement, session expiry/revocation, CSRF/origin failures, scope and masking. Auth/session changes and corresponding audit rows commit together; role denials are persisted. No plaintext owner credentials are committed. Fixed test credentials exist only in isolated test fixtures.

## 9. Frontend and screenshots

Implemented login, protected sidebar/header layout, current-user/account controls, role-aware navigation, central intent preview bar, database dashboard and all six business list pages. Tables provide loading/error/empty states, pagination, search and relevant status/stock filters. Reports, workflow and audit routes explain their development stage. No timer creates fake success or workflow activity.

Actual captures from a live isolated fixture app:

- [Login](screenshots/login.png)
- [Dashboard](screenshots/dashboard.png)
- [Orders](screenshots/orders.png)
- [Inventory](screenshots/inventory.png)
- [Analyst-restricted route](screenshots/role-restricted.png)
- [Mobile support page](screenshots/mobile-support.png)

Desktop viewport 1440x1050; mobile 390x844. Browser tests confirm actual backend rows, role restrictions and no outer-page horizontal overflow. Tables scroll within their own labeled region. Sidebar scrolling fixes a browser-discovered mobile sign-out defect. Basic keyboard focus and skip link are present; full WCAG/screen-reader certification is not claimed. Login/dashboard/mobile screenshots were visually inspected during this task.

## 10. Startup instructions and actual URLs

The documented `scripts/setup.ps1` completed successfully against lockfiles, preserved existing `.env`, and applied/checkpointed migrations. Native startup scripts were executed successfully. Both development servers were left running at handoff:

- Application: **http://localhost:5173/** — live HTTP 200.
- API health/readiness: **http://localhost:8000/health** and **/ready** — live HTTP 200.
- OpenAPI: **http://localhost:8000/docs**; JSON schema checked at **/openapi.json** with HTTP 200.

To set a local password for all seven demo accounts without resetting business records, run from the repository root:

```powershell
.\scripts\passwords.ps1
```

Then sign in using `admin@webintent.example`, `ops.a@webintent.example`, `ops.b@webintent.example`, `support.a@webintent.example`, `support.b@webintent.example`, `analyst.a@webintent.example` or `analyst.b@webintent.example`, with the password just set. No password needs to be sent in chat.

Full fresh setup, seed, reset, tests and two-terminal startup are in [README](../README.md). Scripts check port availability and never terminate an unrelated process. For fresh clones, run setup then seed; for this populated workspace, use password setup instead. HTTPS production deployment has not been exercised.

## 11. Test results and exact commands

| Command | Final observed result |
| --- | --- |
| `$env:PYTHONPATH=(Resolve-Path backend).Path; backend/.venv/Scripts/python.exe -m pytest backend/tests -q --basetemp=.tmp/pytest-handoff --tb=short` | **42 passed, 0 failed, 0 skipped**, 9.77s; one upstream Starlette/AnyIO deprecation warning |
| `npm test` in frontend | **6 passed, 0 failed, 0 skipped**, one test file; final run 7.88s |
| `npm run build` in frontend | TypeScript and Vite production build passed; JS 252.38 kB / 79.04 kB gzip, CSS 16.50 kB / 4.46 kB gzip |
| `npm run smoke` in frontend | **2 passed, 0 failed, 0 skipped**, actual installed Edge browser; 17.7s suite |
| `backend/.venv/Scripts/python.exe -m pip check` | No broken requirements |
| `backend/.venv/Scripts/python.exe -m alembic -c backend/alembic.ini check` | No new upgrade operations detected |
| `.\scripts\setup.ps1` | Passed; npm installed 120 packages from cached lockfile, existing configuration preserved |
| `.\scripts\seed.ps1 -ValidateOnly` | Passed on delivered database, counts/hash as above |
| PowerShell parser inspection | All six PowerShell scripts parse successfully |
| Git checks | Staged whitespace check clean; ignored env/databases/dependencies excluded; narrow credential-pattern scan clean |

Backend tests cover migrations/readiness, fixture validation/reproducibility/reset guards, FK/money/stock/status/uniqueness constraints, optimistic conflicts, four roles, auth rejection, expiry, logout/revocation, CSRF/origin, throttling, scope/masking, pagination, dashboard oracle and restart persistence. Password setup is tested to preserve business hash, revoke sessions and update all seven hashes.

React tests cover login/protection, role navigation, dashboard data, forbidden routes, intent-preview honesty, list loading/error/empty/retry and pagination. Browser tests cover real cross-origin cookie login, database retrieval, filtering, mobile navigation/sign-out, analyst denial and support scope. No test tools were unavailable.

Earlier failures were preserved as findings and corrected: historical refund initially referenced a failed payment; mobile sign-out was outside the reachable viewport; a request mock needed an explicit parameter type for TypeScript. An initial cold browser navigation timed out; subsequent live tests found/fixed the mobile issue and passed. A manual OpenAPI check initially guessed 13 paths; enumerating the required endpoints confirmed the correct count is 12. No acceptance assertion was relaxed to conceal a product defect.

## 12. Security controls and validation

Validated server-derived roles, explicit permissions, unauthorized 401/403 responses, assignment scope, masked analyst context, Argon2id hashes, opaque sessions, logout replay rejection, real-time expiry, CSRF/origin checks, login throttling and guarded local seed/password commands. Config rejects short/blank secrets, real-payment mode and insecure production settings. Refund mutation is absent until approval/idempotency is complete.

`.env`, `.tmp`, virtual environments, node_modules and business databases are ignored. Staged-file checks confirmed none was committed; a narrow key/private-key pattern scan found no matches. This is not a comprehensive independent security audit. Password test fixtures are isolated from the delivered owner database. No financial provider, arbitrary model execution or paid API exists.

## 13. Known defects, blockers and deferred features

No known critical defect remains in tested Task 01 functionality. The upstream Starlette/AnyIO deprecation warning is retained; no dependency upgrade was attempted merely to suppress it. Production HTTPS/cookie deployment, independent penetration testing, exhaustive accessibility and PostgreSQL are unverified. Throttling is process-local and supported for one API process, not distributed deployments.

Intent/graph planning, action registry/dispatcher, execution/approval/idempotency persistence, business mutations, exports and full audit browsing are intentionally not implemented. Core domain tables exist; workflow tables and linkage omissions are listed in section 6. There is no runtime language model or offline interpreter yet. Cost/depth planner correction and the remaining mandatory execution safeguards are documented for Task 02.

Dataset generation dates and business hash are reproducible; password salts, auth/audit times and session tokens intentionally are not. Actual native owner login needs a chosen local password via the documented prompt. No reusable owner password was printed or committed. Docker remains unavailable and is unnecessary. Full transitive license review and submission materials remain future work.

## 14. Git status and local commit information

Baseline commit: **`73d5954`**. Verified implementation commit: **`c6b31c9`**, `feat: implement Task 01 operations foundation`, containing 59 changed/new files including six screenshots. This completion report is saved in a separate local documentation checkpoint; use `git log -3 --oneline` for current handoff history. No remotes, pushes, public deployment or submission occurred. Local configuration/runtime data are intentionally ignored.

## 15. Recommendation for Task 02

Recommend Project Manager review and subsequent authorization for the intent engine and registered action architecture. Begin by adding migration-backed workflow/approval/idempotency persistence, then typed action definitions and grounded-state planning with nondominated cost/depth handling. Keep mutation execution unavailable until approval, execution-time authorization, atomic audit and idempotency tests pass. Modeled path costs must remain distinct from measured interactions/latency, and client acknowledgment must remain distinct from business verification.

**Stop after Task 01. Await Project Manager authorization before Task 02.**
