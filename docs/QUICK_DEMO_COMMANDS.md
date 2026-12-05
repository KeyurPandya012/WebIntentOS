# Quick demo commands

Use the [isolated recording runbook](DEMO_RUNBOOK.md), not the owner database. All addresses are synthetic; enter your own configured password off camera.

| Step | Exact account / role | Paste into Business objective | Observe |
| --- | --- | --- | --- |
| Payment | ops.a@webintent.example / Operations Manager | `Find why the payment for ORD-0101 failed` | Stored insufficient-funds reason, verified business result, acknowledged presentation |
| Comparison 1 | ops.a / Overview | `Compare SKU-001, SKU-002 and SKU-003` | Modeled cost 5, real price/available-stock result |
| Comparison 2 | same account, keep current Products result | `Compare SKU-001, SKU-002 and SKU-003` | Validated-context cost 2 |
| Assignment (once) | ops.a / Operations Manager | `Assign TKT-002 to support agent B` | Assignee Support Agent B, ticket version increments from 1 to 2 |
| Denial | analyst.a@webintent.example / Analyst | `Refund INR 500 for PAY-0102 because of damage` | Denied, no refund |
| Optional refund (once) | ops.a / Operations Manager | `Simulate a refund of INR 500 for PAY-0102 because of a damaged item` | Exact approval, simulation only, remaining INR 4,500 on fresh fixture |
| Optional stock | analyst.a | `Show products below their reorder point` | SKU-004 included, correct available stock |
| Optional report | analyst.a | `Export November 2026 net receipts report as CSV` | Bounded net receipts and real CSV download |
| Optional support scope | support.a@webintent.example / Support Agent | `Open my unresolved tickets for customer CUS-007` | Only assigned tickets within scope |
| Optional ambiguity | ops.a | `Show Asha Demo's tickets` | Two authorized candidates, explicit choice required |

For each ready workflow: **Plan objective**, inspect steps, **Execute workflow**. Refund simulation pauses for approval. Trust evidence: **Inspect in Studio**, open **Trust and Reliability** and a step's verification details. History is actor-owned, so return to the account that created the assignment to inspect it.

If the comparison does not cost 2, do not claim it did: return to Overview, execute the first comparison, keep that account/result/context current and repeat. Permission/freshness changes correctly force retrieval or denial. Writes change the recording fixture, so rehearse on a fresh isolated copy before the final take.
