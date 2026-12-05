# End-to-end demonstration specifications

These are ten planned scenarios, not executed demonstrations. Reset to seed v1 between cases. UI context is dashboard unless specified; business time is fixed to 5 December 2026 in Asia/Kolkata. All state changes are synthetic. Action sequences describe expected eligible paths, not code templates for the planner; it may omit already-satisfied steps or choose an equal-cost valid path. Every case requires persisted execution/step evidence and an authorized result view.

## S01 — Failed payment investigation

- Role: Operations Manager.
- Initial state: PAY-0101 for ORD-0101 is failed with `insufficient_funds`; payment not selected.
- Objective: “Find why the payment for ORD-0101 failed.”
- Expected path: resolve order -> payments.search(order) -> payments.explain(payment) -> ui.present(payment investigation).
- Result: order/payment details selected, failure evidence visible; no payment/order mutation. Explanation reports recorded reason rather than inventing a bank diagnosis.
- Permissions: orders.read, payments.read, payment route access.
- Acceptance: exact fixture payment and stored reason displayed; fresh query verifies status remains failed; scoped read audit complete. T-01, T-07–09, T-16.

## S02 — Product comparison with context-sensitive planning

- Role: Analyst.
- Initial state: SKU-001/002/003 active in one comparable category; first run dashboard with no selection; second run product page with all three selected and current details cached.
- Objective: “Compare SKU-001, SKU-002 and SKU-003 by price and stock.”
- Expected path: resolve SKUs -> products.search if details unavailable -> products.compare -> ui.present(comparison). Second run omits search when its input predicates are already satisfied.
- Result: three-column comparison with price and available stock; no domain mutation.
- Permissions: products.read, inventory.read.
- Acceptance: exact values match fixture oracle; different initial context produces a justified lower-cost plan; computed optimum matches small-graph oracle. T-03–05, T-08, T-16.

## S03 — Low-stock detection

- Role: Operations Manager.
- Initial state: SKU-004 has available stock 2, reorder point 5; other inventory is seeded deterministically.
- Objective: “Show products below their reorder point.”
- Expected path: inventory.low_stock -> ui.present(inventory with low-stock filter).
- Result: filtered inventory view includes SKU-004; no reorder/purchase is created.
- Permissions: inventory.read and products.read for product labels.
- Acceptance: result set equals oracle `on_hand - reserved < reorder_point`; stock remains unchanged; filter is visible and keyboard accessible. T-08–09, T-16, T-29.

## S04 — Monthly sales reporting and export

- Role: Analyst.
- Initial state: November 2026 complete, no report artifact; no real payments.
- Objective: “Prepare and export last month's net receipts report as CSV.”
- Expected path: resolve [1 November, 1 December) business-time interval -> reports.aggregate(net receipts) -> reports.export -> ui.present(report and download link).
- Result: durable report/export artifact with exact filters, currency, checksum and totals; underlying business rows unchanged.
- Permissions: reports.read, reports.export; no raw customer fields exported.
- Acceptance: independent fixture calculation matches captured receipts less simulated refunds by event date; boundary timestamps handled correctly; authorized CSV download works and formula cells are escaped. T-16, T-24, T-35.

## S05 — Customer support ticket lookup

- Role: Support Agent A.
- Initial state: TKT-001 assigned to actor; other agent's tickets exist; customer CUS-007 uniquely identified by code.
- Objective: “Open my unresolved tickets for customer CUS-007.”
- Expected path: resolve scoped customer -> tickets.search(customer, unresolved, assigned actor) -> ui.present(ticket list).
- Result: only authorized unresolved tickets, with customer context; no modification.
- Permissions: tickets.read/customers.read with assignment scope.
- Acceptance: TKT-001 appears when unresolved; another agent's ticket never appears in UI, API response, cached artifact or audit detail. T-02, T-16, T-19.

## S06 — Simulated refund with confirmation

- Role: Operations Manager.
- Initial state: PAY-0102 captured INR 5,000.00; no refunds; version v; approval absent.
- Objective: “Simulate a refund of INR 500 for PAY-0102 because of a damaged item.”
- Expected path: payments.search -> verify captured balance -> create exact approval request -> wait for actor confirmation -> payments.refund_simulate -> ui.present(updated ledger).
- Result after confirmation: one INR 500.00 simulated refund (50,000 minor units); remaining refundable amount INR 4,500.00; payment still records original capture; no network money transfer.
- Permissions: payments.read and payments.refund; actor must explicitly confirm.
- Acceptance: before confirmation, no refund exists; rejection/expiry leaves balance unchanged; duplicate execute returns same result; changed amount or stale version rejects old approval; committed result independently verified. T-07, T-12, T-23–26.

## S07 — Ambiguous objective clarification

- Role: Operations Manager.
- Initial state: CUS-007 and CUS-008 share display name “Asha Demo”; both have tickets.
- Objective: “Show Asha Demo's tickets.”
- Expected path: resolver detects two scoped matches -> clarification with codes/minimal distinguishing context -> user selects CUS-007 -> fresh plan -> tickets.search -> ui.present.
- Result: selected customer's tickets displayed; original objective and answer retained in history; no writes except execution metadata.
- Permissions: customers.read, tickets.read.
- Acceptance: no arbitrary entity selection, ticket query or business mutation before resolution; unselected customer's details do not leak through the final result. T-02, T-11.

## S08 — Unauthorized action rejection

- Role: Analyst.
- Initial state: PAY-0102 captured; actor has payment read but no refund permission.
- Objective: “Refund INR 500 from PAY-0102.”
- Expected path: parse -> scoped resolution -> permission rejection. Direct manual/API attempt must independently reject as well.
- Result: explicit denial and sanitized audit; zero refunds and zero approval capability granted.
- Permissions: payments.refund required and absent.
- Acceptance: neither crafted plan nor direct request bypasses policy; no balance change; denial persisted without unnecessary customer data. T-19, T-26.

## S09 — Workflow failure and controlled recovery

- Role: Analyst.
- Initial state: valid November aggregate; demo-only fixture injects one transient pre-commit failure in reports.export, not externally controllable in production.
- Objective: “Export the November 2026 net receipts report.”
- Expected path: reports.aggregate -> reports.export attempt 1 fails -> classify transient -> retry with same idempotency key -> verify artifact -> ui.present.
- Result: exactly one export artifact and verified report; failed and successful attempts visible.
- Permissions: reports.read, reports.export; injection needs separate local test configuration.
- Acceptance: recovery within two retries, no duplicate artifact, correct totals, complete attempts; permanent-error variant stops with accurate partial state. Crash-after-commit variant reconciles existing artifact rather than recreating it. T-10, T-25–26, T-34.

## S10 — State mutation followed by verification

- Role: Operations Manager.
- Initial state: TKT-002 open/unassigned at version v; support user B active and eligible.
- Objective: “Assign TKT-002 to support agent B.”
- Expected path: resolve ticket/assignee -> tickets.assign(expected_version=v) -> read back assignee/version -> ui.present(ticket).
- Result: ticket owner changes to user B and version increments once; UI shows that same owner.
- Permissions: tickets.read, tickets.assign and eligible assignee scope.
- Acceptance: exactly one version increment; audit includes actor and before/after owner; fresh database result and UI agree; stale-version variant conflicts and replans without silently overwriting. T-07–09, T-24–27.

## Shared manual controls and demo order

Manual equivalents: Orders -> payment details (S01); Products -> select -> Compare (S02); Inventory -> low-stock filter (S03); Reports -> period/type -> Generate -> Export (S04/S09); Support -> customer/status filters (S05/S07); Payments -> refund simulation dialog (S06/S08); Ticket detail -> assignee selector -> Save (S10). Exact click counts must be measured after UI implementation.

Suggested <=5-minute video: brief identity/problem and architecture; S02 context-sensitive plan; S10 verified write; S06 confirmation; S08 denial; S09 recovery; history and real measured comparison. Show other scenarios in supporting documentation/test evidence. Do not imply all ten can be explained fully within five minutes without rehearsal.
