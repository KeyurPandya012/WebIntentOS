# Project charter

Status: Task 00 design baseline, 5 December 2026 (Asia/Kolkata). Owner: individual participant; identity and registration details intentionally not collected. ChatGPT is the Project Manager/reviewer; Codex assists research and engineering. No subsequent task is authorized by this document.

## Purpose and scope

WebIntentOS — From User Intent to Verified Action — addresses the gap between business goals and enterprise menu structures. Target users are administrators, operations managers, support agents and analysts. The demonstration workspace covers dashboard analytics, orders/payments, products/inventory, customers/tickets, reports/exports and execution/audit history.

Success means users can complete the ten documented scenarios through both conventional UI controls and intent commands, with equivalent policy enforcement and verified results. The planner must change its route when context, permissions or action availability changes. Measured efficiency claims require the evaluation protocol; none exist today.

Task 00 includes environment inspection, external research, requirements, six architecture diagrams, data and security design, scenario specifications, evaluation methodology and the implementation backlog. It excludes product code, dependency installation, models, real payments, hosting, public publishing and Task 01 work.

## Environment evidence

Observed directly in `B:\SpectoVX` during this task:

| Inspection | Result |
| --- | --- |
| Existing files | Empty directory before initialization; no unrelated files overwritten |
| Instructions | No AGENTS.md found in workspace, B:\ or C:\; no existing workspace configuration |
| Git | 2.50.1.windows.1; initially no repository; new local main repository initialized |
| Python | 3.13.6 |
| Node / npm | 24.16.0 / 11.13.0 |
| Docker | CLI 29.9.2; Docker Desktop Linux named pipe unavailable; no usable engine verified |
| Logical CPUs | 16 reported by Python and .NET |
| RAM | 16,790,884,352 bytes total; 3,138,129,920 available at inspection (variable) |
| Workspace disk | 104,856,547,328 bytes total; 22,115,319,808 free at inspection |
| Installed Python metadata | FastAPI 0.128.0; Pydantic 2.12.5; SQLAlchemy 2.0.44; Pytest 9.2.0; psutil 7.0.0; Alembic absent |
| Configuration | Only matching environment variable name was NPM_CONFIG_OFFLINE; npm offline mode confirmed true |
| Local secrets | No workspace .env files existed; no secret values printed or global credential stores inspected |

CIM hardware queries were denied; a read-only Windows memory API query succeeded. One initial Python inspection command failed because of shell quoting; the corrected here-string command produced the resource figures above. Installed package metadata does not establish a tested compatible application environment. GPU was not inspected or required. No downloads were attempted.

## Decisions and assumptions

| ID | Decision / assumption | Rationale and follow-up |
| --- | --- | --- |
| ADR-01 | Modular monolith plus React SPA | One individual, short timeline; no service fleet, Redis or worker infrastructure |
| ADR-02 | Python 3.13 / Node 24 runtime baseline | Already present; isolated environments and exact dependency resolution in Task 01 |
| ADR-03 | SQLite, one API process, persisted resumable steps | Portable; serialize writes and use optimistic versions; no scale claim |
| ADR-04 | Offline structured interpreter is P0 | No paid service or downloaded model; bounded grammar and explicit unsupported-intent behavior |
| ADR-05 | Dijkstra over grounded application states | Explainable minimum non-negative cost within finite modeled transitions |
| ADR-06 | Shared action dispatch for UI and intent | Prevent policy drift and make fair outcome comparisons possible |
| ADR-07 | Synthetic single-organization operations | No private data, multitenancy or live financial integration |
| A-01 | Deadline is 6 December 2026 | Verified date, exact hour/timezone not published in reviewed pages; owner must verify |
| A-02 | Registration and eligibility are already handled by owner | Not verified; documentation does not certify eligibility |

## Dependency policy

Propose FastAPI 0.128.0, Pydantic 2.12.5 and SQLAlchemy 2.0.44 as available baseline candidates, with Pytest 9.2.0 for tests. These are observed versions, not vetted latest releases or final install pins. Alembic and an Argon2 implementation remain to be resolved.

Frontend major candidates: React 19, TypeScript 5, Tailwind 4, current compatible Vite, shadcn CLI/components, Recharts and `@xyflow/react`. Exact versions are unresolved because there is no package manifest/cache verification yet and npm is offline. Task 01 must check local cache, engines, peer requirements and licenses, choose a mutually compatible set and lock it; avoid guessing exact pins in Task 00. [Vite's documented runtime floor](https://vite.dev/guide/) is below the installed Node version, but build compatibility remains untested. Use Pydantic v2 APIs, consistent with [FastAPI migration guidance](https://fastapi.tiangolo.com/how-to/migrate-from-pydantic-v1-to-pydantic-v2/).

## Governance

Each task ends with files, checks, known gaps and a review report. Only the Project Manager may authorize the next task. P0 functionality precedes P1 differentiation and P2 enhancements. Owner must understand generated work and maintain AI/third-party disclosure. No remote push is authorized. Task 00 does not create a commit; a local initialized repository and reviewable working tree are sufficient.
