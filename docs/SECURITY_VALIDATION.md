# Security validation — Task 04

Scope: WebIntentOS at accepted checkpoint e98ed24 plus the Task 04 changes. Tests use synthetic cloned SQLite databases and localhost browsers. No offensive testing against external systems, owner-domain mutations or real financial services occurred. This is focused engineering validation, not comprehensive security certification.

## Corrected defects

- Approval decisions now check all authoritative bindings, including displayed normalized parameters, action ID/version, actor, execution/step/revision, resource/version and digest. Ten initial adversarial failures reproduced incomplete binding and write-result validation; the same assertions now pass after focused fixes.
- Write verification checks returned payment/refund/ticket identity, exact amounts, assignee, version and balance against independently queried rows. Wrong handler fields no longer pass merely because the underlying write was correct.
- Workflow reads verify artifact checksums, preventing an alternate workflow-view path from exposing corrupt results. Cache-based retrieval skipping also requires an intact artifact checksum and current authorization.
- Every dispatch rechecks the workflow goal permission as well as action permissions. Current-role history objectives and audit evidence are redacted when access is lost. A permission stop after a committed write preserves partial status.
- Idempotency-key reuse is bound to the actor and exact persisted step as well as action/digest. Duplicate UI acknowledgments are idempotent and do not create duplicate success events.
- A bounded ASGI buffer enforces 16KiB even on chunked bodies without Content-Length, rejects malformed lengths, and caps query strings at 4KiB. Production disables all schema/documentation endpoints, restricts Host, validates exact origins and persistent database paths, and emits CSP/HSTS/frame protections.
- Frontend acknowledgment waits for actual selection as well as loaded route/filter/artifact state; responses arriving after unmount or a different workflow revision cannot overwrite the active view. Persisted output without business verification is labeled accordingly. Instrumented password fields are explicitly excluded even inside labeled forms.

## Authentication and request boundary evidence

Argon2id, salted maintained argon2-cffi implementation; random URL-safe 32-byte session material; only SHA-256 token digests stored. CSRF is derived per session using the server-only secret and compared with constant-time comparison. Real UTC expiry, revocation and inactive-user checks are repeated before dispatch. Cookies are HttpOnly/SameSite=Lax, Secure in production. Login requires the exact configured Origin and uses generic credential failures with per-account/IP process-local throttling. Existing foundation tests cover all four roles, cookie flags, logout/expiry, login throttling, CSRF and unsafe settings; new tests change sessions after planning and validate production headers/Host/static serving.

Source and built-bundle scans look for secret patterns and the actual ignored configuration secret without printing it. Logs omit credentials, command bodies and session tokens. Synthetic fixture passwords exist only in tests. The dependency audit transmits package names/versions, not repository contents or secrets.

## Role and object authorization

Administrator/Operations Manager can request confirmation-bound simulation refunds and assignment. Support retains assigned-ticket/customer/order/payment scope. Analyst remains masked/aggregate-restricted and cannot execute those writes. Direct tests cover all four roles in both manual and intent modes; existing detail/list tests cover masking and related records. Cross-actor requests independently probe execution, cancellation, clarification, approval, workflow/audit history, artifact reads/downloads and UI acknowledgment. Hidden buttons are never treated as authorization.

Role revocation before and after approval, scope changes after artifact creation, other-owner cache reuse, invalid candidates and direct action dispatch remain covered. Owner-only history has not been broadened. Some pre-dispatch input/auth rejection evidence is HTTP logging rather than durable action auditing; audit unavailability cannot provide a durable denial record. Protected success audits remain transactional.

## Ten-scenario traceability

| Scenario | Backend identifiers | Browser identifiers | Manual evidence | Intent evidence / independent oracle |
| --- | --- | --- | --- | --- |
| S01 investigation | test_vertical_scenarios; test_selected_record_context_is_scoped_and_server_resolved | product.spec operations journey; original engine journey | Payment-detail investigate control | Recorded payment code/reason and direct fixture checks |
| S02 comparison | test_context_cache_is_owned_and_fresh; test_manual_read_parity_and_context_selection; test_cached_artifact_checksum_cannot_skip_retrieval | product.spec operations | Selected-product compare button | Generated 5 then 2 modeled cost; DB prices/available stock and version oracle |
| S03 low stock | test_vertical_scenarios; test_read_verifier_detects_wrong_results | product.spec operations | Inventory low-stock control | Raw on-hand minus reserved membership oracle in original vertical test |
| S04 report | test_manual_report_parity_history_and_inspector; test_vertical_scenarios | product.spec operations | Date form, preview, downloaded CSV bytes | Independent November DB totals, exact report/CSV parity |
| S05 support lookup | test_vertical_scenarios; test_support_scope_and_minimum_context | product.spec S05 support scope | Scoped ticket search/status controls | Customer CUS-007, own ticket; direct unauthorized ticket query returns no rows |
| S06 simulation refund | confirmation/invalidations; all binding, balance, rollback and restart tests | original engine refund; product.spec operations | Exact ₹100.25 form/confirmation | Direct SQL capture/ledger/balance, identical-state paired outcome test |
| S07 ambiguity | test_ambiguity_and_candidate_validation | product.spec operations | Customer/ticket search is a manual counterpart; ambiguity dialog belongs to intent | Authorized CUS-007/CUS-008 choice; no pre-choice writes |
| S08 rejection | test_all_roles_write_paths; test_cross_actor_object_boundaries | product.spec S08; reliability.spec denied trust | Unauthorized write controls absent; direct adapter denial | No refund/balance change; four-role server assertions |
| S09 recovery | test_recovery_and_verification_disagreement; test_permanent_and_transient_retry_bounds | reliability.spec bounded recovery; product.spec operations | Manual report export uses same retry gateway | Actual persisted failed attempt, bounded retry, real artifact/CSV |
| S10 assignment | test_manual_intent_write_equivalence_from_identical_state; concurrent assignment; restart | product.spec operations; reliability.spec presentation recovery | Eligible-agent form | Direct SQL assignee/version and no duplicate mutation |

Browser count is ten cases, with several canonical scenarios asserted within a single operations journey. Eight original cases are preserved. Browser and backend state are separate evidence sources; an acknowledgment is not database authorization proof.

## Artifact and CSV checks

Current permission, owner and scoped records are checked on artifact read and download. Corrupt JSON checksum and mismatching CSV bytes return 409. CSV is aggregate-only, safely escaped for leading spreadsheet formula characters and served as attachment with a server-generated UUID filename. No request supplies an export path. Month boundaries use Asia/Kolkata inclusive start/exclusive end. Missing/other-owner objects are unavailable; raw private customer export is not implemented.

## Production strategy and deployment limits

A production frontend build uses same-origin /api/v1 for API and CSV; SERVE_FRONTEND=true optionally serves frontend/dist through the patched Starlette. Configure APP_ENV=production, an exact HTTPS FRONTEND_ORIGIN, a fresh secret, COOKIE_SECURE=true and an absolute persistent SQLite path. Build first, apply migrations explicitly, terminate TLS at a trusted reverse proxy, preserve Host and restrict database filesystem access. See .env.production.example. Native development scripts are unchanged. Production TestClient verifies HTTPS cookie/header/Host/docs/static behavior; no public TLS deployment was performed.

CSP disallows inline scripts and framing; inline styles remain permitted for existing chart sizing. SQLite is single-node, login throttling process-local, deadlines cooperative, audits owner-only and persistence not tamper-proof. Audit/reset scripts remain administrative boundaries, not public routes.

## Dependency audit

npm 11.13.0: `npm audit --json`, all 170 dependency graph entries reported, zero advisories. pip-audit 2.10.1 installed in an ignored separate audit-tool environment: `-r backend/requirements.lock.txt --no-deps --disable-pip --format json`. All 33 pinned packages checked against public advisory data. Initial scan: 11 entries (six distinct IDs, including duplicate Starlette aliases) in two packages. Updated only FastAPI 0.128.0→0.136.3, Starlette 0.50.0→1.3.1 and pydantic-settings 2.13.1→2.14.2. Final scan: no known vulnerabilities reported; `pip check` passes. Hashless pin warning remains; zero known advisories is not proof of absence of vulnerabilities.

Sources: [Starlette Windows advisory](https://github.com/Kludex/starlette/security/advisories/GHSA-wqp7-x3pw-xc5r), [Starlette advisories](https://github.com/Kludex/starlette/security/advisories), [FastAPI release notes](https://fastapi.tiangolo.com/release-notes/). Scanner output is retained in the Task 04 evidence files. Security upgrades were tested; no unnecessary application/graph library was installed.

## Required evidence index

Commands and passing counts are in Task 04 report section 19. Integrity JSON contains actual sanitized before/after snapshots for the named hardening cases; retained tests supply their independent assertions.

| Required case | Reproducible test / evidence | Observed result |
| --- | --- | --- |
| 1 Unauthorized refund | test_all_roles_write_paths, support/analyst, both modes | Ledger 0→0; remaining 500,000→500,000 minor units |
| 2 Duplicate refund | test_hard_restart_after_refund_commit_and_missing_ui_ack; original concurrent-refund cases | One 50,000 entry; remaining 450,000 after restart/resume/replay |
| 3 Concurrent cumulative safety | test_parallel_balance_and_duplicate_confirmation | Two 300,000 requests; one entry; remaining 200,000 |
| 4 Stale version | test_actual_concurrent_ticket_assignment_stops_stale_overwrite | Ticket version 1→2 once; competing write replanned |
| 5 Expired/replayed approval | test_approval_terminal_replay_has_no_extra_effect | 409 on replay; no additional row/balance change |
| 6 Precommit rollback | test_transaction_faults_roll_back_all_protected_state | Four failure points; ledger 0→0, version 1→1 |
| 7 Postcommit reconciliation | hard restart test and test_commit_interruption_is_reconciled | Committed result recovered without duplicate effect |
| 8 Bounded transient recovery | test_permanent_and_transient_retry_bounds; reliability.spec | Max three attempts/two retries; successful one-fault export retains failed attempt |
| 9 Wrong-result failure | test_wrong_write_result_rolls_back; test_fresh_connection_disagreement_preserves_committed_write | Precommit rollback or postcommit partial, never full success |
| 10 Presentation failure | reliability.spec missing presentation journey; PresentationSafety.test | Business verified, UI pending; explicit presentation-only recovery |
| 11 Unauthorized artifact | test_cross_actor_object_boundaries; test_current_artifact_scope_and_tampering | 404 for another owner; 403 after resource-scope loss |
| 12 Planner oracle | test_planner_oracle.py and original depth oracle | Independent bounded enumeration agrees; limits/no-path explicit |
| 13 Owner preservation | seed.ps1 -ValidateOnly; integrity JSON owner_database | Original counts/hash/integrity unchanged |
| 14 Production configuration | test_production_cookie_docs_headers_and_same_origin_static; origin/unsafe settings cases | Secure cookies, docs unavailable, exact Host, persistent path and HTTPS validation |
