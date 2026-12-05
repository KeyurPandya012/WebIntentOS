# Implemented release architecture

This document describes the implemented application at 57364f1. `SYSTEM_ARCHITECTURE.md` preserves the original Task 00 design, including future concepts; it is not the current implementation inventory. No optional LLM adapter exists in the released runtime.

![Implemented components](../submission/diagrams/architecture.svg)

| Boundary | Actual source | Responsibility |
| --- | --- | --- |
| Enterprise SPA | `frontend/src` | Manual controls, objective entry, plan review, Studio, Trust, observed UI effects |
| API / auth | `backend/app/api`, `backend/app/auth` | Session, Origin/CSRF, trusted role, current resource scope and typed request boundary |
| Interpretation / resolution | `backend/app/intent` | Deterministic grammar, typed goals/parameters, scoped lookup and clarification |
| State / planning | `backend/app/planner` | Grounded actions, preconditions/effects, bounded Dijkstra and modeled nonnegative cost |
| Registered actions | `backend/app/actions` | Fixed trusted handler set, typed artifacts and expected effects |
| Execution | `backend/app/execution` | Persistent steps, approvals, idempotency, transaction boundaries, fresh verification and bounded recovery |
| Persistence | `backend/app/db`, `backend/migrations` | SQLite constraints, users/roles, business records, artifacts, history and audits |

![Objective-to-result sequence](../submission/diagrams/workflow.svg)

The API authenticates the actor before interpreting the objective. The resolver and starting-state builder scope all facts to that actor. The planner prunes unauthorized/inapplicable actions. Planning itself does not grant write authority. At execution the shared dispatcher rechecks current policy, versions and approvals. Sensitive writes run with SQLite transaction serialization and commit business mutation with its durable execution/audit evidence.

Verification compares expected typed effects to fresh persisted data. A valid business result can remain presentation-pending. The frontend applies allowlisted effects and acknowledges only the matching rendered result. History and artifacts remain actor-owned. Manual workflows use the same planner/registered dispatch path, not an alternate write API.

Model cost 5 from dashboard versus 2 from validated actor-owned Products context is a worked example, not a wall-clock or click-count guarantee. Search is bounded to 5,000 states, depth 12 and 500 ms. Execution is sequential and synchronous with cooperative deadlines, bounded retries and replans. SQLite is the single-node persistence boundary. Process-local throttling and partial rejection auditing remain limitations.

All runtime records/artifacts persist in SQLite. There is no browser-driving agent, arbitrary command execution, external model, vector database or payment gateway in the app. Tests and benchmarks contain isolated fixture hooks, but the native recording launcher uses the normal `app.main:create_app` factory without them. The production archive excludes those test/benchmark fixture modules.
