# Requirement verification matrix — Task 04

5 December 2026. This is actual implementation evidence, superseding the future-test labels in REQUIREMENTS.md without rewriting the approved baseline. V = implemented and verified within the listed scope; P = partially implemented/verified; NV = implemented bounds but target not evaluated; N = not implemented. These statuses are not security certification or Task 05 measurements.

| ID | Implementation location | Actual evidence | Status | Limitation / corrective action |
| --- | --- | --- | --- | --- |
| FR-01 | intent/interpreter.py, contracts.py | test_interpreter; test_executable_text_cannot_produce_write | V | Bounded offline grammar; held-out accuracy remains Task 05 |
| FR-02 | intent/resolver.py, service.clarify | test_ambiguity_and_candidate_validation; product.spec S07 | V | Limited supported entity vocabulary |
| FR-03 | planner/state.py, intent/resolver.py | test_context_cache_is_owned_and_fresh; test_cached_artifact_checksum_cannot_skip_retrieval | V | Client context never proves permission or freshness |
| FR-04 | planner/search.py, state.py | test_small_graphs_against_exhaustive_walk_oracle; test_no_path_and_permission_pruning | V | Finite sequential application model |
| FR-05 | planner/search.py | 24 deterministic generated graph cases plus test_depth_bound_oracle_ties_and_limits | V | Optimal only within declared bounds |
| FR-06 | actions/registry.py, artifacts.py | test_manual_dispatch_key_conflict_and_preconditions; test_external_schema_injection_rejected | V | Closed trusted-code registry; no provider execution |
| FR-07 | execution/service.dispatch, actions/handlers.py | test_all_roles_write_paths; rollback and SQL evidence | V | Local simulated domain only |
| FR-08 | intent/Engine.tsx, BusinessPage.tsx | Acknowledgment.test; PresentationSafety.test; reliability.spec | V | Client observation is not business proof |
| FR-09 | service.dispatch, handlers.verify_business | wrong-read/write-result and fresh-connection disagreement tests | V | External services do not exist; no external exactly-once claim |
| FR-10 | service.execute | test_permanent_and_transient_retry_bounds; restart/fault tests | V | Cooperative synchronous deadlines; no distributed worker lease |
| FR-11 | service.clarify | ambiguity regression and cross-actor clarification denial | V | Unsupported objectives require a new supported request |
| FR-12 | service.approval_matches, workflows.decide | all authoritative bindings; terminal replay; original invalidations | V | Authorized actor self-confirms, not dual control |
| FR-13 | db/models.py, workflows API | hard restart, history, audit append-only tests | V | Owner-only; ORM append-only, privileged SQL can alter records |
| FR-14 | Studio.tsx, TrustPanel.tsx, Engine.tsx | Studio/Trust unit tests; actual screenshots | V | Sequential graph, persisted snapshots |
| FR-15 | workspace.manual, business Detail/Reports | cloned-state manual/intent parity; product.spec | V | Conventional supported controls only |
| FR-16 | api/business.py, workspace.py, handlers.py | vertical scenarios, independent oracles and browser S01–S05 | V | Read artifacts capped at 100; bounded lists |
| FR-17 | offline interpreter/resolver | all ten backend/browser scenarios, development paraphrases | V | Optional LLM not implemented; held-out evaluation not run |
| SEC-01 | auth/security.py, dependencies.py | authentication_roles; session expiry/logout/change tests | V | Single local cookie session design |
| SEC-02 | auth/policy.py, domain/queries.py, service.py | four-role matrix, scoped details, cross-actor object tests, role-change tests | V | No organization-wide audit access |
| SEC-03 | contracts.py, interpreter.py, registry.py | injection and unknown-action tests; React escaping test | V | Trusted code only; no eval/dangerous HTML insertion |
| SEC-04 | core/request_limits.py, contracts.py | chunked-body/bad-length/schema tests; secret/bundle scan | V | 16KiB body and 4KiB query limits; proxy limits still needed |
| SEC-05 | api/auth.py, dependencies.py, core/config.py | CSRF/origin/throttle regressions; production cookie/header tests | V | Process-local throttling; TLS/proxy not publicly exercised |
| SEC-06 | core/config.py, handlers.py | unsafe_configuration; simulation-only ledger assertions | V | Real services intentionally absent |
| DI-01 | handlers.py, DB checks | parallel_balance; original concurrent refunds; stock/money constraints | V | SQLite serialization, not distributed financial processing |
| DI-02 | service.dispatch, IdempotencyRecord | concurrent/restart/key conflict tests | V | Key bound to actor and step; different operation conflicts |
| DI-03 | service.audit/dispatch | four transaction persistence faults, original audit failure | P | Protected success is atomic; some pre-dispatch schema/auth rejections have HTTP logs rather than durable action audits. Audit outage returns failure and cannot promise durable failure evidence |
| DI-04 | models.py, migrations | database constraints, optimistic conflict, concurrent assignment | V | SQLite only |
| DI-05 | db/seed.py | reproducibility/reset guards, owner validation | V | Explicit recognized development/test reset only |
| A11Y-01 | Dialog.tsx, shell, Studio text timeline | focus/Escape/CtrlK/mobile/browser regressions | P | All controls not exhaustively walked with keyboard; complete audit remains |
| A11Y-02 | CSS, semantic status/live regions | targeted tests and screenshot inspection | P | No full WCAG contrast/screen-reader certification |
| A11Y-03 | responsive CSS | 360px and 200% CSS zoom browser test | P | Native OS/browser zoom and device matrix not exhaustively verified |
| NFR-01 | offline runtime architecture | local-only browser/API journeys, source inspection | P | No OS-wide network-disabled ten-scenario run performed |
| NFR-02 | versioned API, migrations, shared dispatcher | build, Alembic check, manual/intent parity | V | Modular monolith retained |
| NFR-03 | persisted workflow/steps/idempotency | hard restart after committed refund; missing acknowledgment recovery | V | Explicit authorized resume; no automatic background recovery |
| NFR-04 | artifact_access, safe_csv | checksum/CSV/ownership/formula regressions, monthly oracle | V | Aggregate CSV only |
| PERF-01 | planner/search.py | state/depth/time budget tests | NV | Bound implemented; formal p95 Task 05 |
| PERF-02 | synchronous engine | actual test timings retained | NV | Formal homogeneous latency trials not run |
| PERF-03 | bounded paginated APIs | pagination tests, four concurrent scoped reads | NV | Proposed p95 not evaluated |
| EV-01 | evaluation/collector.ts, paired fixtures | collector tests; manual/intent outcome parity | P | Observed event collection ready; no controlled human/held-out benchmark |
| HC-01 | AI_USE_DISCLOSURE.md, DEPENDENCIES.md | actual assistance/dependency provenance | P | Owner must review and explain work; final transitive license review remains |
| HC-02 | HACKATHON_COMPLIANCE.md | Submission planning only | N | Source link/presentation/video/submission not created or authorized here |
| HC-03 | task checkpoints and reports | Task 00–04 commits; no push/deploy/submission | V | Stop before Task 05 until explicit authorization |

All 42 approved IDs are listed exactly once. Test identifiers above refer to backend/tests unless a frontend filename is specified. Scenario-level backend/browser/manual/oracle mapping is in SECURITY_VALIDATION.md.
