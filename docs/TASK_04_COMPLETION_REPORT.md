# TASK 04 — Completion report

WebIntentOS · From User Intent to Verified Action · SNH-WD-05. 5 December 2026. Ready for Project Manager review within the verified scope below. Task 05 has not started. No comprehensive security certification or enterprise production-readiness claim is made.

## 1. Executive summary

Hardened the existing engine without replacing its architecture. Corrected incomplete approval binding, insufficient returned-write-field verification, artifact integrity gaps in workflow/cache paths, current-role history exposure, idempotency-key step binding, duplicate presentation audits and stale frontend acknowledgment handling. Added streamed request limits, safe production configuration/same-origin support, append-only ORM audit guards and an evidence-driven Trust and Reliability panel.

Final complete suites: **199 backend, 22 frontend and 10 browser tests passed**; TypeScript and production build passed. All original 127 tests remain. Owner counts/hash are unchanged. All critical mutation tests use isolated cloned fixtures; before/after observations and genuine screenshots are supplied.

## 2. Baseline checkpoint and regression evidence

Started from clean accepted checkpoint `e98ed24`. Reviewed the Task 03 report/index, security/workflow design, 42 requirements, evaluation protocol, actual source, dependencies and deployment assumptions. Baseline backend: 104 passed, one upstream warning, 34.18s. Frontend: 15 passed, 6.73s. TypeScript/Vite build passed, 4.12s. Browser: eight passed, 1.5 minutes.

The initial browser invocation correctly refused occupied ports. Verified the native workspace process command lines before stopping only those servers, then reran the baseline successfully. No owner mutation or database migration was required; a backup was unnecessary because all adversarial tests use fixture clones and owner validation is read-only.

## 3. Requirement traceability and coverage

[Requirement verification matrix](REQUIREMENT_VERIFICATION_MATRIX.md) lists all 42 approved IDs, implementation locations, actual tests, status, limitations and corrective actions. [Security validation](SECURITY_VALIDATION.md) maps all ten canonical scenarios to backend/browser/manual/intent evidence and independent oracles. Test counts are not used as a substitute for scenario mapping.

Verified implementation is distinguished from partial accessibility, unavailable formal performance measurements, incomplete pre-dispatch durable rejection auditing and unimplemented submission artifacts. No frozen held-out utterance file was opened or changed.

## 4. Authentication and session validation

Verified Argon2id, random session tokens stored only as hashes, actual UTC expiry, logout revocation, inactive users, Secure/HttpOnly/SameSite production cookie behavior, exact Origin/CSRF checks, restrictive CORS and generic login errors. Existing throttle tests remain; new tests revoke/expire sessions after planning. Production rejects malformed origins and untrusted Host values and disables docs, ReDoc and OpenAPI routes. Credentials are excluded from bundles/log bodies.

Login limiting remains process-local and resets after process restart. Public TLS/proxy/session behavior has not been deployed or certified.

## 5. Role and resource authorization results

All four roles are tested in both manual and intent refund paths. Existing scoped list/detail/related-record tests preserve support ownership and analyst masking. New direct requests probe cross-actor execution, cancellation, clarification, approvals, history, audit, artifacts/downloads and UI acknowledgments. Execution checks both the original goal permission and the registered action permission.

Current-role/scope changes redact private history objectives and audit evidence. Permission loss after a durable write preserves partial execution state. Owner-only history remains owner-only; no role scope was broadened.

## 6. Input and intent safety results

Strict schemas reject unexpected actor/role/handler fields, invalid routes/filters, oversized commands and malformed values. Existing negative money/currency/date/pagination tests remain. New SQL/script/URL/prompt-override/compound-command tests cannot produce writes; a React test verifies stored script text is escaped. No eval, arbitrary handler, generated JavaScript, shell or raw executable SQL path exists.

ASGI buffering now enforces 16KiB on streamed/chunked bodies regardless of Content-Length; malformed length returns 400, oversized body/query returns 413. Queries are capped at 4KiB. These application bounds do not replace reverse-proxy connection/rate limits.

## 7. Approval validation results

A single authoritative matcher validates actor, execution, step/revision, action/version, normalized displayed parameters, resource/version and digest before decision and consumption. One-use state, expiry and nonce remain persistent. Tests cover approval/rejection/cancellation/expiry/replay, changed parameters/action/resource/version/revision, another actor, revoked permission, direct unapproved dispatch and duplicate concurrent decisions.

Before the fixes, ten new cases failed across approval binding and incorrect write output. After focused fixes the same assertions pass. No protected refund is committed before valid exact self-confirmation. Approval consumption shares the domain/idempotency/audit transaction.

## 8. Idempotency and concurrency results

Separate TestClients/sessions/connections with a barrier exercise actual simultaneous requests. Existing duplicate-refund tests, restart deduplication and payload conflict tests remain. New competing refunds request 300,000 minor units each against 500,000; exactly one 300,000 entry commits, leaving 200,000. Replanning the stale request requires fresh approval and still cannot exceed the remaining balance.

Duplicate confirmation yields one 200 and one 409. Competing ticket assignments produce one committed version increment and one stale-state replan. The concurrency fixture explicitly completes both read prerequisites before releasing the write barrier; an earlier unsynchronized run safely stopped during read verification rather than reaching the intended write race. Synchronization was corrected without weakening version/effect assertions.

Keys are actor/step/action/digest-bound; a different operation conflicts. SQLite BEGIN IMMEDIATE serializes decisions with a 10-second busy timeout. No distributed execution guarantee is inferred.

## 9. Transaction and audit atomicity results

Controlled persistence faults at domain insertion, approval consumption, idempotency insertion and committed-audit insertion each produce a safe error and unchanged ledger/balance/version; approval remains unconsumed and no success audit/idempotency effect survives. Existing ticket audit-outage regression remains. Protected writes sacrifice availability if their audit cannot commit.

Success evidence records actor, permission decision, schema validation, resource/state change, transaction/idempotency/confirmation and correlation. Fresh verification is persisted separately. Application audit routes are read-only; ORM update/delete listeners reject changes. Recognized development/test reset uses its guarded bulk deletion path. Privileged SQLite access is not tamper-proof, and an unavailable audit store cannot promise durable failure evidence. Some pre-dispatch auth/schema rejections have HTTP logs rather than action audit rows (DI-03 partial).

## 10. Failure recovery and restart reconciliation results

[Failure matrix](FAILURE_RECOVERY_MATRIX.md) covers A–J: precommit rollback, lost postcommit response, transient read, permanent failure, stale state, permission change, browser disconnect, application restart, verifier disagreement and audit/database failure. Test hooks require test mode and in-process callables; production exposes no injection route/control.

A simulated hard interruption after refund commit returns 500; a new app/engine explicitly resumes the persisted workflow, discovers the existing idempotent result, performs fresh verification and creates no second refund. UI remains pending until separately acknowledged. Transient reads retain failed attempts and are bounded to two retries; replans are bounded to two. There is no automatic startup replay, distributed lease, background job service or automatic financial compensation.

## 11. Planner correctness and oracle results

24 seeded small graphs are independently enumerated as bounded walks, including alternative paths, zero-cost edges and cycles. Dijkstra's reported minimum cost matches enumeration whenever reachable and reports explicit bounded/no-path outcomes otherwise; deterministic repeat paths are checked. Additional existing tests cover equal-cost tie ordering, cheaper excessive-depth paths, missing paths, permissions, invalid negative costs, time/state limits and changed context. Already-satisfied goals return cost zero.

All registered modeled costs are non-negative. Product comparison still yields actual modeled cost **5 from dashboard versus 2 with an intact, current actor-owned cache**. Corrupt cache data cannot skip retrieval. These are abstract operation weights, not user interactions, money or measured latency.

## 12. Independent business-state verification

Read handlers are challenged with deliberately wrong product, stock, payment, report, customer and ticket outcomes. Write handlers are challenged with wrong returned IDs, amounts, assignee, ticket code and versions. Transactional verification detects these errors and rolls back. A separate postcommit corruption case changes a ticket artifact while preserving its checksum; fresh database verification detects disagreement, marks partial and retains the genuine committed assignment without repeating it.

Original independent November totals/date-boundary, CSV and available-stock oracles remain. Direct read-only queries record actual before/after capture, payment version/status, refund rows/total/balance and ticket assignee/version in the exported integrity evidence. Unrelated writes are checked in wrong-result/rollback cases. Handler success is never itself the business oracle.

## 13. Frontend acknowledgment validation

Acknowledgment requires observed result artifact, loaded destination, matching route/filters and actual selected entities. New tests cover delayed selection/rendering, failed acknowledgment, unmount before response and safe text rendering; original delayed/wrong-filter assertions remain. A response from an old workflow/revision or unmounted view cannot replace the active workflow. Duplicate server acknowledgment creates only one ui.ack audit.

A real browser aborts acknowledgment after a persisted assignment, observes business verified/presentation pending, reloads, reopens history and restores only presentation. No write is repeated for UI recovery. The final browser scenario requests TKT-004→Support Agent A and checks the detail endpoint's assignee/version 2 before presentation recovery. Unverified persisted output is labeled Recorded output rather than full verified business success.

## 14. Report and artifact security

Verified current owner/role/resource authorization on artifact view/download, strict date bounds, aggregate-only values, exact totals and safe CSV formatting. Corrupt JSON checksum and altered CSV bytes are rejected. Workflow views now also validate checksums, closing the alternate read path. Downloads use server-generated UUID filenames and attachment/content-type protections; clients cannot supply filesystem paths. Production bundles use same-origin API/download URLs.

No private customer export, real payment integration or fabricated PDF/Excel success exists.

## 15. Trust and Reliability panel evidence

The compact Studio panel shows available evidence for authentication, policy, validation, exact confirmation, idempotency, commits, business verification, presentation, recovery and audit. It derives statuses from persisted step evidence, approvals and authoritative execution state. Planned/legacy records show Pending, Not applicable or Evidence unavailable; there is no arbitrary security score.

Tests verify that planned workflows do not inherit Verified labels from feature presence. Browser captures show pending presentation, acknowledged assignment, a genuine failed/retried export and a denied operation. Authentication evidence means authentication at recorded dispatch, not certification of future authorization.

## 16. Configuration and dependency audit

Production requires HTTPS origin, Secure cookies, strong configured secret, exact origin syntax and absolute persistent SQLite path. Trusted Host, HSTS/CSP/frame headers and disabled docs are tested. SERVE_FRONTEND optionally serves the built SPA at the same origin; .env.production.example documents a separate deployment path and TLS reverse-proxy assumptions. Native Windows development remains functional; no Docker dependency or public deployment was added.

npm 11.13.0 audit reported zero advisories across 170 dependency graph entries. pip-audit 2.10.1 initially reported 11 entries/six distinct advisory IDs in Starlette and pydantic-settings. Security updates pin FastAPI 0.136.3, Starlette 1.3.1 and pydantic-settings 2.14.2; no other application package changed. The final audit covers all 33 pinned Python packages and reports no known vulnerabilities; pip check passes. The separate ignored audit-tool environment is not in the app lock. Public advisory data is a snapshot; pins remain hashless. See SECURITY_VALIDATION.md and dependency-audit JSON for exact findings and primary-source links.

## 17. Performance and resource observations

Verified page size ≤100, bounded commands/date ranges/body/query sizes, planner states/depth/time budget, finite steps and bounded retry/replan counts. Four simultaneous scoped read requests return bounded, authorized rows; protected concurrent writes preserve invariants. Current seed scale remains small and no speculative architecture optimization was introduced.

Full regression timings include test fixture overhead and are not product latency benchmarks. Some history/detail paths perform bounded per-row queries, and full-name product resolution scans the active catalog; large production-scale performance is unverified. Formal p95/efficiency evaluation remains Task 05.

## 18. Benchmark readiness

Manual/intent parity uses identical cloned fixtures and shared handlers. The collector counts completed edits, selections, labeled clicks, submissions and explicit decisions without raw values/keystrokes; password events are explicitly excluded even in instrumented forms. Finish freezes results, retains failed/denied outcomes and prevents duplicate end markers. Submit-button clicks are represented once by submission. System timings and human confirmation wait are separate records; confirmation wait includes network/application overhead and is not pure human think time.

Recognized demo-reset guards and reproducible fixtures remain tested. Practice outcomes are operator-declared. No frozen held-out corpus was inspected/tuned and no formal controlled benchmark was run; freezing a separate evaluation dataset and performing the approved counterbalanced protocol belongs to Task 05.

## 19. Exact backend, frontend and browser test results

| Command / location | Actual final result |
| --- | --- |
| Root: `$env:PYTHONPATH=(Resolve-Path backend).Path; backend/.venv/Scripts/python.exe -m pytest backend/tests -q --basetemp=.tmp/task04-verified --tb=short -o junit_family=xunit1 --junitxml=.tmp/task04-verified-results.xml` | **199 passed, 0 failed, 0 skipped, 91.52s** |
| frontend: `npm test` | **22 passed / nine files, 0 failed, 0 skipped, 9.10s** |
| frontend: `npm run smoke` | **10 passed, 0 failed, 0 skipped, 1.9m**, no retries |
| frontend: `npm run build` | TypeScript `tsc --noEmit` passed; Vite build passed, 6.83s; JS 301.67kB / 92.50kB gzip |
| Root: `backend/.venv/Scripts/python.exe -m alembic -c backend/alembic.ini check` | No new upgrade operations; remains 0002_engine |
| Root: `.\scripts\seed.ps1 -ValidateOnly` | Counts/hash/integrity passed |
| Root: `backend/.venv/Scripts/python.exe -m pip check` | No broken requirements |
| Root: `backend/.venv/Scripts/python.exe -m pytest backend/tests/test_hardening.py -q --basetemp=.tmp/task04-evidence --tb=short -o junit_family=xunit1 --junitxml=.tmp/task04-integrity-results.xml` | 70 passed, 0 failed/skipped, 39.56s; richer before/after evidence |
| frontend: `npm run smoke -- e2e/reliability.spec.ts` | Two passed, 0 failed/skipped, 28.9s; final genuine captures and exact assignee/version assertion |
| Root: `backend/.venv/Scripts/python.exe backend/tests/export_security_evidence.py` | Validated/exported 199 full-suite outcomes, 70 integrity cases and scans |
| Root: `backend/.venv/Scripts/python.exe scripts/audit_secrets.py` | Git-tracked/new files and built bundle passed pattern and actual server-secret checks; no values printed |
| Root: `.\scripts\backend.ps1`, `.\scripts\frontend.ps1` | Native startup passed; `/health`, `/ready`, frontend all HTTP 200; left running locally |

Two upstream test-only deprecation warnings remain (Starlette HTTPX/TestClient and AnyIO BlockingPortal). No failures are hidden/skipped. Final evidence capture reruns the 70 hardening cases with richer before/after properties and the two reliability browser cases; these are repeated checks, not extra tests added to the total. All 127 baseline tests are preserved; 95 backend, seven React and two browser cases were added, total **231**.

## 20. Owner database preservation evidence

Read-only validation before/after matches: four roles, seven users, 120 customers, 60 products, 60 inventory rows, 600 orders, 1,200 items, 700 payment attempts, 100 tickets and three historical simulated refunds. Integrity passed; hash remains:

`129eaeab0a65a416d9cd6b621d1ddd441ad6c57c9e44cc3b04bf092abbefbcd4`

No migration or owner-data reset occurred. Owner secrets/passwords remain unchanged and ignored. All write/fault/restart/concurrency cases target isolated recognized fixtures.

## 21. Genuine screenshot and evidence index

Actual Edge/Playwright captures, 1440×1050 viewport/full-page, isolated synthetic data, visually inspected:

| Evidence | Meaning |
| --- | --- |
| [Pending presentation](screenshots/task04/01-presentation-pending.png) | Committed/verified business result with blocked browser acknowledgment |
| [Verified Trust panel](screenshots/task04/02-trust-verified.png) | Restored presentation after reload without a repeated write |
| [Recovered export](screenshots/task04/03-recovered-export.png) | Actual failed attempt, bounded retry and verified artifact |
| [Denied operation](screenshots/task04/04-denied-operation.png) | Explicit denial without fabricated verified security checks |
| [Integrity evidence](evidence/task04-integrity.json) | Actual JUnit outcomes, independent before/after state, planner cases and owner validation |
| [Dependency audit](evidence/task04-dependency-audit.json) | Initial findings, fixed package pins and successful final scans |

`backend/tests/export_security_evidence.py` reproducibly exports sanitized observations from the documented JUnit/scan outputs. No generated mockups or exposed credentials. Historical Task 01–03 evidence is preserved rather than replaced with Task 04 captures.

## 22. Known vulnerabilities, limitations and release blockers

No known high-impact defect remains in the exercised local scope and final advisory snapshot. This is not a claim of comprehensive absence of vulnerabilities. Release limitations: single-node SQLite/write serialization; process-local throttling; cooperative deadlines; no worker lease/distributed recovery; explicit resume after interruption; owner-only non-tamper-proof audit; some pre-dispatch rejection auditing incomplete; hashless package pins; CSP permits inline styles for existing chart sizing; incomplete screen-reader/contrast/native zoom certification; no deployed TLS/proxy/load validation; no formal performance/held-out benchmark.

Public/enterprise release requires a separate deployment/accessibility/security review. Formal benchmark/submission deliverables are not claimed complete. No unresolved critical release blocker was observed for the local simulated demo.

## 23. Files changed

Focused source changes in backend actions/handlers, workflow API, settings/request middleware, audit model guards, dispatcher and cache state; three Python dependency pins; frontend API origin handling, shell/report links, effect/selection adapter, Trust panel and collector exclusions. Added backend hardening/oracle/evidence-export tests and frontend presentation/Trust/collector/browser tests. Added production example, four genuine screenshots, two evidence JSONs and required matrices/validation/report; updated README, disclosure and dependency inventory. No database schema, business seed, frozen corpus or unrelated project source changed. Exact list is in the local implementation commit.

## 24. Git checkpoint and working tree status

Based on `e98ed24`. Implementation checkpoint **`dc21a4a`**, `fix: harden Task 04 approval integrity and workflow reliability`, contains 41 changed/new files, core fixes, tests, docs and genuine evidence. The working tree was clean after that commit and Git metadata refresh. The final verification checkpoint records this identifier, exact evidence commands and the reproducible local secret-audit utility. Ignored runtime config/data, environments, package caches, build/test outputs and temporary fixture databases are excluded. No remote push, public deploy or submission occurred.

## 25. Recommendation for Task 05

Ready for PM review of Task 04. After explicit authorization, freeze the separate held-out dataset, run the approved controlled manual/intent evaluation on cloned starting states, retain all failures/denials and report actual timing/interaction/oracle results with their limits. Preserve the new safety fixtures and avoid tuning on evaluation data. Task 05 is not started automatically.
