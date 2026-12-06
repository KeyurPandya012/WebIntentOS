<div align="center">
  <img src="docs/assets/branding/webintentos-wordmark.svg" width="480" alt="WebIntentOS product wordmark">

  <h1>WebIntentOS</h1>
  <p><strong>From User Intent to Verified Action</strong></p>
  <p>An intent-driven enterprise web platform for permission-aware planning, controlled business execution and independently verified results.</p>
  <p><strong><a href="https://webintentos-klb6.onrender.com">Live Demo</a></strong> · <a href="#system-architecture">Architecture</a> · <a href="#key-features">Features</a> · <a href="#benchmark-results">Benchmark Results</a> · <a href="#getting-started">Getting Started</a></p>
  <p>
    <a href="https://webintentos-klb6.onrender.com"><img src="https://img.shields.io/badge/Live_Demo-Render-2563eb?style=flat-square" alt="Live Demo on Render"></a>
    <img src="https://img.shields.io/badge/Regression_Tests-231_passed-15803d?style=flat-square" alt="231 regression tests passed">
    <img src="https://img.shields.io/badge/SpectoV-National_Hackathon_2026-172554?style=flat-square" alt="SpectoV National Hackathon 2026">
  </p>
  <p>
    <img src="https://img.shields.io/badge/React-19-149eca?style=flat-square" alt="React 19">
    <img src="https://img.shields.io/badge/TypeScript-5.9-3178c6?style=flat-square" alt="TypeScript 5.9">
    <img src="https://img.shields.io/badge/FastAPI-009688?style=flat-square" alt="FastAPI">
    <img src="https://img.shields.io/badge/Python-3.13-3776ab?style=flat-square" alt="Python 3.13">
    <img src="https://img.shields.io/badge/SQLite-003b57?style=flat-square" alt="SQLite">
    <img src="https://img.shields.io/badge/Docker-2496ed?style=flat-square" alt="Docker">
    <img src="https://img.shields.io/badge/Render-Free-262626?style=flat-square" alt="Render Free">
  </p>
</div>

![WebIntentOS enterprise dashboard with synthetic business summaries, payment outcomes and inventory alerts](docs/assets/screenshots/enterprise-dashboard.png)

*Actual deployed application: a connected operations workspace backed by an isolated synthetic business dataset.*

## Overview

WebIntentOS transforms supported natural-language business objectives into permission-aware, dynamically planned and independently verified application workflows. Users describe what they want to accomplish, review the proposed actions and execute them without manually navigating every application step.

The deployed product combines a conventional enterprise workspace with an Intent Command Center and Workflow Intelligence Studio. Its interpreter uses a bounded deterministic grammar; runtime interpretation does not use a generative language model.

Built for **SpectoV National Hackathon 2026**, Web Development track, challenge **SNH-WD-05**.

## Contents

[Live Demo & Demo Accounts](#live-demo--demo-accounts) · [Problem Statement](#problem-statement) · [Our Solution](#our-solution) · [Key Features](#key-features) · [Application Showcase](#application-showcase) · [How It Works](#how-it-works) · [System Architecture](#system-architecture) · [Workflow Planning](#workflow-planning) · [Security and Reliability](#security-and-reliability) · [Technology Stack](#technology-stack) · [Business Use Cases](#business-use-cases) · [Benchmark Results](#benchmark-results) · [Business Value](#business-value) · [Getting Started](#getting-started) · [Deployment](#deployment) · [Project Structure](#project-structure) · [Limitations and Future Roadmap](#limitations-and-future-roadmap) · [Author and Acknowledgments](#author-and-acknowledgments)

## Live Demo & Demo Accounts

### [Open WebIntentOS →](https://webintentos-klb6.onrender.com)

**No registration or local installation is required.** Use the Analyst account below for general exploration. The React frontend and FastAPI backend are hosted together under one HTTPS origin.

| Account role | Login email | Public demo password | Available capabilities |
| --- | --- | --- | --- |
| Analyst (recommended) | `analyst.a@webintent.example` | `aMkHQsDt8GVZYhV0dswkeZNJRcdvgHcI` | View dashboard, orders, payments, products and inventory; compare products, find low stock and generate/export bounded reports. No customer/ticket detail, refunds, assignment or account management. |

This password is intentionally public and dedicated to the isolated synthetic demo. Operations Manager and Support Agent credentials remain private for authorized judge walkthroughs. Operations Managers can perform confirmed **simulated refunds and ticket assignments**; those capabilities are not granted to the public Analyst account. Administrator login is disabled in the public demo.

### Quick visitor guide

1. [Open the live website](https://webintentos-klb6.onrender.com).
2. Sign in with the public Analyst email and password above.
3. Open the Intent Command Center using **Business objective** at the top of the workspace.
4. Enter one of these supported commands:

   - `Compare SKU-001, SKU-002 and SKU-003`
   - `Show products below their reorder point`
   - `Export November 2026 net receipts report as CSV`

5. Choose **Plan objective** and inspect the generated workflow.
6. Choose **Execute workflow** to run the permitted actions.
7. Review the verified result; use **Inspect in Studio** for action-level evidence. Sign out when finished.

**Shared public demo:** all customer, order and payment records are synthetic; financial operations are simulations only. Administrative access is restricted. Visitors sharing the Analyst login can see that account's workflow history and generated reports. Authorized elevated demo users may change permitted synthetic records, affecting later walkthroughs. Do not enter confidential or personal information. Shared login throttling or free-hosting quotas can temporarily affect access.

**Render Free may take time to wake after inactivity.** Sessions, generated artifacts, demonstration changes, workflow history, audit and idempotency records may reset after sleep, restart or redeployment. A missing demo database is safely initialized with fresh synthetic records; storage is not permanent. The fixture business clock is **5 December 2026, 12:00 Asia/Kolkata**. [Public access policy and safeguards](docs/PUBLIC_DEMO_ACCESS.md).

## Problem Statement

Enterprise applications often require users to understand menus, locate records across modules and reconstruct the sequence needed to complete a business objective. Investigating a failed customer payment can involve finding an order, locating its payment and inspecting stored failure evidence. Search retrieves records, but completing a workflow also requires permission checks, accountability and proof that the intended result occurred.

## Our Solution

WebIntentOS interprets a supported objective into a structured goal, resolves scoped entities and validates trusted application context. A dynamic planner selects eligible registered actions; the execution gateway rechecks authorization, versions and any required confirmation before dispatch. An independent verifier reads persisted state to test the outcome, and the interface separately acknowledges the rendered result.

The result is an application that carries out authorized business operations and exposes their evidence. Workflow, artifact and audit records persist in the local database; the public Free demo retains them only for that ephemeral database's lifetime.

## Key Features

| Capability | Implemented behavior |
| --- | --- |
| **Intent Command Center** | Supported business objectives, structured previews, scoped entity resolution, ambiguity clarification and role-aware command suggestions |
| **Dynamic Workflow Planner** | Bounded Dijkstra state-space search, non-negative modeled costs, permission-aware transitions and validated context reuse |
| **Workflow Intelligence Studio** | Actual sequential plan graph, interactive step inspector, action inputs/outputs, verification evidence, failed attempts and recovery details |
| **Enterprise Business Modules** | Dashboard, orders, payments, products, inventory, customers, support, reports, actor-owned workflow history and audit views |
| **Secure Business Execution** | Role/resource policy, exact sensitive-action confirmation, idempotency, transactional writes, optimistic concurrency and fresh-state verification |
| **Professional User Experience** | Responsive layout, data-driven summaries, manual business controls, search/filtering, interactive results, CSV export and keyboard/focus improvements |

## Application Showcase

These are genuine captures of the **deployed HTTPS application**, using synthetic data. Click an image to inspect it at full resolution. The [asset provenance index](docs/assets/README.md) identifies each original capture; original evidence is preserved.

<table>
  <tr>
    <td width="50%"><img src="docs/assets/screenshots/intent-product-comparison.png" alt="Intent Command Center with verified product comparison and validated-context plan"><br><strong>Intent and context.</strong> A supported comparison objective uses validated product context to reduce modeled work.</td>
    <td width="50%"><img src="docs/assets/screenshots/payment-investigation.png" alt="Verified failed-payment investigation showing the recorded payment failure reason"><br><strong>Payment investigation.</strong> The workflow retrieves the stored failure reason and verifies its result.</td>
  </tr>
  <tr>
    <td><img src="docs/assets/screenshots/workflow-studio-trust.png" alt="Workflow Intelligence Studio with sequential actions, selected step inspector and Trust and Reliability evidence"><br><strong>Studio, inspector and trust.</strong> Inspect registered actions, observed state and action-level evidence.</td>
    <td><img src="docs/assets/screenshots/customer-clarification.png" alt="Customer clarification interface showing authorized candidates for an ambiguous customer name"><br><strong>Clarification.</strong> Ambiguous customer names require an explicit authorized choice.</td>
  </tr>
  <tr>
    <td><img src="docs/assets/screenshots/refund-confirmation.png" alt="Exact confirmation dialog for an INR 500 synthetic refund with bound payment and reason"><br><strong>Controlled simulation.</strong> A sensitive synthetic refund pauses for exact confirmation.</td>
    <td><img src="docs/assets/screenshots/net-receipts-report.png" alt="November net-receipts report generated from actual synthetic payment and refund records"><br><strong>Reports.</strong> Generate bounded net-receipts results and download an actual CSV artifact.</td>
  </tr>
  <tr>
    <td colspan="2"><img src="docs/assets/screenshots/execution-history.png" alt="Actor-owned execution history with persisted workflow outcomes"><br><strong>Execution history.</strong> Reopen recorded workflows and inspect their outcomes within the database lifetime.</td>
  </tr>
</table>

## How It Works

1. Describe a supported business objective.
2. The deterministic interpreter identifies its intent and parameters.
3. The resolver finds relevant entities within the authenticated user's scope.
4. The server validates current application state and reusable context.
5. The planner searches for a feasible minimum modeled-cost workflow.
6. The gateway checks current permissions, versions and required approvals.
7. Registered handlers execute against business data.
8. Independent verification checks observed persisted outcomes.
9. The interface presents the result and acknowledges matching rendered effects.
10. Execution, verification and audit evidence are recorded.

```mermaid
flowchart TD
    Objective[Business objective] --> Resolve{Supported and unambiguous?}
    Resolve -->|Ambiguous| Clarify[User chooses scoped entity]
    Clarify --> Resolve
    Resolve -->|Unsupported| Stop[Explain and stop]
    Resolve -->|Yes| Plan[Validate context and plan]
    Plan --> Gate{Authorized and current?}
    Gate -->|Denied| Stop
    Gate -->|Approval needed| Confirm[Exact user confirmation]
    Confirm --> Gate
    Gate -->|Ready| Execute[Dispatch registered action]
    Execute --> Verify{Fresh postconditions hold?}
    Verify -->|Yes| Present[Present and acknowledge result]
    Present --> History[Record execution evidence]
    Execute -->|Failure| Recover{Safe recovery available?}
    Verify -->|No| Recover
    Recover -->|Bounded retry or replan| Plan
    Recover -->|Unsafe or exhausted| Partial[Stop with failure or partial evidence]
    Partial --> History
```

A committed write is reconciled before any retry. Business verification and browser presentation have separate statuses, so a lost screen update does not justify repeating a financial simulation.

## System Architecture

```mermaid
flowchart TD
    subgraph Browser[Browser]
        UI[React enterprise workspace]
    end
    subgraph Service[Single Docker service on Render Free]
        API[FastAPI session and CSRF boundary]
        Interpreter[Deterministic intent interpreter]
        Resolver[Scoped entity resolver]
        State[Trusted state registry]
        Planner[Permission-aware Dijkstra planner]
        Registry[Registered action definitions]
        Gateway[Approval and authorization gateway]
        Engine[Sequential execution engine]
        Business[Business action handlers]
        DB[(SQLite synthetic database)]
        Verifier[Independent fresh-state verifier]
        History[Workflow and audit history]
        API --> Interpreter --> Resolver --> State --> Planner
        Registry --> Planner
        Planner --> Gateway --> Engine --> Business --> DB
        Registry --> Gateway
        Engine --> Verifier
        Verifier --> DB
        Engine --> History
        History --> DB
    end
    UI -->|Same-origin HTTPS JSON API| API
    UI -->|Manual controls through shared gateway| API
    API --> Gateway
    Verifier -->|Typed result and allowed UI effects| API
    API -->|JSON result| UI
    UI -->|Rendered-result acknowledgment| API
```

The built React assets are served by FastAPI. Planning never grants write authority: the shared gateway checks current server policy again at execution. There are no distributed workers, external AI models or payment services in the runtime. See the [implemented architecture](docs/RELEASE_ARCHITECTURE.md) for source boundaries and persistence details.

## Workflow Planning

The planner operates over **S**, finite application states; **A**, registered grounded actions; **T**, valid state transitions; **C**, non-negative modeled action costs; and **G**, goal predicates. Dijkstra search returns the minimum-cost feasible sequence within the modeled state/depth bounds, subject to permissions and preconditions.

$$C(\pi) = \sum_{i=1}^{n} C(a_i)$$

The search is bounded to **5,000 states, 12 actions and 500 ms**. Exhaustion returns an explicit bounded-search outcome. Modeled cost is an operation weight, not latency, monetary cost or measured user clicks; global optimality outside this evaluated model is not claimed.

| Same product-comparison objective | Modeled cost |
| --- | ---: |
| Start from dashboard | 5 |
| Reuse current, validated actor-owned Products context | 2 |
| Reduction in this modeled example | **60%** |

![Measured product-comparison modeled cost for dashboard, validated and invalidated contexts](benchmarks/charts/05-context-cost.png)

*Measured context experiment: stale, missing or corrupt context requires retrieval; a changed permission denies planning. [Source observations](benchmarks/results/context_planning.json).*

## Security and Reliability

| Boundary | Safeguards |
| --- | --- |
| Authentication | Argon2 password hashes; HttpOnly cookie sessions; Secure cookies on the HTTPS deployment |
| Request integrity | Exact Origin and per-session CSRF checks; strict typed action schemas |
| Authorization | Server-side role and resource scope, scoped entity lookup and fresh checks at dispatch |
| Sensitive execution | Approval bound to the exact action, payload and version; one-use confirmation for supported sensitive actions |
| Business consistency | Transactional mutation/evidence commits, persisted idempotency and optimistic version checks |
| Verification | Fresh database postconditions separate from browser-rendering acknowledgment |
| Failure handling | At most two retries and two replans; committed outcomes reconciled before retry; failed attempts retained |
| Accountability | Actor-owned history, action evidence and audits; correlated rejection auditing remains incomplete |

In a local or durable-storage deployment, evidence and idempotency survive process restarts with the database. **Render Free has ephemeral storage**, so these guarantees end when that database is lost. Audit records are not claimed to be tamper-proof, and no enterprise security certification is claimed. [Security design](docs/SECURITY_DESIGN.md) · [Validation and scope](docs/SECURITY_VALIDATION.md).

## Technology Stack

| Layer | Actual technologies |
| --- | --- |
| Frontend | React 19, TypeScript 5.9, Vite 7, Lucide icons, native CSS |
| Backend | Python 3.13, FastAPI, Pydantic/settings, Uvicorn |
| Database and ORM | SQLite, SQLAlchemy 2 |
| Database migrations | Alembic |
| Workflow planning | Python state registry, action registry and bounded heap-based Dijkstra search |
| Authentication and security | Argon2 via argon2-cffi, server-side sessions, CSRF, role/resource policy |
| API communication | Browser Fetch API, typed JSON contracts; HTTPX in verification tooling |
| Testing | pytest, Vitest, Testing Library, jsdom, Playwright with Microsoft Edge |
| Benchmarking | Python/Node harnesses, JSON/CSV observations, independent bounded graph and SQL oracles |
| Visualization | Native CSS workflow graph and dashboard graphics; Matplotlib/NumPy for offline benchmark charts; Mermaid documentation |
| Containerization | Docker multi-stage build |
| Cloud hosting | Render Free, single-origin HTTPS |
| Version control | Git and GitHub |

[Dependency versions and licenses](docs/DEPENDENCIES.md) · [Python lockfile](backend/requirements.lock.txt) · [Frontend lockfile](frontend/package-lock.json).

## Business Use Cases

Paste these supported commands into **Business objective**, choose **Plan objective**, inspect the steps and choose **Execute workflow**. Roles below are demonstrated permitted accounts, not an exhaustive policy matrix.

| Use case | Exact supported command | Demonstration role | Outcome |
| --- | --- | --- | --- |
| Failed-payment investigation | `Find why the payment for ORD-0101 failed` | Operations Manager | Stored failure reason and verified payment result |
| Product comparison | `Compare SKU-001, SKU-002 and SKU-003` | Analyst / Operations Manager | Actual price and available-stock comparison |
| Low-stock detection | `Show products below their reorder point` | Analyst / Operations Manager | Scoped low-stock result including SKU-004 |
| Monthly net receipts | `Export November 2026 net receipts report as CSV` | Analyst | Bounded report and CSV artifact |
| Scoped ticket lookup | `Open my unresolved tickets for customer CUS-007` | Support Agent | Assigned tickets within authorized scope |
| Ambiguous customer | `Show Asha Demo's tickets` | Operations Manager | Explicit choice between authorized candidates |
| Refund simulation | `Simulate a refund of INR 500 for PAY-0102 because of a damaged item` | Operations Manager | Exact approval followed by a **simulation-only** ledger entry |
| Ticket assignment | `Assign TKT-002 to support agent B` | Operations Manager | Verified assignee change with version protection |

An Analyst requesting a refund is denied. Shared demo writes affect later walkthroughs until the ephemeral database resets. [Supported walkthrough](docs/QUICK_DEMO_COMMANDS.md).

## Benchmark Results

Measured on **5 December 2026** using fixed synthetic fixtures and the unchanged evaluated application. Results below describe a controlled engineering benchmark, rather than a human usability study or a cloud performance test.

| Metric | Result |
| --- | ---: |
| Intent recognition accuracy | **70% (21/30)** |
| Parameter exact match | **83.33% (25/30)** |
| Scripted UI goal completion | **54/54** |
| Traditional manual interactions | **111** |
| Intent-based interactions | **96** |
| Aggregate interaction reduction | **13.51%** |
| Median paired interaction reduction | **0%** |
| Optimal returned plans | **60/60** |
| Bounded planner evaluation cases | **129** |
| Forbidden requests blocked | **17/17** |
| Correlated rejection audits | **3/17** |
| Recoverable faults recovered | **5/5** |
| Business integrity checks | **21/21** |
| False successes in integrity evaluation | **0** |
| Regression tests passed | **231**: 199 backend + 22 frontend + 10 browser |

The deterministic interpreter has bounded language coverage. The same development agent authored the post-development corpus and froze labels before execution; it is not an independent pre-development held-out corpus. All interaction trials were scripted, with **zero human participants**. The 90% recognition, 85% parameter accuracy and 30% median interaction-reduction targets were missed. Some simple flows require more intent interactions than manual ones. Returned-plan optimality covers the **60 returned plans**, with no-path and budget-exhaustion outcomes retained among all 129 cases. Rejection auditing remains partial.

### Latency and concurrency

API request-sequence p95 ranged from **365.59–889.00 ms**, with **30 samples for each of eight workflows** in a warmed local in-process harness. Authentication, fixture setup, human time and browser presentation are excluded. These are not public-cloud latency measurements.

| Concurrent local HTTP clients | Read requests | p95 latency | Failures |
| ---: | ---: | ---: | ---: |
| 1 | 60 | 22.29 ms | 0 |
| 5 | 60 | 96.12 ms | 0 |
| 10 | 60 | 207.83 ms | 0 |
| 20 | 60 | 412.66 ms | 0 |

All **240 local HTTP reads** completed; the 20-client p95 exceeded the proposed 300 ms target. [Latency observations](benchmarks/results/latency_summary.json) · [Load observations](benchmarks/results/concurrency_resources.json).

### Measured visualizations

<table>
  <tr>
    <td width="50%"><img src="benchmarks/charts/03-interaction-counts.png" alt="Measured manual versus intent interaction counts by scenario"><br><strong>Interaction counts.</strong> Gains and regressions across the scripted scenarios remain visible.</td>
    <td width="50%"><img src="benchmarks/charts/02-recognition-parameters.png" alt="Measured intent recognition and parameter extraction results"><br><strong>Interpretation.</strong> Recognition and parameter accuracy include the missed targets.</td>
  </tr>
  <tr>
    <td><img src="benchmarks/charts/07-execution-latency.png" alt="Measured API execution latency across eight benchmark workflows"><br><strong>Execution latency.</strong> Local request-sequence measurements, excluding human and browser time.</td>
    <td><img src="benchmarks/charts/09-security-outcomes.png" alt="Security benchmark with blocked forbidden requests and incomplete correlated rejection auditing"><br><strong>Security outcomes.</strong> Blocking and correlated rejection auditing are separate measures.</td>
  </tr>
  <tr>
    <td colspan="2"><img src="benchmarks/charts/10-recovery-outcomes.png" alt="Measured recoverable faults and permanent safe-stop outcomes"><br><strong>Recovery.</strong> Recoverable faults and permanent safe stops retain their distinct denominators.</td>
  </tr>
</table>

Together with the context-cost chart above, these six figures are existing measured artifacts. [All fifteen PNG/SVG chart pairs](benchmarks/charts) · [Full benchmark report](docs/BENCHMARK_RESULTS.md) · [Evaluation summary](docs/FINAL_EVALUATION_SUMMARY.md) · [Reproduction instructions](benchmarks/README.md) · [Raw observations](benchmarks/raw) · [Result tables](benchmarks/results) · [Evaluation limitations](docs/KNOWN_LIMITATIONS.md).

### Deployment validation

Separate deployment suites passed **38 Free-profile checks**, **22 persistent-profile checks** and **54 live browser checks**. These counts are reported separately from the 231-test regression suite and the 54 scripted evaluation goals; they are not a deduplicated combined test total. Actual live checks covered HTTPS, three role logins, records, context-sensitive planning, protected simulation, reports, Studio/history, role denial and responsive layout. A real service restart demonstrated data loss, safe fixture recovery and session invalidation. [Deployment guide and verification context](docs/RENDER_FREE_DEMO.md).

## Business Value

The demonstrated workflows address e-commerce operations, inventory review, customer support and business reporting. The same pattern—structured objectives, policy-aware planning and verified actions—could inform ERP tools, analytics workspaces and internal dashboards. These are potential application areas; no commercial organization deployment or measured business ROI is claimed.

## Getting Started

**[Open the live application](https://webintentos-klb6.onrender.com)** without installing anything. Use an authorized demonstration account and begin with a read-only command from the examples above.

For development:

```sh
git clone https://github.com/KeyurPandya012/WebIntentOS.git
```

Follow the [developer setup guide](docs/DEVELOPER_SETUP.md) for verified Windows prerequisites, installation, safe initialization, local startup and testing.

## Deployment

The [live website](https://webintentos-klb6.onrender.com) uses a multi-stage Docker build: Vite produces the React frontend, and FastAPI serves those static assets and the API from one HTTPS origin. A single API worker uses an isolated synthetic SQLite database on **Render Free**.

The free-demo profile automatically initializes a missing synthetic database and preserves an existing recognized one. Free storage is temporary; cold starts and resets can affect access and retained records. A separate persistent profile retains explicit durable-mount and first-initialization requirements for suitable environments. It is available as configuration, not a claim of persistent storage on the live Free instance. [Free deployment guide](docs/RENDER_FREE_DEMO.md) · [Persistent deployment guide](docs/DEPLOYMENT.md).

## Project Structure

```text
WebIntentOS/
├── backend/
│   ├── app/              # API, auth, intents, planner, actions and execution
│   ├── migrations/       # Alembic schema history
│   └── tests/            # Backend, security and integrity regression
├── frontend/
│   ├── src/              # Enterprise workspace, Studio and UI tests
│   └── e2e/              # Playwright browser regression
├── deploy/               # Container bootstrap, profiles and deployment checks
├── benchmarks/           # Datasets, raw observations, results and 15 chart pairs
├── docs/
│   └── assets/           # Public wordmark, selected captures and provenance
├── scripts/              # Setup, migration, seed, launch and verification tools
└── submission/           # Presentation assets, diagrams and dependency notices
```

## Limitations and Future Roadmap

Current boundaries include bounded language interpretation, recognition/parameter accuracy below original targets, modest measured interaction savings, incomplete rejection auditing, single-node synchronous execution, SQLite write constraints and ephemeral public storage. Process-local throttling, cooperative deadlines, actor-owned history, capped reads and incomplete formal accessibility certification also remain. Public HTTPS functionality has been verified; enterprise capacity, comprehensive accessibility and production backup/restore operations have not been established. [Detailed evaluation-era limitations](docs/KNOWN_LIMITATIONS.md) · [Current deployment limits](docs/RENDER_FREE_DEMO.md).

**Future improvements, not current functionality:** broader independently evaluated intent coverage; optional grounded language-model interpretation behind strict contracts; richer workflow optimization; PostgreSQL persistence; asynchronous/distributed execution; expanded authorization-aware rejection audits; accessibility review; and larger independent usability studies. Language coverage and audit gaps should be addressed before broader capability claims.

## Author and Acknowledgments

**[Keyur Pandya](https://github.com/KeyurPandya012)**<br>
M.Sc. Data Science · Dhirubhai Ambani University

Created for **SpectoV National Hackathon 2026**, **Web Development**, challenge **SNH-WD-05**.

OpenAI Codex assisted implementation, testing, evaluation and documentation. Screenshots are genuine application captures, benchmark charts derive from measured data, and the public wordmark is an original code-authored vector. Historical development records remain available for transparency. [AI-use disclosure](docs/AI_USE_DISCLOSURE.md) · [Third-party notices](docs/THIRD_PARTY_NOTICES.md).

No open-source license has been assigned to the original project; upstream dependencies retain their respective license terms.
