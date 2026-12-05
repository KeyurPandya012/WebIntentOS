# System architecture

Historical Task 00 design proposal. For implemented release components and actual module paths, read [RELEASE_ARCHITECTURE.md](RELEASE_ARCHITECTURE.md). The optional LLM concept below was not implemented; the released interpreter is deterministic and offline.

Proposed architecture; no modules below have been implemented. One React SPA and one FastAPI modular monolith share one SQLite database. A single API process is the MVP execution boundary. No autonomous browser, arbitrary code tool, microservices or external payment provider is part of runtime execution.

## 1. High-level system

```mermaid
flowchart TD
    User[Business user] --> SPA[React workspace: manual controls and intent bar]
    SPA --> API[FastAPI authenticated API]
    API --> Policy[Authorization and confirmation gateway]
    API --> Intent[Interpreter and entity resolver]
    Intent --> State[Application state registry]
    State --> Planner[Permission-aware Dijkstra planner]
    Planner --> Registry[Typed action registry]
    Planner --> Executor[Persisted workflow executor]
    Policy --> Executor
    Executor --> Dispatch[Shared action dispatcher]
    API --> Dispatch
    Dispatch --> Business[Orders, inventory, support and reports]
    Business --> DB[(SQLite)]
    Executor --> Verify[State verifier and recovery]
    Verify --> DB
    Executor --> Audit[Execution and audit persistence]
    Audit --> DB
    Executor --> Effects[Allowlisted UI effects]
    Effects --> SPA
    Intent -. optional validated adapter .-> LLM[Configurable LLM provider]
```

## Module boundaries

Proposed directories: `frontend/src/{app,features,components,api}`, `backend/app/{api,auth,domain,intent,planner,actions,execution,audit,db}`, `backend/migrations`, `backend/tests`, `frontend/src/**/*.test.ts`, `tests/e2e`, `benchmarks`. These are future paths, not scaffolded empty modules.

| Boundary | Owns | Interface / restriction |
| --- | --- | --- |
| API/auth | Session, CSRF, request validation, actor | Supplies trusted ActorContext; ignores client-supplied role |
| Intent | Text -> typed objective; entity lookup | `interpret(text, context) -> IntentDraft`; no write access |
| State | Scoped facts and versions | `snapshot(actor, objective, ui) -> PlanningState`; no secrets |
| Registry | Action schemas, predicates and effects | Static code registration; never model-provided handlers |
| Planner | Grounding, policy pruning, minimum-cost search | `plan(objective, state, actor) -> PlanResult`; no side effects |
| Dispatcher/domain | Authoritative reads/writes and invariants | `dispatch(action_id, args, actor, idempotency_key, approval)` |
| Executor | Durable step progression and retries | Calls dispatcher; does not bypass domain policy |
| Verification/recovery | Observed predicates and reconciliation | `verify(step, fresh_state)`; bounded replanning |
| Audit | Sanitized attempt and transition history | Transaction participant; fail closed on write audit failure |
| Frontend adapter | Apply typed route/filter/result effects | Fixed route enum and validated IDs; no script evaluation |

## Contracts

All IDs are opaque UUIDs internally, with stable human-readable fixture codes. API errors use `{code, message, field_errors, execution_id, correlation_id}` without raw exceptions. Times use ISO-8601 offsets; persisted timestamps are UTC. Amounts are `{amount_minor: integer, currency: "INR"}`.

`IntentDraft`: schema version, intent enum, entity candidates, parameters, unresolved fields, source (`offline|llm`), original text. An optional confidence field is diagnostic only; ambiguity is determined by required fields and candidate cardinality, not a trusted probability threshold.

`PlanResult`: execution/plan ID, immutable plan revision, snapshot versions, goal predicates, ordered grounded actions, declared costs, permission decisions, approval requirements, estimated versus observed fields, and `ready|clarification_required|denied|no_path|budget_exceeded` status.

`ActionResult`: step ID, typed output reference, affected resource IDs/versions, verification evidence, sanitized before/after diff and UI effects. UI effects are `navigate(route_enum, params)`, `set_filters(schema)`, `select(ids)`, `show_result(result_id)`. UI effects cannot authorize backend operations.

## 2. Intent-to-action sequence

```mermaid
sequenceDiagram
    actor U as User
    participant UI as React
    participant API as API/Auth
    participant IR as Interpreter/Resolver
    participant P as State/Planner
    participant E as Executor/Dispatcher
    participant DB as Database
    U->>UI: Submit objective
    UI->>API: POST intents with validated UI context
    API->>IR: Text and trusted actor
    IR->>DB: Scoped entity lookup
    IR->>P: Typed objective
    P->>DB: Read facts and versions
    P-->>UI: Plan or clarification
    U->>UI: Execute and approve sensitive step if needed
    UI->>API: POST execute / approval
    API->>E: Authenticated dispatch
    E->>DB: Recheck policy, versions, preconditions
    E->>DB: Commit domain result, step and audit atomically
    E->>DB: Verify fresh persisted state
    E-->>UI: Poll response with result and UI effects
    UI->>UI: Apply effects and render result
    UI->>API: Acknowledge observed UI state
    API-->>UI: Verified business and UI statuses
```

## 6. Frontend/backend communication

Diagram numbering follows the task's six requested views; permission and recovery diagrams are in their design documents and the ERD is in DATA_MODEL.md.

```mermaid
flowchart LR
    Controls[Manual controls] --> Client[Typed fetch client with CSRF]
    IntentBar[Intent and clarification UI] --> Client
    Client --> Routes[Versioned REST API]
    Routes --> Dispatcher[Shared policy-aware dispatcher]
    Routes --> Workflows[Plan and execution services]
    Workflows --> Dispatcher
    Dispatcher --> Store[(Domain and audit state)]
    Workflows --> Poll[GET execution status: cursor and revision]
    Poll --> UI[Graph, text timeline and result panels]
    UI --> Ack[POST UI-effect acknowledgement]
    Ack --> Routes
```

Proposed endpoints: `POST /api/v1/auth/login`, `/logout`; `GET /me`; `POST /intents`, `/intents/{id}/clarifications`; `POST /plans/{id}/execute`; `GET /executions/{id}?after_seq=N`; `POST /executions/{id}/ui-ack`, `/resume`, `/cancel`; `POST /approvals/{id}/decision`; `POST /actions/{registered_id}` for manual actions; scoped `GET /products`, `/orders`, `/payments`, `/customers`, `/tickets`, `/reports`, `/audit`; authenticated `/reports/{id}/download`. Every endpoint is a proposed contract requiring implementation and tests.

MVP polling every 500ms while active, slowing to 2s after 10s, stops on terminal state; conditional revision/cursor avoids duplicate effects. Long human waits do not hold a transaction. Bounded chunks execute under a database lease; a status/resume request may advance unfinished work. On restart, reconcile running steps by durable idempotency records before resuming. Single-process execution avoids a separate worker but does not guarantee background progress when no requests arrive. UI explicitly offers resume.

Session cookies require `credentials: include`, exact configured development origin and CSRF token headers. Production should serve SPA/API under one HTTPS origin. No hosting provider is selected. Status endpoints always authorize the actor; UI polling is not a permission bypass. Cancellation stops at the next step boundary and preserves already committed changes.
