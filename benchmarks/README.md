# WebIntentOS benchmark protocol and reproduction

Application under evaluation: accepted Task 04 source `57364f1`. Application code is feature-frozen; benchmark/tool commits are recorded separately in each observation. Run from PowerShell at `B:\SpectoVX`. Experiments use only locally generated synthetic fixtures under ignored `.tmp/task05-benchmark`; owner configuration/data are never reset or used for writes.

## Corpus provenance

No independently frozen pre-development corpus was present. The 30 development, 30 post-development supported and 10 adversarial utterances were authored by the same development agent after implementation. Expected labels and SHA-256 values were committed at `35ce7df` before formal execution. This is a post-development engineering evaluation, not independent blind accuracy research. Do not regenerate/edit these files to improve scores. `datasets/manifest.json` states the scoring projection and hashes; scripts verify the hashes before evaluation. Git attributes preserve the exact frozen JSON bytes (including original Windows CRLF) for reproducible hashes. A checkout-normalization mismatch was detected and corrected without changing the measured corpus bytes, expected labels or SHA-256 values.

Goal classification, parameter exact match, object resolution and expected clarification/denial are scored separately. The parameter projection removes parser verbatim query text, defaults and server-resolved IDs, sorts product code sets and normalizes case/staff aliases. These rules are declared before scoring. Resolution correctness also requires the intended goal and authorized expected IDs/candidate set; status agreement alone is retained separately. No parser tuning was performed. Initial observations are preserved under `raw/initial` before stricter resolution/oracle reporting checks and uncontended reruns.

## Initialization and reset

```powershell
backend/.venv/Scripts/python.exe benchmarks/scripts/fixture_cli.py init
backend/.venv/Scripts/python.exe benchmarks/scripts/fixture_cli.py clone --trial review
# Explicitly replaces only that recognized isolated CLI fixture:
backend/.venv/Scripts/python.exe benchmarks/scripts/fixture_cli.py reset --trial review
```

All experiment helpers clone the recognized template before a trial. CLI resets check both the resolved benchmark path and fixture marker. Browser trials start/stop their own server process and use a fresh isolated copy; they refuse occupied ports. Stop only your own native app servers before browser/load runs. Test-only fault callables live in harness code and are never imported by the production app. Fixture-only credentials are in harness source, not raw outputs. No owner password/session material is collected.

## Repeatable experiment commands

Run measured workloads sequentially, with other regression/load work stopped. Do not run latency and browser/load suites concurrently.

```powershell
# E01 frozen utterances, E02 exhaustive graph oracle, E03 actual context plans:
backend/.venv/Scripts/python.exe benchmarks/scripts/evaluate_core.py all
# Individual options: intent / planner / context

# E04 actual browser controls. Needs installed Edge and free 8000/5173.
node benchmarks/scripts/interactions.mjs

# E05 exclusive nested function spans; 3 warmups + 30 measured per workflow:
backend/.venv/Scripts/python.exe benchmarks/scripts/profile_latency.py

# E06 direct security cases, E07 faults, E08 independently verified business goals:
backend/.venv/Scripts/python.exe benchmarks/scripts/evaluate_safety.py all
# Individual options: security / recovery / integrity

# E09 HTTP load at 1/5/10/20 clients, 60 requests per level; free 8000:
backend/.venv/Scripts/python.exe benchmarks/scripts/load_local.py
```

The E04 environment variables `BENCH_SCENARIO`, `BENCH_REPETITIONS`, `BENCH_OUTPUT` allow explicitly labeled exploratory/probe runs, without changing the frozen measured protocol. Default run includes one unmeasured practice pair and three measured pairs per eligible scenario, with alternating/counterbalanced order. Raw practices and pilot observations remain available and are excluded by their declared phase rather than deleted.

## Counting and comparison scope

The comparison is a **controlled scripted interaction benchmark**, with zero human participants. It compares conventional manual UI controls against the global command UI of the same app. Authentication and server startup are excluded. Nine scenarios are paired: S01–S07, S09 and S10; S08 has no conventional unauthorized-refund form and is evaluated as a security denial instead. Eligible target: 54 measured trials / 27 pairs, plus 18 practice trials. Both modes start at authenticated dashboard with identical cloned business state and empty context.

One completed field edit is one unit; selections, submits, clicks and explicit decisions each count once. A submit-button click is represented by its submission; a confirmation decision represents its triggering click. Focus, scrolling and typed characters are not interaction units. Clarification includes candidate selection and resume submission. Three independent records are compared: the app's actual collector, a browser DOM event observer and the scripted action ledger. Any disagreement marks the trial invalid for paired efficiency statistics and remains in the raw failure denominator.

Manual S05 uses the Open status filter because this recognized fixture's authorized CUS-007 unresolved set consists of the open TKT-001; the independent SQL oracle checks exact equivalence. Manual S07 searches both Asha Demo customers and selects CUS-007 in the customer detail view, where the corresponding tickets are shown. It is not a fabricated manual clarification dialog. Report trials include the actual CSV download in both modes. S09 injects one precommit export failure in both isolated modes.

## Timing and oracles

All durations use monotonic high-resolution clocks. E05 wraps the unchanged interpreter, resolver, starting-state constructor, production Dijkstra call, dispatcher, trusted handler and independent verifier. Nested child time is subtracted from parent spans; exclusive stages sum to the observed request sequence plus explicitly named unattributed request/coordination overhead. That residual is not falsely labeled pure serialization time. Auth and fixture creation are outside the timer.

Each E05 workflow has a first-call observation, three excluded warmups and 30 measured repetitions on fresh cloned fixtures/app instances in a warmed Python process. This is TestClient/in-process system measurement, not production TCP latency or a cold process-start benchmark. Browser server startup is separately recorded. Human durations are unavailable (`null`), not zero. Persisted approval-wait metrics reflect automated driver/network time, not human think time. Browser goal duration includes scripted DOM waits/rendering; it is not human completion time.

Independent SQL checks raw persisted identifiers, values, row sets, totals, versions and absence of unrelated business changes. Handler responses are not used as their own oracle. The graph oracle exhaustively enumerates small bounded walks without the production heap/distance implementation. E06 auditing requires request-correlated evidence with actor/reason, rather than counting every rejection as fully audited. Recovery rates use only explicitly recoverable faults; permanent safe stops and missing presentation remain separate.

Nearest-rank p95: sort all observations and select index `ceil(0.95*n)-1`. Failures/timeouts remain in raw files and reported denominators. Three-repetition browser groups are not advertised as reliable per-scenario p95. E09 uses real localhost HTTP, reports completed/failed requests and measures Windows process CPU/RSS; it is single-node evidence, not enterprise capacity.

## Final QA, aggregation and charts

Final backend/frontend/browser tests, compilation/build, migration/startup, audits and secret scan are rerun and recorded as E10. Exact commands appear in the completion report. Then:

```powershell
backend/.venv/Scripts/python.exe benchmarks/scripts/aggregate.py
# Uses existing global plotting environment in this workspace:
python benchmarks/scripts/charts.py
```

Chart tools observed locally: Matplotlib 3.10.8 and NumPy 2.4.4. No plotting package was installed into the application environment. For a separate plotting environment use `requirements-charts.txt`. Outputs are presentation-resolution PNG and SVG, with JSON source references and CSV/JSON result tables. Missing measurements stay null; no placeholder values are charted.

Results: `raw/` observations, `results/` machine-readable tables, `charts/` generated figures, `screenshots/` genuine application evidence. See `docs/BENCHMARK_RESULTS.md`, `docs/FINAL_EVALUATION_SUMMARY.md` and the Task 05 report for actual results and limits.


Presentation-only probe reproduction (run separately from other loads):

```powershell
$env:BENCH_SCENARIO='S01'
$env:BENCH_REPETITIONS='3'
$env:BENCH_OUTPUT='E05_ui_probe'
node benchmarks/scripts/interactions.mjs
Remove-Item Env:BENCH_SCENARIO,Env:BENCH_REPETITIONS,Env:BENCH_OUTPUT
```

Final QA commands: `pytest backend/tests -q --basetemp=.tmp/task05-final --tb=short -o junit_family=xunit1 --junitxml=.tmp/task05-final.xml` (using backend venv and PYTHONPATH=backend), `npm test`, `npm run build`, `npm run smoke` in frontend, `alembic -c backend/alembic.ini check`, `scripts/seed.ps1 -ValidateOnly`, `pip check`, `npm audit --json`, `pip-audit -r backend/requirements.lock.txt --no-deps --disable-pip --format json`, and `backend/.venv/Scripts/python.exe scripts/audit_secrets.py`. Export E10 using `backend/.venv/Scripts/python.exe benchmarks/scripts/qa_results.py`, aggregate, then chart and render reports with `backend/.venv/Scripts/python.exe benchmarks/scripts/reports.py`. The QA exporter expects the documented `.tmp/task05-final-*`, owner and audit filenames from this run; benchmark commands regenerate individual raw experiments.

Validate evidence hashes, arithmetic, report links and generate the SHA-256 artifact manifest: `backend/.venv/Scripts/python.exe benchmarks/scripts/validate_artifacts.py`. This preserves negative findings; it checks consistency rather than enforcing proposed performance targets.
