# WebIntentOS presentation content

Prepared for PM review. This is slide-ready copy, notes and source assets, not an uploaded presentation. Use a 16:9 deck, readable 28–32 pt body copy, one main exhibit per slide, and navy/blue/white consistent with the app. Keep screenshot text legible and crop only for layout without altering state or labels. Prefer SVG charts for scaling. Preserve denominators and caveats.

The [official format](https://snh.hiringspectov.com/submission/format/) specifies this order: Basic Information, Problem & Context, Solution Overview, track-specific guidance, Impact & Demo Summary, then the track checklist. Reviewed 5 December 2026, Asia/Kolkata. Multiple slides below expand a section without changing that order. The Web Development block applies. Registration and assigned Project ID require owner records; SNH-WD-05 is the challenge identifier.

## Section 01: Basic Information

### Slide 1 — WebIntentOS

**On slide:** WebIntentOS. From User Intent to Verified Action. Web Development. Challenge SNH-WD-05. Full name: **[OWNER FULL NAME]**. Assigned Project ID: **[OWNER-VERIFIED PROJECT ID]**.

**Notes:** “WebIntentOS turns supported operations objectives into inspectable plans and verifies the business result. I built an enterprise workspace with an offline interpreter and permission-aware execution.” Fill both identity fields before export. Do not use sample registration values from the web form.

**Asset:** `benchmarks/screenshots/QA-dashboard.png`, cropped dashboard area. No fabricated identity or hosting badge.

## Section 02: Problem & Context

### Slide 2 — Everyday operations require several screens

**On slide:** Operations managers investigate failed payments and assign support work. Support agents need scoped customer context. Analysts compare products and create bounded reports. A useful shortcut must preserve permissions and prove the result.

**Notes:** Use ORD-0101 investigation as the concrete example. Existing manual interfaces require navigation and filtering. Our study found mixed interaction savings, so avoid asserting universal productivity gains. Map the solution to challenge SNH-WD-05, enterprise interaction through user objectives.

**Assets:** `benchmarks/screenshots/S01-intent-result.png`, `docs/REQUIREMENTS.md`.

## Section 03: Solution Overview

### Slide 3 — A shared gateway connects objectives and business actions

**On slide:** React/TypeScript workspace. FastAPI authentication and role scope. Offline grammar and scoped resolution. Bounded state-space Dijkstra. Registered actions and fresh-state verification. SQLite persistence.

**Notes:** Walk through the diagram. Both conventional controls and objectives reach the same execution gateway. The runtime has no external LLM or real payment integration. Argon2 protects passwords. SQLAlchemy and Alembic manage the persistent schema.

**Assets:** `submission/diagrams/architecture.svg`, editable `submission/diagrams/architecture.mmd`, `docs/RELEASE_ARCHITECTURE.md`.

### Slide 4 — The working product covers an enterprise operations flow

**On slide:** Dashboard and business lists/details. Product comparison and stock checks. Payment investigation and simulated refunds. Ticket assignment. Monthly net receipts and CSV. Studio, history and Trust evidence.

**Notes:** During the build, implementation progressed from database/authentication through planning/execution, enterprise interfaces and transactional hardening. Task 05 evaluated the finished app; Task 06 prepares release materials. The measured application revision stays 57364f1. See Git history and AI disclosure for development provenance.

**Assets:** `benchmarks/screenshots/QA-command-guide.png`, `benchmarks/screenshots/S04-intent-result.png`, `docs/AI_USE_DISCLOSURE.md`.

## Section 04: Web Development track-specific guidance

### Slide 5 — A supported objective becomes a reviewable workflow

**On slide:** “Find why the payment for ORD-0101 failed.” Inspect the generated steps. Execute through server authorization. Read the stored failure reason. Verify the result and its presentation independently.

**Notes:** The deterministic interpreter maps supported vocabulary to typed objectives. The resolver uses current actor scope. Ambiguity produces a choice. The server never trusts a client role or arbitrary code/handler. Business success and UI acknowledgment have separate statuses.

**Assets:** `submission/diagrams/workflow.svg`, `benchmarks/screenshots/QA-generated-plan.png`, `benchmarks/screenshots/S01-intent-result.png`.

### Slide 6 — Current application state changes the least-cost plan

**On slide:** Same comparison objective. Dashboard cost 5. Validated actor-owned product result cost 2. Stale/missing/corrupt cache requires retrieval. Permission loss denies planning.

**Notes:** Costs are declared operation weights, not clicks or milliseconds. Production search uses Dijkstra over finite grounded actions with nonnegative weights, current state facts, permissions and preconditions. Budgets: 5,000 states, 12 actions, 500 ms. Independent evaluation: 129 bounded cases, 60 returned paths all valid and minimum-cost. Fifteen budget outcomes remain visible; feasible plan rate 60/62 includes two deliberate feasible budget failures. Never call this 129 optimal returned plans.

**Assets:** `benchmarks/charts/05-context-cost.svg`, `benchmarks/screenshots/QA-context-plan.png`, `benchmarks/results/planner_oracle.json`.

### Slide 7 — Sensitive actions require current authority and exact approval

**On slide:** Server-side roles and resource scope. Session, Origin and CSRF protection. Exact refund simulation confirmation. Transactional idempotency and version checks. Defined forbidden cases blocked: 17/17. Correlated rejection audits: 3/17.

**Notes:** Show INR 500 as the formal scenario. `QA-refund-confirmation.png` shows the QA variant INR 100.25, so label that image accurately or use the INR 500 result image. No real financial transfer occurs. Duplicate/concurrent writes produce one protected effect in the tested cases. Partial rejection auditing remains a limitation.

**Assets:** `benchmarks/screenshots/QA-refund-confirmation.png` (QA variant), `benchmarks/screenshots/S06-intent-result.png` (INR 500), `benchmarks/screenshots/QA-denied.png`, `benchmarks/charts/09-security-outcomes.svg`.

### Slide 8 — Persisted evidence supports bounded recovery

**On slide:** Lost response after commit reconciles existing evidence. Non-retry-safe failures stop safely. Missing UI acknowledgment stays pending. Recoverable faults recovered: 5/5. Integrity agreement: 21/21, zero false successes.

**Notes:** Ten injected cases include five recoverable faults, four permanent/non-retry-safe safe stops and one accurate pending presentation. Fault injection ran only in test fixtures, never the recording launcher. Integrity checks include nine valid and twelve deliberately incorrect outcomes. A normal live demo should show genuine Trust evidence without inducing a failure. Use the labeled recorded test screenshot to explain retry evidence.

**Assets:** `benchmarks/screenshots/QA-trust.png`, `benchmarks/screenshots/QA-recovery.png` (isolated test with one transient export fault), `benchmarks/charts/10-recovery-outcomes.svg`, `benchmarks/results/business_verification.json`.

### Slide 9 — Evaluation found reliable defined flows and language gaps

**On slide:** Recognition 21/30 (70%). Parameter exact match 25/30 (83.33%). Scripted UI goals 54/54. Interactions 111 manual versus 96 intent. Reduction 13.51% aggregate, 0% median paired. Regression 231 passed, build passed.

**Notes:** Recognition, extraction and 30% median interaction-reduction proposals were missed. The same development agent authored the post-development corpus and froze labels before execution. Nine eligible scenarios, three trials per mode, 27 pairs, zero humans. Report Task 05 latency only with its scope: 240 measured in-process sequences, eight workflows with n=30, p95 365.59–889.00 ms excluding auth/setup/human/UI. Local read load: 240 HTTP requests, no failures, 20-client p95 412.66 ms. Retain 60/60 returned-plan optimality and all 129 bounded outcomes, 17/17 blocked with only 3/17 correlated audits, 5/5 recovery and 21/21 integrity in the notes/results table.

**Assets:** `benchmarks/charts/02-recognition-parameters.svg`, `benchmarks/charts/04-interaction-reduction.svg`, `docs/FINAL_EVALUATION_SUMMARY.md`. Keep figures readable; use the appendix for detailed comparisons.

## Section 05: Impact & Demo Summary

### Slide 10 — Operations users can inspect what happened

**On slide:** Applicability: synthetic commerce operations, internal service desks and bounded reporting. Differentiator: context-dependent planning with explicit policy and result evidence. Demo: investigate payment, repeat comparison with valid cache, verify assignment, show denial and Trust.

**Notes:** Expected business value is reducing some repetitive navigation and making execution inspectable. Actual paired interaction results were mixed, with no measured human ROI or time savings. All supplied records are synthetic. Avoid claims of deployments, customers or production financial use.

**Assets:** `benchmarks/screenshots/S10-intent-result.png`, `benchmarks/screenshots/S01-studio-trust.png`, `docs/DEMO_VIDEO_SCRIPT.md`.

### Slide 11 — The next work follows the observed limits

**On slide:** Broader language coverage and independent evaluation. Complete rejection auditing. Human usability and accessibility study. Validated production storage and execution. Current hosting: local Windows only.

**Notes:** State single-node SQLite, process-local throttling, sequential execution, cooperative deadlines and incomplete accessibility certification. Same-origin built frontend and production settings are locally tested. HTTPS proxying, public hosting and enterprise capacity remain unvalidated. The owner still needs to publish accessible source/presentation/video links.

**Assets:** `docs/KNOWN_LIMITATIONS.md`, `docs/DEPLOYMENT.md`. Use a simple text layout.

## Web Development checklist (after all five sections)

### Slide 12 — Implementation checklist

| Required item | Slide-ready answer |
| --- | --- |
| Frontend | React 19, TypeScript, Vite, Lucide |
| Backend | FastAPI, Pydantic, SQLAlchemy, Alembic, Uvicorn |
| Database | Persistent SQLite, migration 0002_engine |
| APIs / integrations | Typed local JSON APIs and CSV; no runtime LLM or payment provider |
| Authentication / authorization | Argon2, HttpOnly session, Origin/CSRF, role and resource scope |
| Hosting / deployment | Native localhost verified; built same-origin serving prepared; public hosting pending |
| Architecture | Modular monolith, registered actions, bounded planner and persistent executor |
| Performance | Bounded search/read lists; measured API/load results with caveats |
| Key libraries | Exact locks and third-party notices in repository |

**Notes:** Disclose Codex assistance and synthetic generator. No trained model, GPU or training metrics apply to this Web Development project. Fill owner identity fields and test final links before exporting.

**Assets:** `submission/dependencies.json`, `docs/THIRD_PARTY_NOTICES.md`, `docs/AI_USE_DISCLOSURE.md`.

## Optional technical appendix and complete chart coverage

Use these after the required checklist, or retain them as linked supporting exhibits. All 15 chart pairs remain available. The [asset index](../submission/ASSET_INDEX.md) gives PNG and SVG paths and JSON source references.

| Appendix topic | Exact chart stems under `benchmarks/charts/` | Meaning / caution |
| --- | --- | --- |
| Classification detail | `01-intent-confusion`, `02-recognition-parameters` | Post-development n=30, same-agent corpus |
| Interaction detail | `03-interaction-counts`, `04-interaction-reduction` | Three pairs/scenario, include negative reductions |
| Context | `05-context-cost` | Modeled weights, denied cost unavailable |
| Timing | `06-planning-latency`, `07-execution-latency`, `08-latency-breakdown` | n=30/workflow, exclusive stages, in-process |
| Security and recovery | `09-security-outcomes`, `10-recovery-outcomes` | Defined cases, incomplete auditing visible |
| Local capacity | `11-concurrency-throughput`, `12-concurrency-p95` | 60 HTTP reads/level, one machine |
| Regression | `13-test-progression` | Historical Task 01–05 counts, not invented growth |
| Browser timing | `14-browser-scripted-times`, `15-ui-presentation-probe` | Scripted elapsed time, tiny samples, no human-speed or reliable p95 claim |

Owner export checklist: resolve identity placeholders, keep all qualifications, add actual accessible repository/video links, export a readable PDF or presentation, review every slide and speaker note, then set the Drive link to viewable by evaluators. No deck or video has been uploaded by this task.
