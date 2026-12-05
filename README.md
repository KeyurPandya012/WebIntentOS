# WebIntentOS

**From User Intent to Verified Action**

SpectoV National Hackathon 2026 · Web Development · SNH-WD-05 · Individual submission.

An enterprise operations workspace designed to turn natural-language objectives into permission-checked workflows that change application state and verify their results. Traditional navigation and intent commands will share the same backend action handlers.

## Current status

Task 00 completed: research, requirements, architecture and repository initialization only. **There is no runnable application, seed generator, dependency lockfile or benchmark result yet.** Task 01 requires Project Manager authorization. Submission deadline: 6 December 2026; precise cutoff time is unverified.

## Documentation

| Document | Purpose |
| --- | --- |
| [Project charter](docs/PROJECT_CHARTER.md) | Scope, environment and decisions |
| [Requirements](docs/REQUIREMENTS.md) | Acceptance criteria and challenge traceability |
| [Competitor analysis](docs/COMPETITOR_ANALYSIS.md) | Official-source research and differentiation |
| [Architecture](docs/SYSTEM_ARCHITECTURE.md) | Boundaries, interfaces and diagrams |
| [Data model](docs/DATA_MODEL.md) | Entities, integrity and reproducible fixtures |
| [Workflow engine](docs/WORKFLOW_ENGINE_DESIGN.md) | State-space planning, execution and recovery |
| [Security](docs/SECURITY_DESIGN.md) | RBAC, approvals and threat controls |
| [Demonstration scenarios](docs/DEMO_SCENARIOS.md) | Ten end-to-end acceptance scenarios |
| [Evaluation plan](docs/EVALUATION_PLAN.md) | Fair comparison, metrics and targets |
| [Roadmap](docs/DEVELOPMENT_ROADMAP.md) | Tasks 01–06 and priorities |
| [Compliance](docs/HACKATHON_COMPLIANCE.md) | Official references and submission checklist |
| [AI disclosure](docs/AI_USE_DISCLOSURE.md) | Assistance, provenance and planned dependencies |
| [Completion report](docs/TASK_00_COMPLETION_REPORT.md) | Review handoff and validation evidence |

## Proposed stack and setup policy

React + TypeScript + Vite, Tailwind, shadcn/ui, Recharts and React Flow; FastAPI + Pydantic + SQLAlchemy + Alembic; SQLite for the portable demonstration. PostgreSQL portability is a design goal, not a tested claim. Pytest, Vitest and Playwright are planned verification tools. Docker is optional for local development.

Observed local runtime: Python 3.13.6, Node 24.16.0 and npm 11.13.0. Task 01 will create isolated environments, resolve compatible versions, install only necessary packages, and commit lockfiles. No install/start commands are provided for nonexistent code. `.env.example` defines a proposed configuration contract, not settings implemented by software.

All business records and payments will be synthetic. Refunds will update a simulation ledger only. Offline interpretation is the default; no paid provider is required. No deployment, remote repository or public submission was created in Task 00.
