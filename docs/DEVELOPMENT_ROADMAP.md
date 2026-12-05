# Prioritized implementation roadmap

Only Task 00 is authorized and completed. Proposed remaining effort is a one-day implementation budget of about 18 focused hours after review; it is not a promise or a calendar schedule. The 6 December deadline is close, so the owner must confirm remaining available hours and official cutoff. Every task requires a completion report and Project Manager approval before the next task.

P0 = required demonstration/safety; P1 = useful differentiation after a working MVP; P2 = optional. Dependencies below are ordered, not permission to begin.

| Task / estimate | Prioritized deliverables | Exit gate and dependencies |
| --- | --- | --- |
| 01 Application foundation / 2h | P0 isolated environments and lockfiles; React/FastAPI shells; configuration validation; SQLAlchemy/Alembic schema; reproducible seed; sessions and central role policy; basic routes | Approval of Task 00 first. Fresh setup and migration/seed work; four roles can authenticate; secrets excluded; database invariants verified. No fabricated package compatibility. |
| 02 Intent engine, graph planner and execution / 4h | P0 typed registry and shared dispatcher; bounded offline interpretation/resolution; state-space Dijkstra; durable steps; policy recheck; verification; idempotency; basic audit; sensitive-action approval guard | Foundation approved. S02/S10 execute through actual handlers; changed context alters plans; direct API denial and duplicate-write tests pass. Sensitive writes stay disabled until approval gateway is complete. |
| 03 Business modules and professional frontend / 4h | P0 coherent dashboard, orders/payments, products/inventory, customers/tickets, reports/exports, audit center; manual controls; intent bar; clarification/confirmation dialogs; graph and text timeline | Engine approved. Ten scenario surfaces and manual counterparts available; rendered UI effects verified; accessible keyboard flows. P1 polish only after functionality. |
| 04 Security, recovery and advanced functionality / 3h | P0 complete approval replay/expiry/version checks, crash reconciliation, bounded retries/replanning, scope/CSRF/export hardening and negative cases; P1 cost explanations and alternative plans | Business modules approved. S06–S09 and security/integrity tests pass. Existing safety checks from 01/02 are mandatory from first write, not deferred until here. |
| 05 Testing, benchmarking and optimization / 3h | P0 targeted Pytest/Vitest/Playwright suites, held-out corpus, manual/intent pilot, latency samples, oracle comparisons, raw evidence; P1 charts from actual results | Security/recovery approved. Report measured results and failures honestly; all P0 scenario goals verified; no critical security/integrity failures. |
| 06 Deployment and submission preparation / 2h | P0 portable setup/run instructions, final source snapshot, AI/library disclosure, five-section presentation, <=5-minute demo and link checks; P1 Docker and hosted demo if feasible | Evaluation approved. Owner reviews concrete artifacts before remote publishing/submission; no remote authorization exists yet. Submission form is not sent automatically. |

## Scope control

P0 includes all fifteen mandatory capabilities and ten scenarios, but business depth stays small: ticket assignment and simulation refund are the principal domain mutations, bounded report shapes, one currency/organization and four roles. Basic UI/approval/policy scaffolding must exist early enough to test engine integration. P1: richer cost explanations, richer charts, more paraphrases, improved responsive polish and expanded diagnostics. P2: optional paid/configurable LLM adapter (only with authorization if paid), multi-provider routing, SSE, multitenancy, advanced compensation UI, tamper-evident audit chains and broad integrations.

Do not remove safety, audit, failure handling or state verification to save time. Reduce decorative polish, extra report types, optional integrations and broad language coverage first. If P0 cannot fit, report incomplete scope rather than claiming compliance. Offline bounded grammar and a small action set are deliberate feasibility choices.

## Task 01 review recommendation

Approve foundation only after reviewing schema, RBAC scope and planner limitations. First resolve npm offline/cache availability and absent Alembic; do not silently enable paid services or download models. Native local development is the initial path because Docker engine is unavailable. Create exact locks after compatibility checks, not speculative version pins. The subsequent completion report should identify the precise implemented subset and runnable verification commands.
