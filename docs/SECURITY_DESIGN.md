# Security design

Proposed controls, not audited or implemented security. Single synthetic organization; no real payment integration. The LLM is an untrusted parser, never an authority or execution environment.

## RBAC and resource scope

Permission names are centrally enumerated. Deny by default; Administrator receives explicit permissions, not a policy bypass. Role values come from the database session, never request bodies. Support scope is tickets assigned to the actor and the minimum related customer/order/payment summary needed for those tickets.

| Permission | Administrator | Operations Manager | Support Agent | Analyst |
| --- | --- | --- | --- | --- |
| dashboard.read | Yes | Yes | Scoped ticket metrics | Yes |
| products.read / inventory.read | Yes | Yes | Yes | Yes |
| orders.read / payments.read | Yes | Yes | Assigned-ticket scope | Yes, masked customer fields |
| customers.read / tickets.read | Yes | Yes | Assigned-ticket scope | Aggregates only; no ticket/customer detail |
| tickets.assign | Yes | Yes | No | No |
| reports.read / reports.export | Yes | Yes | No | Yes, approved aggregate fields |
| payments.refund | Yes, confirm | Yes, confirm | No | No |
| audit.read | All | Business execution scope | Own scoped executions | Own executions |
| users.manage | Yes | No | No | No |

Any future inventory adjustment requires its own policy and confirmation; it is outside the ten-scenario write scope. Approvals are self-confirmation by an authorized actor, not dual-control management approval. The simulation refund dialog must say so clearly. Ticket assignment is an ordinary requested write; refunds, user administration and future destructive/bulk changes are sensitive. Exports are explicitly requested, scoped and audited; no raw customer export in the MVP.

## 3. Authorization and confirmation flow

```mermaid
flowchart TD
    Request[UI or intent action request] --> Auth{Valid session and CSRF?}
    Auth -- No --> Deny[Reject and audit sanitized reason]
    Auth -- Yes --> Schema{Known action and valid parameters?}
    Schema -- No --> Deny
    Schema -- Yes --> Policy{Role and resource allowed now?}
    Policy -- No --> Deny
    Policy -- Yes --> Sensitive{Sensitive operation?}
    Sensitive -- No --> Check[Check versions and preconditions]
    Sensitive -- Yes --> Approval{Exact valid unconsumed approval?}
    Approval -- No --> Wait[Persist approval request and show exact effect]
    Wait --> Human{Authorized actor confirms?}
    Human -- No --> Cancel[Cancel or expire without business mutation]
    Human -- Yes --> Recheck[Revalidate role, payload, expiry and state]
    Recheck --> Policy
    Approval -- Yes --> Check
    Check --> Commit[Atomically consume approval and commit action plus audit]
    Commit --> Verify[Verify persisted result]
```

Approval binds execution ID, plan revision, action ID/version, normalized input digest, resource/version, actor, displayed amount/currency, expiry (300s) and one-use nonce. Approval creation/decision endpoints also authorize the actor. Digest is server-generated over canonical JSON; no client authority. Authorization, stale-state and approval consumption checks occur in the same write transaction to close TOCTOU/replay races. Unused approval expires; a changed plan demands fresh consent.

## Authentication and request boundaries

Argon2id via a maintained library with generated salts and tunable parameters; benchmark local cost in Task 01. No plaintext seed passwords in committed code or documentation: local seed command will obtain demo passwords through environment/input and print no hashes/secrets. Opaque random session token in HttpOnly SameSite=Lax cookie, server stores its hash and expiry, revocable on logout. Proposed TTL 8 hours. Production uses Secure cookies over HTTPS; localhost development may use insecure cookies only in development mode. Blank session secret and production insecure-cookie configuration fail startup.

Use a per-session CSRF token for mutation endpoints and verify Origin. Limit login attempts (proposed 5/minute per account/IP), request text (2,000 characters), page size (100), query date range (366 days) and step/search budgets. Uniform login failures reduce account enumeration. Exact origin CORS; no wildcard with credentials. Downloads check current role and resource scope. UI route access is convenience only; every API checks authority.

## Threat controls and future evidence

| Threat | Control | Future test |
| --- | --- | --- |
| Prompt injection in commands/tickets | Treat stored and model text as data; strict schema, action enum, permission checks; no eval/shell/raw SQL tools | T-20 |
| Unauthorized object IDs / guessed result URLs | Scope resolver on every entity/result/download/history request | T-19 |
| Duplicate/concurrent refund | Transactional idempotency, approval consumption, cumulative balance invariant and version guard | T-24–25 |
| Role revoked after planning | Re-fetch permissions at each dispatch and approval decision | T-19 |
| Cross-site writes / stolen sessions | CSRF, origin validation, cookie flags, session expiry and revocation | T-18, T-22 |
| XSS / CSV formulas | React escaping, no unsafe HTML, content security policy; escape CSV leading =,+,-,@ and control characters | T-21, T-35 |
| Secret leakage / provider egress | Redact logs; server-only credentials; optional provider gets minimized synthetic context only | T-21 |
| Hidden failure / audit tampering | Atomic audit writes, immutable application audit API, explicit partial state | T-26 |
| Search/resource exhaustion | Grounding bounds, timeouts, pagination, fixed report shapes | T-36 |

Audit append-only behavior is enforced by application interfaces; a local database administrator can still alter SQLite. No tamper-proof, regulatory compliance or production-readiness claim is justified. Optional hash chaining is P2, not necessary to demonstrate action history. Public deployment needs a separate configuration and security review. Synthetic data reduces privacy exposure but does not remove authorization requirements.
