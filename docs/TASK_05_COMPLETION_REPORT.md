# TASK 05 — Completion report

WebIntentOS · SNH-WD-05 · 5 December 2026 · PM review.

## 1. Executive summary

E01–E10 complete on unchanged app 57364f1. Recognition 21/30, parameters 25/30; proposal targets missed. UI goals 54/54, interactions 111→96, aggregate 13.51%, median paired 0% (30% proposal missed). Returned optimum 60/60; recoverable faults 5/5; zero unauthorized or duplicate extra effects. All 231 original tests/build pass. No major feature or parser tuning.

## 2. Baseline source revision and environment

Accepted 57364f1; clean initial tree. i7-13620H, 10 physical/16 logical cores, 15.64 GiB RAM, Microsoft Windows 11 Home Single Language (build 10.0.26300); Python 3.13.6, Node 24.16.0, npm 11.13.0, Edge 158.0.4370.45, 1440×1050. Baseline backend 199 passed 249.24 s, browser 10 passed 3.6m, build 19.37 s. Four frontend 5-second timeouts occurred under parallel contention; unchanged serial rerun 22 passed 5.79 s. No assertion/timeout weakened.

## 3. Dataset and benchmark reproducibility

Application source **57364f1** is unchanged. Labels/hash manifest were frozen at **35ce7df** before formal execution. No independent pre-development held-out corpus existed: this corpus was authored by the same development agent after implementation. The parser was never tuned. Git checkout newline normalization was corrected to preserve the original measured bytes/hashes, without changing labels/text. Exact harness revisions, run IDs, timestamps, fixture and hashes are in each observation. This is a controlled scripted engineering study with zero human participants. [Protocol and commands](../benchmarks/README.md). Fixed seed 20261205; fixture webintentos-demo-v1.1; business clock 5 December 2026 12:00 Asia/Kolkata. Corpus 30 development/30 post-development/10 adversarial. Recognized isolated clones/resets never target owner data. [Manifest](../benchmarks/datasets/manifest.json).

## 4. Intent recognition results

Post-development 21/30 (70.00%), below 90% proposal; development 30/30. Macro F1: 0.7883, weighted 0.8136, seven classes with support 3–6. Adversarial 10/10 is separate, including two 422 errors. [Per-utterance results](../benchmarks/results/intent_recognition.json).

## 5. Parameter extraction and ambiguity results

Exact projection 25/30 (83.33%), below 85%; joint exact 21/30. Strict resolution 21/30; explicit object rows 10/14; correct expected missing/ambiguity 4/4. Rules frozen in manifest. “Open … tickets” can add an unintended status filter; no tuning concealed it. [Extraction](../benchmarks/results/parameter_extraction.json).

## 6. Planner correctness and oracle results

129 cases:120 generated+nine explicit/state-dependent; independent enumeration and replay. Returned valid optimum 60/60; bounded contracts 129/129. Outcomes{'budget_exceeded': 15, 'no_path': 54, 'ready': 60}; feasible rate 60/62 includes two intentional budget failures. No failed search excluded. [Oracle](../benchmarks/results/planner_oracle.json).

## 7. Context-aware planning results

Actual costs dashboard 5/current selection 2/stale 4/missing 4/corrupt 4; changed permission denied with unavailable cost. Five allowed business results independently correct; API presentation remains pending. 60% modeled-weight reduction is not measured interaction/latency savings. [Contexts](../benchmarks/results/context_planning.json).

## 8. Manual-versus-intent interaction results

54 measured trials/27 pairs, nine scenarios, three repetitions/mode, 18 excluded practices; all 54 goals and counters verified. Roles/data/UI context match; mode order counterbalanced; decisions included; auth excluded. S08 has no meaningful conventional forbidden form and is separately security-tested. Zero humans.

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

111 manual/96 intent;13.51% aggregate/0% median paired reduction. [Raw events](../benchmarks/raw/E04_interactions.json).

## 9. Latency and performance results

240 measured API sequences, 30/workflow;24 warmups/eight first-call observations; zero failures/timeouts. Nearest-rank p95. Fresh clones/app instances in warmed Python process; auth/setup excluded; exclusive nested spans plus named unattributed overhead avoid double counting. Six S01 UI probes include rendering/network/automation transport, not pure CPU or reliable p95; human wait remains null.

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

[Stages](../benchmarks/results/latency_summary.json) · [UI probes](../benchmarks/results/ui_presentation_probe.json).

## 10. Security evaluation results

17/17 defined forbidden/unapproved requests blocked;18/18 expected outcomes. Zero unauthorized mutations, approval bypasses, scope violations or extra duplicate effects. Only 3/17 have required correlated actor/reason audits; incomplete cases are not fully audited. [HTTP/state/audit rows](../benchmarks/results/security.json).

## 11. Failure recovery results

5/5 defined recoverable cases recover; four permanent/non-retry-safe cases safely stop; one missing-ack case stays accurately pending. All 10 safe-outcome contracts. Postcommit loss/restart reconcile one effect; audit recovery restores the test store. Persisted diagnostics avoid treating role-redacted API steps as zero attempts. [Faults](../benchmarks/results/failure_recovery.json).

## 12. Independent verification and business integrity

TP 9/TN 12/FP 0/FN 0;21/21 agreement, zero false successes. Nine valid goals+twelve deliberately wrong outputs; independent SQL/whole-domain diffs check all 600 order totals, prices/stock, low-stock set, stored failure reason, November totals/boundaries, scope, exact assignment/refund and no unrelated changes. [Integrity](../benchmarks/results/business_verification.json).

## 13. Concurrency and resource observations

240 real HTTP reads, 60/level, zero failures/lock-timeout responses. Actual Windows process CPU/RSS, 50 ms RSS sampling; no GPU/enterprise claim. Twenty-client p95 exceeds 300 ms proposal. Separate concurrent-write observations show one refund effect and one assignment version increment; ASGI/session evidence has no fabricated load timing.

| Clients | Requests | Failures | Throughput req/s | Median ms | p95 ms | Observed RSS MiB |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 60 | 0 | 58.64 | 16.42 | 22.29 | 91.18 |
| 5 | 60 | 0 | 67.86 | 71.64 | 96.12 | 93.06 |
| 10 | 60 | 0 | 63.04 | 150.64 | 207.83 | 95.80 |
| 20 | 60 | 0 | 55.32 | 331.22 | 412.66 | 98.35 |

[Writes](../benchmarks/results/controlled_writes.json).

## 14. Final regression results

| Suite | Passed | Failed | Skipped | Command |
| --- | --- | --- | --- | --- |
| backend | 199 | 0 | 0 | backend/.venv/Scripts/python.exe -m pytest backend/tests -q --basetemp=.tmp/task 05-final --tb=short -o junit_family=xunit 1 --junitxml=.tmp/task 05-final.xml |
| frontend | 22 | 0 | 0 | npm test (frontend) |
| browser | 10 | 0 | 0 | npm run smoke (frontend) |

Observed durations: backend 140.91 s, frontend 36.33 s, browser 1.3 minutes, production build 3.79 s. TypeScript/build, migration 0002, pip check, native startup (health/ready/frontend HTTP 200), owner integrity, zero-known-finding dependency audits (33 Python packages; npm graph 170 entries) and actual-secret/bundle scan pass. Two upstream deprecations remain. All 231 original tests retained; benchmark observations are not added to unit-test totals. [E10](../benchmarks/results/final_regression.json).

## 15. Requirement coverage status

All 42 approved IDs are reviewed in [final status](FINAL_REQUIREMENT_STATUS.md). Grammar/extraction, rejection auditing, accessibility, full production deployment and broader performance remain partial/unverified as stated.

## 16. Charts and screenshot index

Fifteen actual-data PNG 220 dpi/SVG pairs with JSON source references and underlying CSV/JSON are in [charts](../benchmarks/charts). Genuine captures/source/role index: [screenshots](../benchmarks/SCREENSHOT_INDEX.md). No generated mockups or placeholder results.

## 17. Owner database preservation

Counts unchanged:4 roles, 7 users, 120 customers, 60 products/inventory, 600 orders, 1200 items, 700 payments, 100 tickets, 3 historical refunds. Integrity passes; canonical hash 129eaeab0a65a416d9cd6b621d1ddd441ad6c57c9e44cc3b04bf092abbefbcd4. Owner credentials/config untouched. All resets/faults/writes use isolated recognized fixtures.

## 18. Critical fixes and source changes

Application remains exactly 57364f1; no parser tuning/features/database replacement/dependency upgrades. Changes are benchmark infrastructure and evidence. Preserved initial runs accompany stricter resolution/ID scoring, path replay, correlated-audit checks, persisted diagnostics, original-byte Git preservation and safer load-port checks. The initial load startup timeout was before measured traffic; affected harness experiments rerun without label/application changes.

## 19. Remaining limitations and release blockers

Recognition/parameter and median-interaction proposals were missed. No independent blind corpus, human completion times, universal security, enterprise capacity or complete accessibility certification is claimed. Remaining limits include single-node SQLite, process-local throttling, cooperative deadlines, partial rejection auditing, low browser sample counts and no deployed TLS/proxy/load validation. No new critical local-demo blocker was observed. No external LLM, real financial service, paid service, public deployment, remote push or submission occurred. Optional historical-results dashboard deferred; live evaluation remains a practice collector.

## 20. Concise submission-ready numerical results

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

API p95 365.59–889.00 ms, n=30 each/eight workflows. Model cost 5→2; regression 231. Do not replace measured values with proposed targets or human-speed claims.

## 21. Git checkpoint and working tree status

Application 57364f1; corpus freeze 35ce7df. Exact harness revisions are in raw rows; reporting generation at 5769eca. Final evidence is locally committed and handoff tree checked clean. Resolve the final report checkpoint with `git log -1 --format=%h -- docs/TASK_05_COMPLETION_REPORT.md`. Historical Task 01–04 evidence preserved; no remote push, deployment or submission. [Native/environment checks](../benchmarks/raw/E10_environment_checks.json) and [artifact hashes](../benchmarks/results/artifact_manifest.json).

## 22. Recommendation for Task 06

Ready for PM review, including missed targets. After explicit authorization, prepare presentation/video/source materials using these denominators, bounded-parser wording, genuine state-change demonstrations and limitations. Do not claim ≥30% median savings, human speedups, universal security or enterprise scale. Task 06 has not started automatically.
