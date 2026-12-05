# Requirements and traceability

Status: finalized Task 00 baseline for review, not implemented. All requirements below are P0 unless labeled otherwise. Tests named here are future tests, not existing files or passing results. Scenario IDs refer to [demo specifications](DEMO_SCENARIOS.md).

## Functional requirements

| ID | Requirement and acceptance criterion | Component | Future verification |
| --- | --- | --- | --- |
| FR-01 | Parse supported natural-language objectives into a typed intent; unsupported requests yield an explicit explanation, never a guessed write. | Interpreter | T-01 held-out intent corpus; S01–S10 |
| FR-02 | Resolve entity IDs, ranges, dates and constraints; multiple matches or missing required values pause for a user choice without side effects. | Resolver | T-02 ambiguous/missing entities; S07 |
| FR-03 | Read server business state and validated client route/filter context; stale snapshots cause revalidation. | State registry | T-03 version change during planning |
| FR-04 | Generate a sequence from registered transitions, rather than scenario-to-workflow lookup tables. | Planner | T-04 unseen combinations and changed start states |
| FR-05 | Find minimum modeled cost using non-negative weights; return bounded-search failure explicitly. | Planner | T-05 compare small graphs with exhaustive oracle; S02 |
| FR-06 | Every executable action has strict input/output schemas, policy, predicates, effects, costs and recovery metadata. | Registry | T-06 registry completeness and unknown action rejection |
| FR-07 | Execute permitted registered backend handlers to produce real simulated-domain writes or result artifacts. | Executor | T-07 database diff; S06, S10 |
| FR-08 | Apply allowlisted route/filter/selection effects to the frontend; acknowledge rendered result and show business/UI status separately. | UI adapter | T-08 Playwright route/state evidence |
| FR-09 | Check preconditions immediately before execution and postconditions against fresh state after execution. | Verifier | T-09 stale data and wrong-result injection |
| FR-10 | Classify failures, bound retries and replan or stop safely; never report partial work as total success. | Recovery | T-10 transient/permanent/crash cases; S09 |
| FR-11 | Clarifications preserve the original request, chosen entities and actor; replan after the answer. | Intent API | T-11 resume with answer; S07 |
| FR-12 | Sensitive writes require actor-bound, expiring, one-use approval of exact parameters and state version. | Confirmation gateway | T-12 altered/replayed/expired approvals; S06 |
| FR-13 | Persist executions, attempts, approvals and decisions; history survives application restart. | Audit center | T-13 restart/history check |
| FR-14 | Show planned/running/verified/failed steps in a graph and equivalent text list, with cost and timing. | Execution UI | T-14 graph/list consistency |
| FR-15 | Provide conventional pages and controls for each supported scenario, backed by the same action dispatcher. | SPA/business modules | T-15 paired manual/intent outcomes |
| FR-16 | Provide analytics, order/payment investigation, product comparison, stock alerts, customer/ticket search and report export. | Business services | T-16 S01–S05 |
| FR-17 | Offline mode supports all ten canonical scenarios plus paraphrases; optional LLM output remains schema-constrained. | Interpreter adapters | T-17 offline network-disabled run |

## Security, integrity, accessibility and non-functional requirements

| ID | Requirement and acceptance criterion | Future verification |
| --- | --- | --- |
| SEC-01 | Authenticate all business endpoints; hash passwords with Argon2id; expired/revoked sessions fail. | T-18 session and hash checks |
| SEC-02 | Enforce role and resource scope on every read/write/approval/download; planner pruning never substitutes for execution authorization. | T-19 role/action matrix, direct API and IDOR; S08 |
| SEC-03 | Model output and stored text cannot supply executable SQL, scripts, shell commands, handler names or arbitrary URLs. | T-20 injection/unknown-field/URL attacks |
| SEC-04 | Validate parameters server-side; constrain ranges and export fields; no secrets in logs or client bundles. | T-21 boundary and redaction checks |
| SEC-05 | Enforce CSRF protection for cookie-authenticated writes, exact-origin CORS, secure production cookies and login throttling. | T-22 cross-origin/CSRF/login-limit tests |
| SEC-06 | Never connect a real payment service; refund endpoints write only the local simulation ledger. | T-23 network isolation/configuration check |
| DI-01 | Money uses integer minor units and explicit currency; refund total never exceeds captured amount; no negative available stock. | T-24 transactional invariants/concurrent refund |
| DI-02 | Mutations use transactionally persisted idempotency keys bound to actor, action and request digest. Same request returns its result; changed payload conflicts. | T-25 duplicate/restart/concurrent dispatch |
| DI-03 | Domain writes, step completion and audit success commit atomically; rejected attempts also produce durable audit records before a response. | T-26 forced rollback/audit outage |
| DI-04 | Foreign keys, uniqueness, status checks and optimistic versions prevent orphan rows and lost updates. | T-27 migration and stale-version conflict |
| DI-05 | Fixed seed, clock and fixture version produce identical business records; reset refuses a non-demo database. | T-28 seed reproducibility and reset guard |
| A11Y-01 | All scenario flows work with keyboard, visible focus, labeled controls, focus-managed dialogs and no keyboard traps. | T-29 manual keyboard walkthrough |
| A11Y-02 | Use WCAG 2.2 AA contrast targets; statuses have text/icons; workflow updates use appropriate live regions and graph has text alternative. | T-30 automated audit plus screen-reader sampling |
| A11Y-03 | At 200% zoom and 360px viewport, primary controls and content remain operable; respect reduced motion. | T-31 responsive/zoom checks |
| NFR-01 | Local core workflows run without external network access after dependency setup. | T-32 network-disabled ten-scenario run |
| NFR-02 | Modular monolith exposes versioned contracts and migrations; no business logic duplicated in UI handlers. | T-33 contract/build/migration review |
| NFR-03 | SQLite database and audit history survive restart; interrupted executions reconcile before resume. | T-34 crash after commit and before response |
| NFR-04 | Exports are access-controlled, formula-safe CSV with deterministic filters and recorded totals. | T-35 CSV injection and total reconciliation |
| PERF-01 | Proposed target: offline planning p95 <=500ms for <=5,000 expanded states/12 steps, with explicit timeout. | T-36 reproducible planner benchmark |
| PERF-02 | Proposed target: local offline read scenario p95 <=2s excluding human wait; report size/seed/hardware. | T-37 end-to-end timings |
| PERF-03 | Proposed target: paginated list API p95 <=300ms at seed scale; list page size <=100. | T-38 API benchmark |
| EV-01 | Record manual/intent interaction counts, raw timings, oracle outcomes, denials, recovery and audit coverage without fabricated results. | T-39 paired benchmark protocol |
| HC-01 | Original individual work with significant AI/third-party provenance disclosed. | T-40 disclosure and license review |
| HC-02 | Produce accessible source link, presentation and <=5-minute video in the official format by published date; owner verifies exact cutoff. | T-41 submission checklist/link access |
| HC-03 | Stop at task review gates; no Task 01 implementation without authorization. | T-42 repository scope review |

Accessibility criteria are selected implementation targets from [WCAG 2.2](https://www.w3.org/TR/WCAG22/); passing samples alone will not certify full conformance. Performance values are proposals, not measurements.

## Official challenge coverage

Source: [SNH-WD-05](https://snh.hiringspectov.com/tracks/web-dev/), challenge and expected-output sections. The two lists overlap; each obligation below maps to requirements and future tests.

| Official obligation (paraphrased) | Requirements | Components / tests |
| --- | --- | --- |
| Goal-driven minimum valid workflow | FR-03–05 | Registry/planner; T-03–05 |
| Actual app-state changes beyond conversation | FR-07–08, FR-15 | Dispatcher/UI adapter; T-07–08, T-15 |
| Intent understanding/interpretation | FR-01–02 | Interpreter/resolver; T-01–02 |
| Executable action translation | FR-06–07 | Registry/executor; T-06–07 |
| Workflow construction/generation | FR-04–05 | Planner; T-04–05 |
| Permission validation | SEC-02 | Policy service; T-19 |
| Permitted app/API execution | FR-07, SEC-02 | Dispatcher; T-07, T-19 |
| Failure detection/handling | FR-09–10 | Verifier/recovery; T-09–10 |
| Recovery or clarification | FR-10–11 | Recovery/resolver; T-10–11 |
| Auditable trail/action history | FR-13, DI-03 | Audit subsystem; T-13, T-26 |
| State verification | FR-09 | Verifier; T-09 |

All 15 user-mandated capabilities are covered: interpretation FR-01; extraction FR-02; awareness FR-03; generation FR-04; optimization FR-05; authorization SEC-02; execution FR-07; frontend effects FR-08; predicates FR-09; recovery FR-10; clarification FR-11; confirmation FR-12; history FR-13; visualization FR-14; comparison FR-15/EV-01. Broader official rule/submission obligations are tracked separately in [compliance](HACKATHON_COMPLIANCE.md).
