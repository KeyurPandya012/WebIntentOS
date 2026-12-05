# Task 02 completion report

5 December 2026 · WebIntentOS · SNH-WD-05. **Task 02 ready for Project Manager review. Task 03 is not authorized or started.**

## 1. Executive summary

Implemented an actual offline intent-to-action vertical slice: strict interpretation and scoped resolution, genuine state-space Dijkstra planning, registered actions, secure persisted execution, read-back verification, ticket assignment, exact self-confirmed simulation refunds, idempotency, net receipts/CSV artifacts, bounded recovery and functional React integration. The owner database was migrated without changing business records.

| Status | Scope |
| --- | --- |
| Implemented and verified | Core parser/resolver, state/registry/planner, all ten scenario business outcomes, migration, dispatcher, approval/idempotency, fresh-state checks, recovery tests, workflow/audit APIs, command/results/history UI |
| Implemented but not exhaustively verified | Cooperative action deadlines; accessibility beyond existing keyboard/responsive checks; larger datasets/high concurrency |
| Partially implemented | Recovery is bounded synchronous/resume-on-request orchestration; manual dispatch API exists but complete manual mutation forms are Task 03; history access is deliberately owner-only, including administrators |
| Not implemented | Optional external LLM adapter, unrestricted language understanding, background workers, advanced graphs, distributed orchestration, full manual reporting/mutation UI |
| Blocked | No blocker to the tested Task 02 acceptance slice |

No paid service, downloaded model, real financial integration, public deployment or fabricated execution was used.

## 2. Baseline regression verification

Started from clean `main` at `f0e30e3`, with Task 01 implementation `c6b31c9` and Task 00 baseline `73d5954`. Read the approved engine, security, scenario, data and requirement documents. Before changes: **42 backend tests passed** (9.14s), **6 frontend tests passed**, **2 live browser tests passed** (16.2s), and TypeScript/Vite production build passed. Migration revision was `0001_foundation`.

The two development servers started in Task 01 were identified by process command lines pointing inside this workspace and stopped for isolated browser tests. No unrelated process was terminated. Both updated native development servers were restarted at handoff.

## 3. Database migration and data preservation

Applied Alembic **`0002_engine`**, adding intent_requests, workflow_executions, workflow_steps, step_attempts, approval_requests, idempotency_records and report_artifacts; extended action_audit_logs with execution/step links and JSON evidence. Workflow statuses are constrained; step ordering and actor/key idempotency have unique constraints. Approvals use real UTC expiry and one-use persisted state. Fresh databases are migrated in every isolated test fixture.

The first development upgrade failed on unnamed foreign keys in SQLite batch migration. Corrected the constraint names, verified that only seven newly created workflow tables were empty, removed only those empty tables, and reran successfully. Added explicit `BEGIN IMMEDIATE` around migration DDL so subsequent failed upgrades roll back as a unit. No original business table/record was removed or regenerated.

Before and after migration and final testing, owner counts remain: **4 roles, 7 users, 120 customers, 60 products, 60 inventory rows, 600 orders, 1,200 items, 700 attempts, 100 tickets and 3 historical simulated refunds**. Canonical business hash remains:

`129eaeab0a65a416d9cd6b621d1ddd441ad6c57c9e44cc3b04bf092abbefbcd4`

`alembic check`: no new upgrade operations detected. All automated mutations used isolated test/evidence databases.

## 4. Intent interpreter

Implemented a deterministic offline provider with normalized vocabulary, patterns, codes, status aliases, goal/parameter extraction and strict Pydantic contracts. It emits goals and parameters, never action sequences. Supports payment investigation/filtering, product comparison, stock detection, bounded net receipts reports/export, customer/ticket lookup, assignment and simulation refunds.

Dates use the fixed business clock: today/yesterday, this/last month, named month/year and explicit half-open ISO intervals bounded to 366 days. Session and approval expiry use actual UTC time. INR amounts become integer minor units; malformed/negative/fractional-minor/unsupported-currency/excessive amounts reject. Missing values clarify. Negated/conditional/compound commands, executable content and unsupported report types are rejected or explicitly clarified. Text is redacted before interpretation/persistence.

A provider protocol is defined, but no external provider/model is connected. This is bounded parsing, not a trained model or unrestricted language understanding. No calibrated confidence claim is made.

## 5. Entity resolution and clarification

Scoped database queries resolve stable product/customer/order/payment/ticket codes, full product/customer names and eligible staff names, email identifiers or IDs. Permissions are checked before candidates are exposed. Ambiguous names never select arbitrarily.

S07 persists the original redacted objective, presents authorized CUS-007/CUS-008 candidates with minimal distinguishing fields, validates a selected candidate server-side, resolves again and builds a fresh plan revision. Invalid candidate choices and other-owner clarification are rejected. Changed resource scope is also checked when reading old artifacts, not just when initially producing them.

## 6. Action registry and application state

Thirteen code-controlled actions are registered: the twelve requested IDs plus customers.search. Each declares strict input/output schemas, artifact schema where relevant, permission requirements, prerequisites, pure modeled effects, observed postconditions, non-negative cost, version, sensitivity/approval policy, idempotency/retry behavior, timeout and reversibility metadata. Unknown IDs and negative costs reject. Trusted handler branches cannot be supplied by model/user text.

Planning state uses authorized route plus immutable facts. Trusted snapshots carry product/inventory/payment/ticket versions; context filters are restricted to supported keys/types. A route or selection alone never creates a completion fact. Product retrieval can be skipped only with an actor-owned compatible artifact, matching selected IDs and matching current product/inventory versions. Writes are eligible only for the explicitly requested write goal.

## 7. Planner algorithm and correctness

Dijkstra searches grounded application states using **`(state, remaining_steps)`** distance keys, deterministic action-name ties and non-negative integer costs. No intent-to-action-list dictionary exists. Goal predicates and action eligibility determine successors, and the heap search reconstructs the plan.

Bounds: 5,000 expanded states, 12 actions and 500ms. Exhaustion returns budget_exceeded with optimal=false; unreachable goals return no_path. Optimality is limited to the finite modeled graph and cost function, not global real-world workflows, clicks or latency.

Tests include the specific cheaper/deeper-versus-costlier/shallower counterexample, deterministic ties, negative costs, no path, state/time exhaustion, an independent bounded exhaustive oracle over 27 weight combinations, permission pruning, inactive-product prerequisites, stale cache and an unseen SKU-005/007/009 combination.

## 8. Actual context-dependent plans

Same objective: `Compare SKU-001, SKU-002 and SKU-003`.

| Trusted starting context | Actual generated sequence | Modeled cost | Expanded states |
| --- | --- | --- | --- |
| Dashboard, no cache | ui.navigate → products.search → products.compare → ui.present | 5 | 6 |
| Products, matching owner artifact and versions | products.compare → ui.present | 2 | 2 |

Tests also change a product version and confirm retrieval reappears. Omitting cache proof also restores retrieval. Live browser screenshots show both plans; the difference is computed by search, not chosen by a scenario template.

## 9. Secure execution and business handlers

Both workflow execution and the manual-step API use one dispatcher. It reloads user/session/role, validates the registered action and immutable plan arguments, checks resource scope/current versions/prerequisites, enforces approval and idempotency, then executes trusted SQLAlchemy handlers under `BEGIN IMMEDIATE`.

Reads produce real typed artifacts. Payments report recorded processor reasons without invented diagnoses. Stock uses on_hand minus reserved. Comparison uses actual prices/stock. Reports use captured payments less simulated refunds by event date, with business-calendar bounds. CSV escapes formula-like cells and is checked against stored artifact content before download. Assignment checks active eligible staff and ticket version/status. Simulation refunds preserve capture records and enforce captured balance inside the serialized transaction.

The manual API accepts a matching owned workflow/step and idempotency key. It cannot supply arbitrary handler code, alter planned parameters or skip earlier verified steps. Complete manual business mutation forms remain Task 03 work.

## 10. Confirmation and idempotency

Persistent approvals bind actor, execution, plan revision, action/version, canonical arguments/digest, resource/version, displayed amount/currency, nonce, expiry and one-use status. The UI explicitly labels self-confirmation and simulation. Configured expiry defaults to 300 real-time seconds. Rejection/expiry produces no refund; changed revisions/amounts/versions invalidate approval. Approval consumption, ledger write, idempotency record, step output and committed audit evidence share one transaction.

Same actor/key/payload returns persisted output; changed identity conflicts. Unique keys plus SQLite write serialization prevent concurrent duplicate mutations. Tests cover approval/rejection/expiry/replay/wrong actor, altered parameters/revision/resource, permission revocation after approval, direct gateway attempts, duplicate concurrent requests and a fresh app instance using persisted idempotency state.

## 11. Verification and recovery

Handlers do not alone determine success. In-transaction invariant checks are followed by a separate-session fresh read and persisted verification evidence. Assignment checks assignee/version; refund checks its unique ledger row, exact amount/currency, cumulative balance and remaining amount; reports/read artifacts check actual filters/data/checksum. UI projection steps are distinct from business verification.

Recorded test failures include a recoverable export read error (failed attempt then successful retry), a permanent safe-stop, deliberately wrong output, stale-state replanning, missing audit persistence and a lost response after a committed assignment. Committed writes are reconciled from step/idempotency/domain evidence before retry. Audit failure rolls back the protected mutation. Retry limit is two; replan limit is two. Changed sensitive state demands a new revision and confirmation.

Business-verified results remain presentation pending until a matching rendered result/view is acknowledged. A client acknowledgment cannot authorize or verify a business mutation. Lost acknowledgment is recoverable by reopening the execution from history. Execution proceeds in bounded synchronous calls; there is no background worker or automatic continuation when no request arrives. Cooperative deadlines cannot interrupt a hung native call. Process-kill recovery was not exhaustively tested; post-commit interruption and new-app-instance replay were tested.

## 12. Frontend integration and genuine screenshots

The command bar submits to the actual backend and shows typed objective, generated plan/cost, real statuses/timing/verification, explicit execution, scoped clarification, exact confirmation, result tables/artifacts, denial/error states and persisted history. Issued projections navigate, apply filters, select rows, show authorized artifacts and refresh business data. No generated JavaScript/URL or success-animation timer is executed. A requestAnimationFrame checks that the matching result has actually rendered before acknowledgment.

Actual browser captures:

- [Submitted objective and generated plan](screenshots/task02-generated-plan.png)
- [Verified comparison result](screenshots/task02-comparison-result.png)
- [Validated cached-context plan](screenshots/task02-cached-plan.png)
- [Clarification](screenshots/task02-clarification.png)
- [Unauthorized refund denial](screenshots/task02-denied.png)
- [Exact sensitive-action confirmation](screenshots/task02-confirmation.png)
- [Verified assignment](screenshots/task02-verified-assignment.png)
- [Verified simulation refund](screenshots/task02-verified-refund.png)
- [Persistent history](screenshots/task02-history.png)

Comparison-result and confirmation screenshots were visually inspected. Native app is running at **http://localhost:5173/**; API health/readiness at **http://localhost:8000/health** and **/ready** returned 200 after restart. Existing local password/configuration is preserved. Use README's guarded password prompt if a local demo password has not been set.

## 13. Ten-scenario implementation matrix

All rows have actual typed intent, generated plan, costs, result, verification and audit evidence in [task02-scenarios.json](evidence/task02-scenarios.json). These TestClient observations deliberately leave UI acknowledgment pending; real browser assertions are separately identified below.

| Scenario / role | Implementation and actual business result | Cost | Verification evidence |
| --- | --- | --- | --- |
| S01 / Operations | ORD-0101 resolves PAY-0101; reason insufficient_funds | 5 | Backend query/read-back/artifact/audit |
| S02 / Analyst | Three actual products compared; validated cache removes retrieval | 5 → 2 | Backend plus live browser plans/results/navigation/history |
| S03 / Operations | Low-stock set includes SKU-004, availability 2, reorder point 5 | 4 | Backend plus live browser filter and result |
| S04 / Analyst | November net receipts artifact and safe downloadable CSV | 7 | Backend totals, typed artifact, checksum/download tests |
| S05 / Support A | Authorized unresolved CUS-007 tickets only | 4 | Backend scope checks; base support browser regression retained |
| S06 / Operations | Approved INR 500 simulated ledger entry; remaining INR 4,500; original INR 5,000 capture preserved | 9 | Backend ledger/idempotency plus live browser confirm/reject/result |
| S07 / Operations | Two Asha Demo candidates; CUS-007 choice resolved and freshly planned | 4 after clarification | Backend candidate tests plus live browser dialog/filter |
| S08 / Analyst | Refund denied before any executable plan or ledger change | No plan | Backend denial/audit plus live browser rejection |
| S09 / Analyst | One pre-commit export failure recovered with one retry and one artifact | 7 | Test-only injection, failed/successful attempts and artifact verification |
| S10 / Operations | TKT-002 assigned to Support B, version 2 | 7 | Fresh database check plus live browser/API independent assignment assertion |

S01, S04, S05 and S09 do not claim dedicated full browser command runs. They have real backend workflow evidence; the shared command/result integration is independently covered by the browser suite. Fault injection exists only as test-owned callbacks with app_env=test; no public request can enable it.

## 14. Exact test commands and results

| Command | Final observed result |
| --- | --- |
| `$env:PYTHONPATH=(Resolve-Path backend).Path; backend/.venv/Scripts/python.exe -m pytest backend/tests -q --basetemp=.tmp/task02-serialized --tb=short` | **91 passed, 0 failed, 0 skipped**, 17.62s; one upstream Starlette/AnyIO deprecation warning |
| `npm test` in frontend | **9 passed, 0 failed, 0 skipped**, 2 files, 3.41s |
| `npm run smoke` in frontend | **5 passed, 0 failed, 0 skipped**, actual Edge browser, 24.6s |
| `npm run build` in frontend | TypeScript + Vite passed; JS 263.27 kB / 82.08 kB gzip; CSS 19.69 kB / 5.12 kB gzip |
| `backend/.venv/Scripts/python.exe -m alembic -c backend/alembic.ini check` | No new upgrade operations detected |
| `.\scripts\seed.ps1 -ValidateOnly` | Original owner counts/hash and integrity checks passed |
| `$env:PYTHONPATH=(Resolve-Path backend).Path; backend/.venv/Scripts/python.exe backend/tests/engine_evidence.py` | Exited 0; 11 actual observations covering 10 scenarios plus second comparison context |

All 42 original backend tests and both original browser tests remain. One obsolete frontend placeholder assertion was replaced with a stronger actual intent-request/clarification assertion; the rest of its role/dashboard regression remains. Added 49 backend cases and three React tests. The first new browser run exposed an ambiguous status locator matching both execution and table loading; scoping it to the execution panel preserved the required success assertion. A later backend run exposed an intermittent optimistic-version race in concurrent verification/final-status metadata writes: the ledger still deduplicated, but a request could return 500. Serialized those metadata transactions with BEGIN IMMEDIATE and expanded the unchanged concurrency guarantees to five independent cases; the full 91-case suite then passed. Independent Python raw-row oracles also validate report totals and low-stock membership. No product assertion was weakened to hide a failure.

## 15. Actual engineering observations

Single development captures, not a statistical benchmark or click/accuracy comparison. Host/runtime: the existing 16-logical-processor Windows machine, Python 3.13.6 and Node 24.16.0; same locked dependencies as Task 01. No held-out evaluation corpus was tuned or measured.

| Observation | Planner ms | Expanded states | Most recent execution-call ms |
| --- | --- | --- | --- |
| S01 investigation | 0.251 | 6 | 96.75 |
| S02 dashboard | 0.149 | 6 | 68.58 |
| S02 validated cache | 0.093 | 2 | 36.76 |
| S09 one safe retry | 0.274 | 6 | 196.91 |
| S10 assignment | 0.159 | 6 | 72.46 |

Raw metrics retain interpretation, resolution, planning, states/path/cost, step timings/fresh verification timing, retry/replan counts and outcomes. The separate human_confirmation_wait_ms field measures approval creation-to-decision wall time, including UI/transport; automated fixture confirmations are not human-task measurements. Execution_ms is the most recent execute/resume call's duration, not cumulative goal completion time across waits. No p95, recognition accuracy, manual-interaction savings or generalized performance improvement is claimed.

## 16. Security validation and limitations

Verified CSRF/origin/session controls, server-derived current permissions, wrong-owner rejection, support scope including historical artifacts, analyst masking, strict inputs/output artifacts, unknown action rejection, approval bindings/replay, concurrency/idempotency, CSV/data tampering detection, rollback on audit failure and no real financial integration. Staged checks excluded .env, databases, dependencies and temporary files; a narrow key/private-key pattern scan found no matches. This is not a comprehensive security audit or tamper-proof local database.

History is currently owner-only, including administrators; broader delegated audit browsing is deferred. Read artifact result sets cap at 100 rows. Offline language coverage is bounded and unsupported constraints fail/clarify rather than being universally understood. SQLite/one API process is the supported deployment boundary; PostgreSQL, distributed workers, production HTTPS and exhaustive process-kill recovery are untested. Full modal focus management/accessibility and complete traditional mutation forms remain UI work. These limits do not grant missing permissions or enable unsafe writes.

## 17. Files created or modified

New backend modules: actions/{registry,artifacts,handlers}, intent/{contracts,interpreter,resolver}, planner/{search,state}, execution/service and api/workflows. Updated models/config/main and migration environment; added revision 0002_engine, test_engine.py and engine_evidence.py.

New frontend modules: features/intent/Engine.tsx and Engine.test.tsx, engine.css and e2e/engine.spec.ts. Integrated App, BusinessPage and main styles; adapted the placeholder regression assertion. Updated README, .env.example and AI disclosure. Added raw scenario JSON and nine Task 02 screenshots; existing screenshot regression captures were refreshed from the current app. Dependency manifests/locks are unchanged. This report is the final handoff document.

## 18. Git status and local checkpoint

Initial implementation checkpoint **`c6cbf7f`**, `feat: implement Task 02 verified intent-to-action engine`, contains 43 changed/new files and genuine evidence. The final handoff checkpoint also includes the concurrent metadata-write correction, stronger independent/concurrency tests, refreshed observations and this report; inspect `git log -3 --oneline` for its exact hash. Task 01 history remains intact. No remotes/pushes/public deployment/submission occurred. The development servers are running locally; runtime data/config remain ignored.

## 19. Recommendation for Task 03

Recommend review and subsequent authorization for the remaining professional manual business forms, richer report presentation, graph visualization, modal accessibility and frontend polish. Keep using the same dispatcher/approvals/idempotency rather than duplicating write logic. Task 04 should expand crash/recovery hardening and deployment/security checks; Task 05 should perform the held-out and paired manual-versus-intent evaluation.

**Stop after Task 02 and await Project Manager authorization.**
