# WebIntentOS — evidence for judges

**From User Intent to Verified Action.** Supported objectives use a bounded offline interpreter, actual Dijkstra plans, authorized registered actions, independent database verification and observed frontend effects. Ten canonical scenarios were evaluated; nine have meaningful paired manual/intent UI trials.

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

Actual context cost **5→2 (60% modeled-weight reduction)** is separate from **13.51% aggregate / 0% median paired interaction reduction**. API sequence p95 spans **365.59–889.00 ms**, n=30 for each of eight workflows, excluding auth/human/UI. Load:240 HTTP reads, zero failures, p95 22.29→412.66 ms at 1→20 local clients. Final tests **199+22+10=231**, build passed. Hardware: i7-13620H/16 logical cores/16 GB-class RAM/Windows 11.

Application source **57364f1** is unchanged. Labels/hash manifest were frozen at **35ce7df** before formal execution. No independent pre-development held-out corpus existed: this corpus was authored by the same development agent after implementation. The parser was never tuned. Git checkout newline normalization was corrected to preserve the original measured bytes/hashes, without changing labels/text. Exact harness revisions, run IDs, timestamps, fixture and hashes are in each observation. This is a controlled scripted engineering study with zero human participants. [Protocol and commands](../benchmarks/README.md).

Commands: E01–E03 `backend/.venv/Scripts/python.exe benchmarks/scripts/evaluate_core.py all`; E04 `node benchmarks/scripts/interactions.mjs`; E05 `backend/.venv/Scripts/python.exe benchmarks/scripts/profile_latency.py`; E06–E08 `backend/.venv/Scripts/python.exe benchmarks/scripts/evaluate_safety.py all`; E09 `backend/.venv/Scripts/python.exe benchmarks/scripts/load_local.py`. E10 commands and limitations are in the [completion report](TASK_05_COMPLETION_REPORT.md); [detailed results](BENCHMARK_RESULTS.md).

Recognition/parameter and median-interaction proposals were missed. No independent blind corpus, human completion times, universal security, enterprise capacity or complete accessibility certification is claimed. Remaining limits include single-node SQLite, process-local throttling, cooperative deadlines, partial rejection auditing, low browser sample counts and no deployed TLS/proxy/load validation. No new critical local-demo blocker was observed. No external LLM, real financial service, paid service, public deployment, remote push or submission occurred.

Broader language coverage, complete rejection auditing, distributed execution and complete accessibility review remain future work. Task 06 materials/publication require separate authorization.
