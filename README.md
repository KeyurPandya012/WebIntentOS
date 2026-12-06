# WebIntentOS

**From User Intent to Verified Action**

An enterprise operations web application that turns supported written objectives into reviewable, permission-aware plans and verifies their business results. Built for the Web Development track of **SpectoV National Hackathon 2026**, challenge **SNH-WD-05**. The assigned submission Project ID remains owner-supplied.

![Enterprise dashboard](benchmarks/screenshots/QA-dashboard.png)

[Submission package](submission/README.md) · [Five-minute demo](docs/DEMO_VIDEO_SCRIPT.md) · [Measured results](docs/FINAL_EVALUATION_SUMMARY.md) · [Architecture](docs/RELEASE_ARCHITECTURE.md) · [AI disclosure](docs/AI_USE_DISCLOSURE.md)

**Live Free demo:** [webintentos-klb6.onrender.com](https://webintentos-klb6.onrender.com). Task 07B independently verified HTTPS login, business workflows, role restrictions and mobile layout. See the [Free demo guide](docs/RENDER_FREE_DEMO.md) and [repair evidence](docs/TASK_07B_COMPLETION_REPORT.md). It uses isolated temporary synthetic data: sleep/restart can erase sessions, mutations and history. No paid plan or disk is used. The persistent candidate remains available separately.

## Problem and solution

Investigating a failed payment or assigning a ticket can require several screens, record lookups and knowledge of the allowed sequence. WebIntentOS lets a user state a supported objective, inspect its plan and execute through the same authorization gateway as conventional controls. Business verification and browser presentation have separate statuses, so a lost screen update does not imply a failed or duplicated write.

The interpreter uses a bounded deterministic offline grammar. No trained language model, provider key or external payment service participates in execution. Unsupported requests can be rejected or clarified. Refunds are synthetic simulations only.

## Key capabilities

- Database-backed dashboard, orders, payments, products, inventory, customers, support tickets and monthly reports/CSV.
- Scoped entity clarification and actual bounded Dijkstra search over grounded actions and application state.
- Manual and intent controls share registered actions, role/resource scope and current-state checks.
- Exact refund confirmation, transactional idempotency and optimistic versions protect supported writes.
- Workflow Intelligence Studio, step details, persisted history, Trust and Reliability evidence and explicit recovery.
- Fresh database verification and allowlisted browser effects with rendered-result acknowledgment.

```mermaid
flowchart LR
 U[Business user] --> UI[React workspace]
 UI --> API[FastAPI session / CSRF / scope]
 API --> IR[Offline interpreter and resolver]
 IR --> P[State registry and bounded Dijkstra]
 P --> E[Executor / registered-action gateway]
 API --> E
 E --> DB[(SQLite business state / workflows / artifacts / audits)]
 E --> V[Fresh-state verifier]
 V --> DB
 V --> UI
 UI --> ACK[Rendered-result acknowledgment]
 ACK --> API
```

Stack: React 19, TypeScript, Vite, Lucide, FastAPI, Pydantic, SQLAlchemy, Alembic, Argon2 and SQLite. pytest, Vitest/Testing Library and Playwright/Edge verify behavior. [Exact versions and licenses](docs/DEPENDENCIES.md).

## Native Windows quick start

Tested with Windows 11, Python 3.13.6, Node 24.16.0 and npm 11.13.0. Edge is needed for browser tests. Docker is unnecessary. From PowerShell:

```powershell
cd B:\SpectoVX
.\scripts\setup.ps1
# Only for a NEW empty database; secure password prompt:
.\scripts\seed.ps1
.\scripts\start.ps1
```

Setup creates the backend venv, installs locked dependencies, creates an ignored `.env` with a fresh secret if absent and applies migrations. Existing configuration and business records are preserved. Seed refuses populated databases. Python uses public PyPI; npm tries cache then its public registry. Respect organization-managed PowerShell policy.

**Existing workspace:** skip seeding. Run `scripts/passwords.ps1` if you need to set your own password. This guarded, explicitly invoked procedure updates seven recognized synthetic accounts and revokes sessions without changing business records. It refuses production/non-demo databases.

The launcher checks dependencies, configuration, migrated database/accounts and ports. It starts both services, prints URLs and never resets data or terminates unrelated processes. `scripts/start.ps1 -CheckOnly` performs preflight without launching. Stop with `scripts/stop.ps1`. Logs and process identity records are ignored under `.tmp/native-launch/`.

| Service | Actual local URL |
| --- | --- |
| Application | http://localhost:5173 |
| API / development OpenAPI | http://localhost:8000 / http://localhost:8000/docs |
| Health / readiness | http://localhost:8000/health / http://localhost:8000/ready |

Use `localhost` consistently for cookies and origins. Fallback: run `scripts/backend.ps1` and `scripts/frontend.ps1` in separate terminals, then Ctrl+C in each to stop.

## Demo accounts and safe recording

No shared plaintext password is published. Each synthetic account uses the password configured locally.

| Exact email | Role |
| --- | --- |
| admin@webintent.example | Administrator |
| ops.a@webintent.example | Operations Manager |
| ops.b@webintent.example | Operations Manager |
| support.a@webintent.example | Support Agent |
| support.b@webintent.example | Support Agent |
| analyst.a@webintent.example | Analyst |
| analyst.b@webintent.example | Analyst |

Stop existing servers, then use `scripts/start.ps1 -Demo` to record writes on a separate fixture. The first launch securely prompts for a password and creates `.tmp/task06-demo/recording.db`. Later launches preserve that state. For an existing recording fixture, `scripts/start.ps1 -Demo -SetDemoPassword` securely configures a new password. No fault injector or test-only HTTP control runs in this mode. [Recording and reset runbook](docs/DEMO_RUNBOOK.md).

## Supported objectives

Enter one objective in **Business objective**, choose **Plan objective**, review the steps and choose **Execute workflow**. Refund simulation requires exact confirmation.

| Exact objective | Suggested account |
| --- | --- |
| `Find why the payment for ORD-0101 failed` | ops.a |
| `Compare SKU-001, SKU-002 and SKU-003` | analyst.a or ops.a |
| `Show products below their reorder point` | analyst.a or ops.a |
| `Export November 2026 net receipts report as CSV` | analyst.a |
| `Open my unresolved tickets for customer CUS-007` | support.a |
| `Show Asha Demo's tickets` | ops.a, then clarify |
| `Assign TKT-002 to support agent B` | ops.a or admin |
| `Simulate a refund of INR 500 for PAY-0102 because of a damaged item` | ops.a or admin |

An Analyst requesting the refund must receive a denial. Support users see assigned tickets and limited related context. Analysts cannot access customer/ticket detail. Manual forms use the same gateway.

Comparison costs 5 from dashboard and 2 after validating a current actor-owned Products result. These are modeled operation weights. Route/selection alone cannot prove freshness. Reports use Asia/Kolkata boundaries with exclusive end dates. The fixture business clock stays at **5 December 2026, 12:00 Asia/Kolkata**, even when recorded later.

## Actual evaluation

Accepted Task 05 checkpoint: `1437068`. Evaluated application source: `57364f1`. Task 06 preserves application code and frozen benchmark evidence.

| Measure | Observed result |
| --- | --- |
| Intent recognition | **21/30, 70%** |
| Parameter exact match | **25/30, 83.33%** |
| Scripted UI goals | **54/54** |
| Manual / intent interactions | **111 / 96** |
| Aggregate / median paired reduction | **13.51% / 0%** |
| Returned optimal plans / total bounded cases | **60/60 / 129** |
| Forbidden requests blocked | **17/17** |
| Correlated rejection audits | **3/17**, incomplete |
| Recoverable faults recovered | **5/5** |
| Integrity agreement | **21/21**, zero false successes |
| Accepted regression baseline | **199 backend + 22 frontend + 10 browser = 231**, build passed |

The 90% recognition, 85% extraction and 30% median interaction-reduction proposals were missed. The same development agent authored the post-development corpus and froze labels before execution. This is a controlled scripted study with **zero human participants** and no measured human speedup. Returned-plan optimality is separate from 129 bounded outcomes, including no-path and budget exhaustion.

API sequence p95 spans **365.59–889.00 ms**, 30 samples per eight workflows, excluding auth/setup/human/UI. Real local HTTP read p95 was **22.29/96.12/207.83/412.66 ms** at 1/5/10/20 clients, 60 requests each, zero failures among 240 requests. Twenty-client p95 missed the 300 ms proposal. [Methods and all CSV/JSON/chart assets](benchmarks/README.md).

![Measured interaction reductions, including regressions](benchmarks/charts/04-interaction-reduction.png)

## Security, persistence and recovery

Argon2 hashes, HttpOnly sessions, exact Origin and per-session CSRF protect mutations. The server supplies trusted role/scope facts. Protected writes recheck approval fields, current permissions and versions, then atomically commit business changes and execution/audit evidence. Persistent idempotency reconciles duplicate execution and lost postcommit responses. A missing browser acknowledgment leaves presentation pending. Reopen the result rather than submit a new financial request.

Search limits: 5,000 states, 12 actions, 500 ms. Retry/replan limits: two each. Deadlines are cooperative. SQLite persists business data, workflows, report artifacts, approvals, idempotency and audit. Startup never reseeds or calls `create_all`.

[Same-origin deployment preparation](docs/DEPLOYMENT.md) describes the persistent candidate. The actual [Task 07B public demo](docs/RENDER_FREE_DEMO.md) is now live on Render Free with ephemeral storage and independently verified HTTPS. Source was pushed to the owner-authorized repository. No paid hosting or hackathon submission occurred.

## Verify and explore

```powershell
.\scripts\seed.ps1 -ValidateOnly
.\scripts\test.ps1
# Stop servers first; browser tests use isolated databases on ports 8000/5173:
.\scripts\test.ps1 -Browser
backend/.venv/Scripts/python.exe scripts/audit_secrets.py
backend/.venv/Scripts/python.exe benchmarks/scripts/validate_artifacts.py
```

Tests use separate fixtures. Browser regression refreshes historical screenshot paths. Frozen Task 05 captures remain in `benchmarks/`. [Final release verification](docs/TASK_06_COMPLETION_REPORT.md) · [Machine-readable release evidence](submission/release-verification.json).

| Directory | Contents |
| --- | --- |
| `backend/app`, `backend/migrations` | Application and schema migrations |
| `frontend/src` | Enterprise workspace and UI tests |
| `backend/tests`, `frontend/e2e` | Security, integrity and genuine browser regression |
| `scripts` | Setup, seed, password configuration, native launcher and release tooling |
| `benchmarks` | Frozen datasets, raw/results, reproducible scripts, charts and captures |
| `submission` | Exact asset index, diagrams, release checklist and dependency notices |
| `docs` | Architecture, security, evaluation, presentation, demo and submission text |

## Limits and future scope

Limited paraphrase coverage, single-node SQLite, process-local throttling, sequential synchronous execution, cooperative deadlines, partial rejection auditing, owner-only history, capped reads and incomplete accessibility certification remain. Local static/configuration tests do not certify a deployed TLS service or enterprise capacity. [Known limitations](docs/KNOWN_LIMITATIONS.md).

Future work includes independently evaluated language coverage, complete rejection auditing, human usability research, accessibility review and separately validated production persistence/execution. No distributed architecture or runtime LLM integration is claimed.

## AI and third-party disclosure

Codex assisted implementation, tests, evaluation and release materials. The owner must verify and understand the work. Data comes from the deterministic synthetic generator. Product screenshots are genuine, and charts derive from measured artifacts. [Full disclosure](docs/AI_USE_DISCLOSURE.md) · [Third-party notices](docs/THIRD_PARTY_NOTICES.md). Original project licensing remains the owner's decision. Upstream license terms continue to apply.
