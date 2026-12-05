# Data model and synthetic data strategy

Proposed SQLAlchemy relational schema; migrations and generator are future work. Portable logical UUID IDs (UUID types or normalized string representation), UTC timestamps, explicit string status checks and integer minor-unit money. Do not depend on SQLite permissive typing, JSON queries or database-specific enums. Use foreign-key enforcement on every SQLite connection and explicit transactions.

## 5. Entity relationships

```mermaid
erDiagram
    ROLE ||--o{ USER : grants
    USER ||--o{ SESSION : authenticates
    CUSTOMER ||--o{ SALES_ORDER : places
    SALES_ORDER ||--|{ ORDER_ITEM : contains
    PRODUCT ||--o{ ORDER_ITEM : referenced_by
    PRODUCT ||--|| INVENTORY : stocked_as
    SALES_ORDER ||--o{ PAYMENT : has_attempts
    PAYMENT ||--o{ REFUND : simulated_refunds
    CUSTOMER ||--o{ SUPPORT_TICKET : opens
    SALES_ORDER o|--o{ SUPPORT_TICKET : relates_to
    USER o|--o{ SUPPORT_TICKET : assigned_to
    USER ||--o{ INTENT_REQUEST : submits
    INTENT_REQUEST o|--o{ WORKFLOW_EXECUTION : initiates
    USER ||--o{ WORKFLOW_EXECUTION : owns
    WORKFLOW_EXECUTION ||--o{ WORKFLOW_STEP : contains
    WORKFLOW_STEP ||--o{ STEP_ATTEMPT : attempts
    WORKFLOW_EXECUTION ||--o{ APPROVAL_REQUEST : requests
    USER ||--o{ APPROVAL_REQUEST : confirms
    WORKFLOW_EXECUTION o|--o{ ACTION_AUDIT_LOG : records
    USER o|--o{ ACTION_AUDIT_LOG : attributed_to
    WORKFLOW_STEP o|--o{ IDEMPOTENCY_RECORD : deduplicates
    USER ||--o{ REPORT_ARTIFACT : owns
    WORKFLOW_EXECUTION o|--o{ REPORT_ARTIFACT : produces
```

## Tables, constraints and indexes

All mutable domain records carry `created_at`, `updated_at`, and integer `version`. Financial/history rows are never cascade-deleted during normal use. FK indexes are explicit where query patterns require them. JSON fields hold versioned, schema-validated envelopes only; business money and relationships remain relational.

| Entity | Important fields | Constraints / indexes |
| --- | --- | --- |
| roles | id, code, display_name | Unique code in administrator, operations_manager, support_agent, analyst; code-owned permission map |
| users | id, role_id, email_normalized, password_hash, active | Unique normalized email; FK role; index role_id |
| sessions | id, user_id, token_hash, csrf_hash, expires_at, revoked_at | Unique token_hash; index user_id/expiry; never store raw tokens |
| customers | id, code, name, email, region | Unique fixture code/email; synthetic `.example` email domain; index name/code |
| products | id, sku, name, category, price_minor, currency, active | Unique sku; price >=0; index category/active |
| inventory | product_id PK/FK, on_hand, reserved, reorder_point, version | on_hand >= reserved >=0; reorder_point >=0; available derived, not separately mutable |
| sales_orders | id, code, customer_id, status, total_minor, currency, placed_at | Unique code; total >=0; index customer_id and placed_at/status |
| order_items | id, order_id, product_id, quantity, unit_price_minor | quantity >0; price >=0; unique order_id/product_id; FK indexes; immutable price snapshot |
| payments | id, code, order_id, status, amount_minor, currency, failure_code, attempted_at | Amount >0; checked statuses pending/failed/captured; index order_id and status/attempted_at |
| refunds | id, payment_id, amount_minor, currency, status, reason, execution_id | Simulation-only status; positive amount; payment index; unique originating action/idempotency link |
| support_tickets | id, code, customer_id, order_id nullable, assignee_id nullable, status, priority, subject | Unique code; enum checks; index assignee_id/status and customer_id; ensure linked order belongs to customer |
| intent_requests | id, actor_id, text_redacted, schema_version, draft_json, clarification_json, status | Actor/time index; preserve clarification revisions and candidate IDs |
| workflow_executions | id, intent_request_id nullable, actor_id, mode, plan_revision, objective_json, snapshot_json, status, business_status, ui_status, lease_until, created_at | mode manual/intent; actor/time and status indexes; immutable plan snapshots per revision |
| workflow_steps | id, execution_id, plan_revision, ordinal, action_id, action_version, args_json, status, cost, output_ref, effect_id, ui_ack_at | Unique execution/revision/ordinal; cost >=0; status/execution index |
| step_attempts | id, step_id, attempt_number, start_at, end_at, outcome, error_code, evidence_json | Unique step_id/attempt_number; bounded attempt count in service |
| approval_requests | id, execution_id, step_id, actor_id, plan_revision, digest, resource_version, nonce_hash, status, expires_at, decided_at | Unique nonce_hash; step/status and actor/expiry indexes; compare-and-set consumption |
| action_audit_logs | id, execution_id nullable, step_id nullable, actor_id nullable, action_id, event, outcome, correlation_id, before_json, after_json, reason_code, occurred_at | Index execution/time, actor/time, correlation_id; append-only API; nullable actor for unauthenticated rejection |
| idempotency_records | id, actor_id, key, action_id, request_digest, status, result_json, step_id nullable | Unique actor_id/key; payload conflict checked; atomically persisted with mutation; no early expiry while execution/history may retry |
| report_artifacts | id, owner_id, execution_id nullable, kind, filters_json, content_ref, checksum, row_count, total_minor, currency, schema_version, created_at | Index owner/time; generated safe storage path; no user path input; access checked on every read |

Every manual write also gets an execution/step envelope so idempotency, audit, approval and benchmark instrumentation are shared. Failed unauthenticated attempts can have no execution or actor. Scoped read results referenced by later steps must be durable typed artifact envelopes or reproducible versioned query references, never untrusted client payloads. Small MVP CSV/result contents may be stored in the database to keep artifact metadata and content atomic; filesystem storage later needs a staged-file reconciliation policy.

## Integrity rules

Order total equals sum(quantity * unit_price_minor); no tax/discount/shipping in MVP. A captured payment equals its order total; failed attempts do not contribute to revenue. Sum of simulated refunds cannot exceed captured balance. Revenue is captured payments less simulated refunds, grouped by event date; gross order sales and net receipts must be labeled separately. Do not sum multiple failed attempts into sales. Currency is INR throughout the demo; cross-currency aggregation is unsupported.

Aggregate and cross-row invariants require domain transaction checks in addition to row constraints. SQLite writes use a short `BEGIN IMMEDIATE` transaction or equivalent serialized write discipline; update affected version conditionally and fail on mismatch. PostgreSQL migration would use row locks/conditional updates for equivalent behavior. Neither portability nor concurrency guarantees have been tested yet. Validate date ranges as half-open intervals and derive business-month boundaries in Asia/Kolkata before converting to UTC.

## Reproducible generation

Seed specification v1: seed `20261205`; fixed demo instant `2026-12-05T12:00:00+05:30`; UUIDv5 from a committed project namespace plus stable entity key; dedicated seeded PRNG, deterministic ordering and no wall-clock-dependent values. Specify and lock generator/dependency versions before implementation. Compare a canonical business-data hash that excludes password salts, sessions and runtime audit timestamps.

Planned small dataset: 4 roles, 5 users (one per role plus a second support agent), 30 products/inventory rows, 60 customers, 180 orders, 360 items (two distinct products/order), 200 payment attempts, 40 tickets and 3 simulation refund examples. Orders span September–December 2026 with a complete November. Payment allocation must be deterministic and coherent with order states; at most one captured payment/order. Exactly one inventory row/product. Ticket-to-order customers agree. No live names, contacts or imported customer records.

Reserve stable fixtures: `ORD-0101/PAY-0101` failed November attempt with failure code `insufficient_funds`; `PAY-0102` captured INR 5,000.00, zero refunded; `SKU-001/002/003` comparable category; `SKU-004` on_hand=3, reserved=1, reorder_point=5; duplicate display name `Asha Demo` on `CUS-007/008`; `TKT-001` for CUS-007 assigned to support user A; `TKT-002` open and assignable to support user B. Fixture codes are proposed specifications, not records currently in a database.

Generate coherent orders/items first, then payments/refunds, then tickets. Reconcile every total, FK and stock invariant before accepting a seed. Seed reset is an explicit CLI operation restricted to demo environment and a recognizable demo database marker; fail closed for other databases. Reset is never a planner action and must not wipe benchmark evidence unintentionally. Benchmark runs use separate cloned fixtures with fresh runtime history, preserving raw results outside reset scope.
