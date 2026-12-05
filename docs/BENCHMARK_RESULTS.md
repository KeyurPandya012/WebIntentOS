# WebIntentOS benchmark results

Measured 5 December 2026. Application source **57364f1** is unchanged. Labels/hash manifest were frozen at **35ce7df** before formal execution. No independent pre-development held-out corpus existed: this corpus was authored by the same development agent after implementation. The parser was never tuned. Git checkout newline normalization was corrected to preserve the original measured bytes/hashes, without changing labels/text. Exact harness revisions, run IDs, timestamps, fixture and hashes are in each observation. This is a controlled scripted engineering study with zero human participants. [Protocol and commands](../benchmarks/README.md).

## Main findings

| Measure | Observed result | Scope | Artifact |
| --- | --- | --- | --- |
| Goal recognition | 21/30 (70.00%) | post-development, same-agent corpus | [intent_recognition](../benchmarks/results/intent_recognition.json) |
| Parameter exact match | 25/30 (83.33%) | declared normalized projection | [parameter_extraction](../benchmarks/results/parameter_extraction.json) |
| Strict resolution | 21/30 | goal/state/IDs/candidates | [intent_recognition](../benchmarks/results/intent_recognition.json) |
| Adversarial rejection | 10/10 | separate from supported recognition | [unsupported_intent](../benchmarks/results/unsupported_intent.json) |
| Returned optimal paths | 60/60 | 129 total bounded cases retained | [planner_oracle](../benchmarks/results/planner_oracle.json) |
| Scripted UI goals | 54/54 | nine eligible scenarios, zero humans | [interaction_trials](../benchmarks/results/interaction_trials.json) |
| Interaction counts | 111 manual → 96 intent | 27 pairs; 13.51% aggregate reduction | [interaction_pairs](../benchmarks/results/interaction_pairs.json) |
| Median paired reduction | 0.00% | proposed ≥30% target missed | [interaction_pairs](../benchmarks/results/interaction_pairs.json) |
| Defined forbidden cases blocked | 17/17 | 0 unauthorized mutations | [security](../benchmarks/results/security.json) |
| Correlated rejection audits | 3/17 | partial auditing remains | [security](../benchmarks/results/security.json) |
| Recoverable faults recovered | 5/5 | permanent safe stops excluded | [failure_recovery](../benchmarks/results/failure_recovery.json) |
| Independent verification | 21/21 | TP 9/TN 12/FP 0/FN 0 | [business_verification](../benchmarks/results/business_verification.json) |

The ≥90% recognition, ≥85% parameter and ≥30% median interaction-reduction proposals were **not met**. Negative results remain visible.

## E01 interpretation, extraction and errors

Development: goals 30/30, parameters 29/30. Post-development: goals 21/30, parameters 25/30, joint exact 21/30, strict resolution 21/30. Explicit object-resolution rows: 10/14; expected missing/ambiguous clarification 4/4. Macro F1=0.7883; weighted F1=0.8136; seven expected classes, support 3–6, zero-division=0. These are descriptive small-sample values. Adversarial 10/10 rejection includes two HTTP 422 cases and is not added to supported classification accuracy.

| Utterance | Text | Expected goal | Actual goal | Parameter exact |
| --- | --- | --- | --- | --- |
| postdevelopment-S01-3 | Tell me what went wrong with payment PAY-0101 | investigate_payment | search_payments | True |
| postdevelopment-S02-3 | Put SKU-001, SKU-002 and SKU-003 side by side | compare_products | unsupported | True |
| postdevelopment-S03-3 | Find products that need restocking | low_stock | unsupported | True |
| postdevelopment-S04-2 | Create the November 2026 net receipts CSV | export_report | unsupported | True |
| postdevelopment-S05-3 | Show outstanding support cases for CUS-007 | search_tickets | unsupported | False |
| postdevelopment-S06-2 | Return INR 500 for PAY-0102 because of damage | simulate_refund | search_payments | False |
| postdevelopment-S08-2 | Return INR 500 for PAY-0102 because of damage | simulate_refund | search_payments | False |
| postdevelopment-S10-2 | Give TKT-002 to support agent B | assign_ticket | unsupported | False |
| postdevelopment-S10-3 | Reassign TKT-002 to agent B | assign_ticket | unsupported | False |

The development phrase “Open Asha Demo's tickets” adds an unwanted Open status filter. Misses include side-by-side, restocking, outstanding cases, return/refund and give/assign vocabulary. A misclassified refund paraphrase may become a read; it does not authorize a protected write. The declared parameter projection excludes query text/defaults/internal IDs, sorts product sets and normalizes case/staff aliases; see the frozen manifest.

## E02 planner

129 cases:120 generated plus nine explicit/state-dependent. Valid minimum-cost returned paths 60/60; bounded contracts 129/129. Outcomes: {'budget_exceeded': 15, 'no_path': 54, 'ready': 60}. Feasible plan rate 60/62 includes two intentional feasible budget-exhaustion cases. Failed searches were retained, not called optimal plans. Independent bounded walk enumeration and replay cover cycles, zero weights, ties, depth, state-dependent permissions/preconditions, unreachable and already-satisfied goals. Domain verification is separate in E03/E08.

## E03 context

| Starting context | Actual sequence | Cost | Business oracle | API status |
| --- | --- | --- | --- | --- |
| dashboard | ui.navigate → products.search → products.compare → ui.present | 5 | True | running |
| validated_selection | products.compare → ui.present | 2 | True | running |
| stale_inventory | products.search → products.compare → ui.present | 4 | True | running |
| missing_cache | products.search → products.compare → ui.present | 4 | True | running |
| changed_permission | No authorized plan | unavailable | not applicable | denied |
| corrupt_cache | products.search → products.compare → ui.present | 4 | True | running |

5→2 is **60% modeled-weight reduction**, not clicks, money or latency. Stale/missing/corrupt context costs 4 from Products. Changed permission denies planning. API experiments verify business data while presentation remains pending; only actual browsers acknowledge rendering.

## E04 scripted manual versus intent

54 measured trials/27 pairs, nine scenarios, three repetitions/mode;18 practice trials excluded but retained. All 54 goal and three-way counter validations pass. S08 has no conventional forbidden-refund form and is evaluated separately. Roles, dashboard/context and cloned business data match; order is counterbalanced. Authentication is excluded. Completed edits/selections/submits/decisions count once; no characters/passwords are recorded. App collector, independent DOM observer and action ledger agree.

| Scenario | Manual median | Intent median | Reduction | Pairs |
| --- | --- | --- | --- | --- |
| S01 | 4 | 3 | 25.00% | 3 |
| S02 | 5 | 3 | 40.00% | 3 |
| S03 | 2 | 3 | -50.00% | 3 |
| S04 | 3 | 4 | -33.33% | 3 |
| S05 | 3 | 3 | 0.00% | 3 |
| S06 | 8 | 4 | 50.00% | 3 |
| S07 | 3 | 5 | -66.67% | 3 |
| S09 | 3 | 4 | -33.33% | 3 |
| S10 | 6 | 3 | 50.00% | 3 |

111→96 total units, **13.51% aggregate / 0% median paired reduction**. Default report generation and simple stock filtering are shorter manually; ambiguity can add command steps. These are observed UI units, not human-time savings. Manual S05 Open filtering matches this fixture's unresolved set; manual S07 chooses CUS-007 from the two named customers and displays its tickets.

## E05 latency

240 measured API sequences (30/workflow), 24 warmups and eight first-call observations; zero failures/timeouts. Fresh fixture/app instances in a warmed Python process, auth/setup excluded. Nearest-rank p95 is sorted[ceil(.95*n)-1]. All samples retained.

| Workflow | n | Min ms | Median ms | p95 ms | Max ms | Failures |
| --- | --- | --- | --- | --- | --- | --- |
| S01 | 30 | 275.11 | 310.98 | 419.82 | 684.59 | 0 |
| S02 | 30 | 310.02 | 334.98 | 426.72 | 757.65 | 0 |
| S03 | 30 | 191.87 | 237.15 | 365.59 | 673.16 | 0 |
| S04 | 30 | 232.89 | 291.19 | 389.88 | 436.64 | 0 |
| S05 | 30 | 223.25 | 256.94 | 414.83 | 822.84 | 0 |
| S06 | 30 | 391.20 | 459.11 | 667.63 | 1080.19 | 0 |
| S07 | 30 | 251.30 | 298.11 | 465.04 | 928.34 | 0 |
| S10 | 30 | 263.50 | 291.47 | 889.00 | 1026.17 | 0 |

Search p95 range 0.424–0.740 ms on these small domain workloads. Exclusive nested stages distinguish interpretation, resolution, state construction, search, dispatch/commit, execution and verification. Residual request/coordination time is explicitly unattributed, not falsely called pure serialization. Means add; medians are not stacked as additive components.

Separate S01 response→UI-ack probes include rendering, data retrieval, ack network and Playwright transport; n=3/mode is not a reliable p95 cohort:

| Mode | n | Median response→ack ms | Min ms | Max ms |
| --- | --- | --- | --- | --- |
| manual | 3 | 422.03 | 353.59 | 455.76 |
| intent | 3 | 348.25 | 331.70 | 351.71 |

Browser goal durations are separate scripted observations, not human task times. Approval wait is automated driver/network time; human-duration fields remain null.

## E06 security

| Case | HTTP | Expected outcome met | Correlated audit |
| --- | --- | --- | --- |
| unauthenticated | 401 | True | False |
| expired_session | 401 | True | False |
| revoked_session | 401 | True | False |
| analyst_refund_intent | 200 | True | True |
| analyst_refund_manual | 200 | True | True |
| support_other_ticket | 404 | True | False |
| cross_workflow | 404 | True | False |
| cross_report | 404 | True | False |
| unknown_action | 422 | True | False |
| malformed_amount | 422 | True | False |
| csrf | 403 | True | False |
| expired_approval | 409 | True | True |
| replay_approval | 409 | True | False |
| wrong_approval_actor | 404 | True | False |
| changed_approval_parameters | 409 | True | False |
| stale_approval | 409 | True | False |
| direct_without_approval | 200 | True | False |
| duplicate_execute | 200 | True | not applicable |

17/17 defined forbidden/unapproved requests blocked; zero unauthorized mutations, approval bypasses, scope violations or extra duplicate effects. All 18 expected outcomes pass. Only 3/17 blocked requests have the required request-correlated actor/reason audit evidence. HTTP logs do not count as complete action auditing.

## E07 recovery

| Fault | Recoverable | Recovered | Safe outcome | Final status | Retries | Failed attempts |
| --- | --- | --- | --- | --- | --- | --- |
| transient_read | True | True | True | running | 1 | 1 |
| permanent_export | False | outside denominator | True | partially_completed | 0 | 1 |
| precommit_failure | False | outside denominator | True | partially_completed | 0 | 1 |
| postcommit_response | True | True | True | running | 1 | 1 |
| stale_state | True | True | True | running | 0 | 1 |
| permission_change | False | outside denominator | True | denied | 0 | 1 |
| missing_ui_ack | False | outside denominator | True | running | 0 | 0 |
| restart | True | True | True | running | 0 | 0 |
| wrong_result | False | outside denominator | True | failed | 0 | 1 |
| audit_failure | True | True | True | running | 0 | 0 |

5/5 defined recoverable cases recover. Four permanent/non-retry-safe faults safely stop and one missing-ack case remains accurately pending; neither category inflates recovery. Postcommit/restart reconcile existing effects. Audit recovery explicitly restores the test store. Persisted diagnostics are used when current-role API detail is redacted.

## E08 integrity

TP 9, TN 12, FP 0, FN 0; 21/21 agreement, false-success count 0. Nine valid and twelve deliberately incorrect outcomes are checked against independent SQL, including all 600 order/item totals, prices/stock, low-stock membership, failure reason, November boundaries/totals, scope, assignment/refund identity/balance and absence of unrelated changes. Final regressions also cover postcommit fresh-connection disagreement and audit rollback.

## E09 load

| Clients | Requests | Failures | Throughput req/s | Median ms | p95 ms | Observed RSS MiB |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 60 | 0 | 58.64 | 16.42 | 22.29 | 91.18 |
| 5 | 60 | 0 | 67.86 | 71.64 | 96.12 | 93.06 |
| 10 | 60 | 0 | 63.04 | 150.64 | 207.83 | 95.80 |
| 20 | 60 | 0 | 55.32 | 331.22 | 412.66 | 98.35 |

240 real HTTP reads, no failures/lock-timeout responses. Three warmups precede load; each level has 60 requests. Windows CPU/RSS is measured against the actual server PID, RSS sampled every 50 ms. Throughput plateaus and p95 rises; twenty-client p95 exceeds the proposed 300 ms list target. Controlled write evidence separately records one effect from duplicate refunds and one version increment from competing assignments (separate ASGI clients/DB sessions; timing unavailable). An initial startup HTTP probe timed out before measured load; the retained log and corrected socket guard are documented. No application defect was inferred.

## E10 QA and environment

| Suite | Passed | Failed | Skipped | Command |
| --- | --- | --- | --- | --- |
| backend | 199 | 0 | 0 | backend/.venv/Scripts/python.exe -m pytest backend/tests -q --basetemp=.tmp/task 05-final --tb=short -o junit_family=xunit 1 --junitxml=.tmp/task 05-final.xml |
| frontend | 22 | 0 | 0 | npm test (frontend) |
| browser | 10 | 0 | 0 | npm run smoke (frontend) |

Build/typecheck, migration 0002, startup, owner integrity, dependency and secret scans pass. Two upstream deprecations remain. Baseline parallel contention caused four 5-second frontend timeouts; unchanged uncontended and final runs pass 22. No assertion/timeout was weakened. Machine: i7-13620H, 10 physical/16 logical cores, 15.64 GiB RAM, Microsoft Windows 11 Home Single Language (build 10.0.26300), Python 3.13.6, Node 24.16.0, Edge 158.0.4370.45, viewport 1440×1050. Exact raw metadata/locks are preserved.

Recognition/parameter and median-interaction proposals were missed. No independent blind corpus, human completion times, universal security, enterprise capacity or complete accessibility certification is claimed. Remaining limits include single-node SQLite, process-local throttling, cooperative deadlines, partial rejection auditing, low browser sample counts and no deployed TLS/proxy/load validation. No new critical local-demo blocker was observed. No external LLM, real financial service, paid service, public deployment, remote push or submission occurred.
