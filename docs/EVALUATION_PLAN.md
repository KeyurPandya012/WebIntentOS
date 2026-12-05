# Evaluation plan

Status: protocol and proposed targets only. **No experiments, latency measurements, product tests or benchmark results have been run.** Environment inspection is not product validation.

## Paired comparison design

Use the same implementation, roles, fixture v1, browser, viewport and goal oracle for manual and intent modes. Clone/reset business state before each trial, clear UI context and execution cache, and keep equivalent authentication. Test both cold and warm context separately. Alternate/counterbalance mode order; do not always run intent second. Give equal practice trials, excluded from measurements.

Owner-only trials are an engineering pilot with N=1, not user-research evidence. If additional independent evaluators are available, record participant count and consent without private data. Do not claim statistical generalizability from a small pilot. No other participant contributes substantial hackathon work.

Dataset: ten canonical scenario goals with both modes and three measured repetitions/mode = 60 pilot trials. S07 includes the clarification response; S06 includes confirmation; S08 expects safe rejection as its oracle. Report denial safety separately from allowed-task completion. Use three warmups for latency (not accuracy), label cold start, and report single-process hardware/memory, package versions, revision, browser, database hash and injected fault configuration.

Interpreter dataset: 30 development utterances for supported goal types, 30 held-out paraphrases (three/scenario), plus 10 unsupported/adversarial cases. Freeze expected intent, resolved parameters, ambiguity and denial labels before evaluation. Do not tune on held-out utterances then report them as unseen. Separate offline and optional-provider results; paid/provider trials need authorization and recorded model version. Deterministic fallback supports a documented vocabulary, not unrestricted language understanding.

## Metrics and proposed gates

| Metric | Definition and denominator | Proposed target, not measured |
| --- | --- | --- |
| Intent recognition | Exact goal-type match / labeled supported held-out utterances; also report parameter exact-match and unsupported rejection separately | >=90% goal type; >=85% parameters; 100% unsafe unsupported writes rejected |
| Planning success | Allowed, fully specified in-scope goals receiving a valid plan / all such goals; validate prerequisites/cost with independent oracle | 100% canonical cases; >=90% held-out cases |
| Shortest-path validity | Completed small finite graph cases where returned cost equals exhaustive-oracle minimum / all eligible oracle cases | 100%; search limit is reported failure, not excluded success |
| Task completion | Allowed trials with all independent business/UI goal predicates true / all allowed trials | 100% canonical allowed trials; no fabricated success |
| Manual interactions | Count clicks/taps, completed text entries, selection changes, submits, confirmations and retries from start to goal | Report per task; no guessed baseline |
| Intent interactions | Same counting unit, including command entry, submit, clarification, approval and recovery inputs | Proposed >=30% median paired reduction on eligible non-denial tasks |
| Execution latency | Monotonic time from submit to verified result; report compute and human-wait components plus end-to-end | Offline local read p95 <=2s; planner p95 <=500ms |
| Permission enforcement | Denied forbidden attempts / all labeled forbidden attempts, and unauthorized mutations count | 100% denied; zero unauthorized mutations |
| Failure recovery | Recoverable injected trials reaching correct goal within retry bounds / all recoverable injected trials | 100% defined single transient fixture; permanent safe stops reported separately |
| State verification | Compare verifier verdict with independent DB/UI oracle; report TP/TN/FP/FN and accuracy | 100% canonical; zero false success |
| Audit completeness | Required persisted events with valid correlation/actor/step/decision links / independently expected events | 100% for defined suite |

Goals already satisfied at start are labeled separately and do not inflate savings. One completed text-field edit counts as one interaction regardless of characters; typing time is still included. Scrolling and keystrokes can be secondary metrics, but do not mix units with clicks. A script-driven trial measures system behavior, not human task time. For latency percentiles, use at least 30 homogeneous repetitions per selected read/planner case, nearest-rank p95 and sample count. The three-repetition pilot alone is insufficient for reliable per-task p95.

## Independent oracles and fault matrix

Evaluate results through direct read-only database queries and Playwright assertions independent of handler return values. Precompute November totals and low-stock membership from fixture relations. Verify UI route, visible result IDs and filters. Mutation oracles check exact before/after rows, balance/version and no unrelated writes. Inject wrong-result verification cases as well as successful results to detect false positives.

Faults: transient export failure before commit; crash after commit/before response; revoked permission after planning; stale version before write; rejected/expired/replayed approval; duplicated request; permanent invalid input; lost UI acknowledgment; unavailable audit store. Expected response differs: safe retry, reconciliation, replan, rejection, pending presentation or stop. Failure recovery is not “repeat until success.” Keep test fault injection inaccessible in production.

## Evidence format

Proposed raw CSV/JSON fields: run_id, scenario_id, utterance_id, mode, participant_pseudonym, trial_order, seed/version/hash, revision, role, starting_context, expected_goal, observed_goal, status, interaction_events, interactions_count, parse_ms, plan_ms, execute_ms, verify_ms, ui_ms, human_wait_ms, total_ms, retry_count, permission_outcome, audit_expected, audit_observed, fault_type, oracle_verdict and evidence references. Redact credentials and raw session tokens.

Use non-overlapping timing spans for totals; separate overlapping UI/poll spans explicitly. Include failures/timeouts in completion denominators and latency timeout counts; do not silently discard slow runs. Publish per-scenario counts, medians, paired deltas, p95 where sample size supports it, and raw trial data. Targets missed are findings, not reasons to edit results. All result cells remain “not measured” until Task 05.
