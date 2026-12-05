# Workflow engine design

Design only. The offline interpreter maps phrases into goal types, not complete action sequences. A provider adapter may emit the same strict schema later; neither mode can execute model-generated code or arbitrary API requests.

## Typed action contract

Each code-registered `ActionDefinition[Input, Output]` must declare: stable ID and version; strict Pydantic input/output models; required permissions and resource-scope resolver; pure precondition predicates; deterministic modeled effects; observed postcondition predicates; non-negative integer cost; sensitivity/approval policy; timeout and retry class; registered backend handler; `read_only|reversible|compensatable|irreversible` metadata and optional compensation ID. Handler references exist in trusted code only. Unknown fields/action IDs fail validation.

Initial action vocabulary (proposed):

| ID | Inputs / permissions | Preconditions -> effects | Cost / recovery |
| --- | --- | --- | --- |
| `ui.navigate` | Route enum; permission for destination | Allowed route -> selected route | 1; reversible UI effect |
| `payments.search` | Date/status/order filters; payments.read | Valid range -> result IDs/version | 2; read retry |
| `payments.explain` | Payment ID; payments.read | Payment resolved -> evidence result | 1; read retry |
| `products.search` | Codes or constraints; products.read | Valid filters -> candidates | 2; read retry |
| `products.compare` | 2–3 IDs; products.read and inventory.read | IDs resolved -> comparison artifact with stock | 1; read retry |
| `inventory.low_stock` | Threshold/default; inventory.read | Stock snapshot -> alert result | 2; read retry |
| `reports.aggregate` | Date bounds/type; reports.read | Range resolved -> aggregate artifact | 3; deterministic retry |
| `reports.export` | Aggregate ID/fields; reports.export | Authorized aggregate -> stored export | 2; idempotent artifact |
| `tickets.search` | Customer/status; tickets.read and scope | Customer resolved -> scoped result | 2; read retry |
| `tickets.assign` | Ticket/assignee/version; tickets.assign | Ticket open, assignee eligible -> owner changed | 3; compensatable with version guard |
| `payments.refund_simulate` | Payment/amount/reason/version; payments.refund | Captured balance, exact approval -> simulation ledger entry | 5; no automatic compensation |
| `ui.present` | Result ID/route; resource read | Authorized result -> expected view/selection | 1; UI retry/ack |

Permission checks, approval and verification are mandatory gates attached to actions, not optional edges which a cheap route could skip. Read actions producing artifacts must still scope outputs and history. Planner cost counts modeled operations; the benchmark counts actual user inputs separately.

## State-space graph and shortest path

A graph of action names alone cannot encode joint prerequisites, completed work or changing resources. Use a directed graph whose nodes are canonical **planning states**, and edges are grounded, eligible actions with deterministic modeled effects. State contains route/filter/selection context, resolved IDs, available result artifacts, relevant business statuses/versions, remaining simulated refundable balance and a finite set of achieved goal predicates. Include every fact that affects eligibility or the goal; otherwise the Markov assumption fails.

Ground candidates only from resolved IDs, visible scoped records and finite parameter domains (e.g., selected 2–3 products, chosen date interval). Never enumerate arbitrary text, all possible amounts or every database combination. Dynamic action filtering uses the trusted actor and snapshot; execution checks again. Treat pending approvals as conditions that can be satisfied only by a real human, with their cost and suspension visible in the plan. Search assumes potential consent, never fabricates it.

Algorithm specification:

1. Validate goal schema, resolve entities/constraints and construct scoped initial state.
2. Start a min-heap with `(0, deterministic_tiebreak, initial_state)` and distance 0.
3. Pop cheapest state; discard stale heap entries. If goal predicates hold, reconstruct parent edges.
4. Ground registered actions; prune forbidden resources/actions and false preconditions. Reject negative costs at registry startup.
5. Apply pure modeled effects, canonicalize successor, and relax cost if strictly lower. Persist explanation of selected path and bounded alternate candidates.
6. Stop at 5,000 expanded states, 12 actions or 500ms; return `budget_exceeded`, not an optimality claim. No path returns denial or clarification only when supported by its actual cause.

Complexity for the finite explored graph: O((V+E) log V) time and O(V+E) memory with stored explanations. Costs initially use the action table, not learned latency; deterministic lexical tie-breaking makes demos reproducible. No negative rewards for progress. Writes are excluded unless explicitly requested by the goal, even if they could make search cheaper.

Example: from a product list with three already resolved selections, compare (1) + present (1) costs 2. From dashboard with no product IDs, search (2) + compare (1) + present (1) costs 4. Navigation via intermediate menus increases cost. Product comparison's goal includes a rendered comparison, so an artifact without presentation is insufficient. Add/remove a permitted action or change selection and the computed path changes without a scenario-specific template.

**Limits:** optimality is only for the bounded modeled graph and static cost function if search finishes. This is not global real-world optimality or necessarily minimum clicks. Unmodeled side effects, concurrent updates, unbounded parameters, stochastic outcomes and browser failures require revalidation and possibly replanning. Multi-resource conjunctive prerequisites live in state, with possible exponential state growth. Artifact/version changes invalidate cached search states. The MVP supports bounded single objectives, not arbitrary cross-domain business programs.

## Execution and consistency

Execution states: `planned -> awaiting_confirmation|running -> succeeded|failed|partially_completed|cancelled`; `needs_clarification` may occur before a plan or during replan. Steps: `pending -> awaiting_confirmation|running -> verified|failed|skipped`. Persist a separate `business_status` and `ui_status`; only full goal evidence permits overall success. Approval rejection/cancellation has an explicit terminal reason. A recovered step retains its failed attempts.

For each step: acquire execution lease; validate actor session/resource policy; check immutable plan revision, action version, fresh entity versions and preconditions; require approval if sensitive; reserve/lookup idempotency key; execute domain handler in one transaction; check in-transaction domain postconditions; persist output, success audit and committed step atomically. Read back fresh state for independent verification. UI changes are projections issued after commit, not database transactions.

If fresh verification disagrees after a committed write, mark `verification_failed`/partial, preserve evidence, and reconcile; never blindly retry a committed mutation. If UI acknowledgment is absent, business state may be verified while presentation stays pending. Reconnection replays only unacknowledged effect IDs. Client acknowledgment is UX evidence and cannot prove authorization or financial state. Playwright provides independent UI evidence for evaluation.

## 4. Planning and recovery

```mermaid
flowchart TD
    Goal[Typed objective] --> Resolve{Complete and unambiguous?}
    Resolve -- No --> Clarify[Ask user and persist context]
    Clarify --> Resolve
    Resolve -- Yes --> Snapshot[Scoped state snapshot]
    Snapshot --> Search[Dijkstra over eligible transitions]
    Search --> Path{Path within budget?}
    Path -- No --> Stop[Explain denial, no path or search limit]
    Path -- Yes --> Gate[Recheck policy, approval and versions]
    Gate --> Execute[Transactional dispatch and audit]
    Execute --> Verify{Observed postconditions hold?}
    Verify -- Yes --> More{Goal achieved?}
    More -- Yes --> Done[Persist verified completion]
    More -- No --> Gate
    Gate -- Stale version --> Replan[Fresh snapshot and bounded replan]
    Execute -- Failure --> Classify{Failure class}
    Verify -- No --> Reconcile[Reconcile durable result before retry]
    Reconcile --> Classify
    Classify -- Safe transient --> Retry[Same idempotency key, max 2 retries]
    Retry --> Gate
    Classify -- Changed state --> Replan
    Replan --> Search
    Classify -- Unsafe or permanent --> Partial[Stop with partial result and audit]
```

Retry delays 100ms/300ms with a two-retry limit; retry only classified transient reads or mutations whose durable result is known absent. Same idempotency key persists across attempts. Maximum two replans per execution. Authentication revocation stops execution. A changed sensitive payload or resource version invalidates approval and prompts again. A replacement plan remains subject to the original objective's constraints.

Crash recovery looks up idempotency result and committed step before dispatch. A write and its success audit cannot split across commits. Failed transactions generate a separate failure audit after rollback. If audit persistence fails, no mutation is attempted/committed and availability is sacrificed. Compensation is explicit, separately authorized and logged; refund simulation is never automatically reversed to conceal a partial run. No guarantee of exactly-once external side effects is claimed; there are no external mutation services in the MVP.
