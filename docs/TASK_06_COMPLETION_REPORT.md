# TASK 06 — Local release and submission preparation report

WebIntentOS · Web Development · SNH-WD-05 · 6 December 2026 (Asia/Kolkata).

## 1. Executive summary

Task 06 local release and submission preparation is complete for PM review. The evaluated application code and every Task 05 benchmark artifact remain unchanged. New work comprises a native launcher, isolated recording preparation, README, deployment guidance, official-format presentation content, demo script/runbook, form copy, asset/license indexes and local source/runtime packaging. All 231 original tests and production build pass. No public deployment, remote push or submission occurred.

## 2. Final source revision

Accepted Task 05 checkpoint **1437068**; application source remains **57364f1**. Resolve the final Task 06 handoff checkpoint with `git log -1 --format=%h -- docs/TASK_06_COMPLETION_REPORT.md`. Raw release evidence is [submission/release-verification.json](../submission/release-verification.json). Local archive source checkpoint/hashes are explicitly recorded in [release-artifacts.json](../submission/release-artifacts.json); an archive built at that checkpoint cannot include its own later hash report.

Local archive source checkpoint: **179b125**. `.tmp/task06-release/WebIntentOS-source.zip`: 10,438,287 bytes, 403 entries; `.tmp/task06-release/WebIntentOS-runtime.zip`: 257,584 bytes, 45 entries. SHA-256 values are in the manifest. The later handoff commit records this evidence separately.

## 3. Release verification results

Final isolated regression passed 199 backend, 22 frontend and 10 actual Edge tests. Separate release checks authenticated all seven accounts across four roles, compared support-ticket counts with independent SQL and verified Analyst detail denial. Production simulation served the built HTML/JS/CSS, health/readiness, Secure/HttpOnly/SameSite cookie, CSP/HSTS, disabled docs and untrusted-Host denial. This uses local TestClient HTTPS semantics, not an external TLS deployment. Browser tests cover representative canonical payment, comparison, assignment/refund, clarification, denial, history and Trust flows. Benchmarks were not retuned or rerun to improve results.

## 4. Startup and setup instructions

From PowerShell at `B:\SpectoVX`: run `scripts/setup.ps1`; only a new empty database needs `scripts/seed.ps1`; start both services with `scripts/start.ps1`. Existing databases/configuration are preserved. Preflight: `scripts/start.ps1 -CheckOnly`. Stop: `scripts/stop.ps1`. Occupied ports are refused, dependencies/configuration and migrated active accounts are checked, startup waits for actual readiness and process identity records limit shutdown. Manual fallback: existing backend/frontend scripts in separate terminals, Ctrl+C to stop. Read [README](../README.md).

## 5. Exact demo account IDs and password setup procedure

| Exact account email | Role | Stable fixture user ID |
| --- | --- | --- |
| admin@webintent.example | administrator | a35aa900-cd91-5d3b-b134-43a9c8916b63 |
| ops.a@webintent.example | operations_manager | 07e687cb-5e7b-5735-b3dd-b629d4f65399 |
| ops.b@webintent.example | operations_manager | 2896cc47-6f6d-5840-ba0f-cfff09557255 |
| support.a@webintent.example | support_agent | 59dc83e3-66f7-5bd4-bce9-b7ec62399687 |
| support.b@webintent.example | support_agent | 7570ff8e-f166-5146-b092-607de2a8d351 |
| analyst.a@webintent.example | analyst | 4c78320c-0672-50ba-89b2-a3ccf337fdbc |
| analyst.b@webintent.example | analyst | ee7e6163-3fdf-5d8b-8a78-de24c4543348 |

No plaintext password is published. `scripts/passwords.ps1` securely configures the recognized local demo accounts and revokes sessions without changing business records, only when explicitly run. This task did not change owner passwords. For recording, stop existing servers and use `scripts/start.ps1 -Demo -SetDemoPassword` to set a private recording-only password. The first recording launch can use `-Demo` and prompts securely on an absent fixture. An automated fixture-verification password was random and unretained, so the owner must configure a recording password before use. Never put credentials in command-line arguments or public materials.

## 6. Final application URLs

Ordinary owner-local native services are restored: **http://localhost:5173** application; **http://localhost:8000** API; `/health` and `/ready` return HTTP 200. Development OpenAPI is `/docs`. Use localhost consistently. The isolated recording mode uses the same ports after stopping other services; a separate database and secret distinguish it from the owner environment. No public application URL exists.

## 7. Deployment readiness and actual status

[DEPLOYMENT.md](DEPLOYMENT.md) and `.env.production.example` describe the prepared same-origin topology: built frontend plus FastAPI, absolute persistent SQLite storage, privately provisioned secret, exact HTTPS origin and Secure cookies behind a trusted proxy. Report artifacts and idempotency/audit state live in SQLite. Migration consistency/pip check pass. Local production tests do not validate public TLS/proxy, host operations or enterprise capacity. Docker was unnecessary; no purchase or public deployment occurred.

## 8. README and documentation improvements

The landing README now leads with the working product and genuine dashboard, problem/solution, capabilities, implemented architecture, exact technology stack, setup/DB/password/start/stop instructions, supported commands, actual metrics, security/recovery, limits and AI disclosure. [RELEASE_ARCHITECTURE.md](RELEASE_ARCHITECTURE.md) distinguishes implemented code from the original design proposal. [KNOWN_LIMITATIONS.md](KNOWN_LIMITATIONS.md) preserves negative results and deployment gaps.

## 9. Presentation content and asset paths

[PRESENTATION_CONTENT.md](PRESENTATION_CONTENT.md) provides twelve slide outlines with on-slide copy, notes and exact assets, in the official five-section order, ending with the Web Development checklist. Its appendix references every measured chart. [ASSET_INDEX.md](../submission/ASSET_INDEX.md) and [presentation/assets.json](../submission/presentation/assets.json) reference 15 PNG/SVG measured-chart pairs, 15 JSON source references and 18 genuine captures without duplicating large files. Editable SVG/Mermaid diagrams live under `submission/diagrams/`. Full name/assigned Project ID remain owner placeholders. This task supplies content, not a fabricated exported/uploaded deck.

## 10. Demonstration script

[DEMO_VIDEO_SCRIPT.md](DEMO_VIDEO_SCRIPT.md) targets **4:45**, leaving 15 seconds under the five-minute cap. It covers dashboard, ORD-0101 investigation, cost 5 versus 2 comparison, verified TKT-002 assignment, Analyst denial, Trust evidence and all required measured results. [DEMO_RUNBOOK.md](DEMO_RUNBOOK.md) prepares/preserves a separate recording fixture, protects passwords and gives a guarded archive-and-recreate procedure for fresh takes. [QUICK_DEMO_COMMANDS.md](QUICK_DEMO_COMMANDS.md) lists exact text/roles. No fault injector runs in the recording server. The owner records real footage; no video was fabricated, recorded or uploaded.

## 11. Submission form content

[HACKATHON_SUBMISSION.md](HACKATHON_SUBMISSION.md) supplies reviewed problem/solution/stack copy plus title, innovation, impact, actual evaluation, limits and AI/third-party disclosure. Official format/form/rules were read from the three requested URLs on 5 December 2026. The form requires Registration ID, Project ID, full name, email, Indian mobile, problem, solution, technology text, viewable Drive presentation/PDF, source repository and ≤5-minute video. No identity, ID or URL was invented. Challenge SNH-WD-05 is not assumed to equal assigned Project ID. Deadline is 6 December 2026; a precise hour/timezone was not verified.

## 12. Benchmark summary

| Measure | Actual result |
| --- | --- |
| Intent recognition | 21/30 (70%) |
| Parameter exact match | 25/30 (83.33%) |
| Scripted UI goals | 54/54 |
| Manual / intent interactions | 111 / 96 |
| Aggregate / median paired reduction | 13.51% / 0% |
| Returned optimal paths / all bounded cases | 60/60 / 129 |
| Forbidden requests blocked | 17/17 |
| Correlated rejection audits | 3/17, incomplete |
| Recoverable faults recovered | 5/5 |
| Integrity agreement | 21/21, zero false successes |
| Task 05 and final release regression | 199 + 22 + 10 = 231, build passed |

Recognition/extraction and 30% median-reduction proposals were missed. This is a same-agent-authored post-development corpus frozen before execution, and a scripted study with zero human participants. Optimality applies to 60 returned paths; all 129 bounded outcomes retain no-path and 15 budget results. API sequence p95 365.59–889.00 ms, n=30/eight workflows, excludes auth/setup/human/UI. Local HTTP reads: 240 requests, no failures, 1/5/10/20-client p95 22.29/96.12/207.83/412.66 ms. [Full Task 05 evidence](BENCHMARK_RESULTS.md) remains untouched.

## 13. Final test results

Backend **199 passed**, zero failures, **38.68 s**; frontend **22 passed**, **4.64 s**; browser **10 passed**, **1.1m**, no retries; TypeScript/Vite production build passed, Vite **2.58s**, unchanged asset hash `index-wZFyK5yR.js`. Two existing upstream deprecations remain. Exact backend command: `backend/.venv/Scripts/python.exe -m pytest backend/tests -q --basetemp=.tmp/task06-final-elevated --tb=short -o junit_family=xunit1 --junitxml=.tmp/task06-final.xml` with PYTHONPATH=backend. In frontend: `npm test`, `npm run build`, `npm run smoke`. Initial sandbox fixture-access denial was followed by the unchanged authorized rerun; assertions/timeouts were not weakened. Separate release checks are not added to the 231 original-test total.

## 14. Security and privacy checks

Actual owner/recording-secret scans, artifact allowlists and archive entry checks exclude secrets, DB files, private logs/config and runtime test controls. Source distribution retains explicitly separated tests/benchmarks, including synthetic fixture-only literals required to reproduce them; runtime ZIP excludes those modules and browser fixtures. Native recording uses the normal application factory. License metadata/notices accompany source and runtime archives. A new launcher test exposed a temporary recording-only signing secret through a PowerShell case-insensitive variable collision; the variable was corrected, config parsing sanitized and that isolated secret rotated before retesting. Owner secret/passwords were unaffected. Task 05 dependency-advisory results are retained with scan-time limits; no new advisory scan or dependency upgrade is claimed.

The actual extracted runtime ZIP also passed migration to 0002_engine, static root/health/readiness HTTP 200 and production docs HTTP 404 on an isolated database. No fixture fault hook was attached.

## 15. Known limitations

See [KNOWN_LIMITATIONS.md](KNOWN_LIMITATIONS.md). Bounded language, partial rejection auditing, SQLite single-node writes, process-local throttle, synchronous execution/cooperative deadlines, capped lists, actor-owned history, incomplete accessibility and unvalidated public production operations remain. No universal security, enterprise-scale capacity, human-speed benefit, trained model or real financial action is claimed. No new application release blocker was observed.

## 16. Owner database preservation

Read-only before/after validation reports unchanged fixture counts: 4 roles, 7 users, 120 customers, 60 products/inventory, 600 orders, 1,200 items, 700 payments, 100 tickets and 3 historical refunds. Integrity passed; canonical business hash **129eaeab0a65a416d9cd6b621d1ddd441ad6c57c9e44cc3b04bf092abbefbcd4**. Owner configuration/passwords were untouched. All role tests, browser writes and recording preparation used isolated DBs. Launcher startup never resets data.

## 17. Remaining manual submission steps

Owner must verify registration/contact details and assigned Project ID, assemble/export the presentation, record/review the actual ≤5-minute video, explicitly authorize any source push or public deployment, provide working source/Drive/video links, test access signed out and submit manually before the verified deadline. No public live demo field was mandatory on the reviewed form. Original project license remains an owner choice. Record the final submission confirmation and retain backups.

## 18. Git status and local checkpoint

Release files are committed locally and handoff status is checked clean. Resolve the final report checkpoint with `git log -1 --format=%h -- docs/TASK_06_COMPLETION_REPORT.md`; [release-artifacts.json](../submission/release-artifacts.json) records the exact source-archive checkpoint/hashes. No remote push occurs. App diff against 57364f1 and benchmark diff against 1437068 are empty. Browser-refreshed historical screenshots were restored after regression; accepted benchmark captures stay unchanged. Local ZIPs reside under ignored `.tmp/task06-release/`, separate from tracked source.

## 19. Final release recommendation

Ready for PM review as a **local release and submission preparation package**, with measured shortcomings disclosed. Mandatory content takes priority over unneeded hosting infrastructure. Approve owner identity, exported deck, real recording and actual links before manual submission. Public publication and submission remain pending owner actions; this task stops here.
