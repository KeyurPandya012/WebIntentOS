# Judge access instructions

**Verified public URL: https://webintentos-klb6.onrender.com**. Task 07B repaired the existing Free service and independently verified HTTPS, login, workflows, restrictions and mobile layout. The owner's private passwords are in `.tmp/task07b-private/judge-login.txt`, outside Git. See [repair evidence](TASK_07B_COMPLETION_REPORT.md). This is ephemeral synthetic storage; a service restart was observed to erase mutations/history and require signing in again.

| Account | Access / distribution |
| --- | --- |
| analyst.a@webintent.example | Preferred initial judge account: read business summaries/products/inventory and bounded report generation; no customer/ticket detail or refund/assignment authority |
| support.a@webintent.example | Optional scoped support demonstration: assigned tickets and minimum related context |
| ops.a@webintent.example | Privately shared only for the synthetic protected-action walkthrough: assignment and explicitly confirmed simulation refund |
| admin@webintent.example | Disabled in a freshly initialized public demo; no administrator credential shared |

The owner has authorized publishing the dedicated Analyst demo password in the [README](../README.md#live-demo--demo-accounts). Operations Manager and Support Agent credentials remain private and are shared only through an owner-approved judge channel. No administrator, owner, local or infrastructure credential is published. Visitors sharing the Analyst login can see that account's workflows and reports; do not enter personal/confidential information. Support B remains an active assignment target with a random unretained password; Ops B and Analyst B start inactive. All records are synthetic, with no real payment provider. See the [public access policy](PUBLIC_DEMO_ACCESS.md).

## Suggested five-minute walkthrough after deployment

1. Sign in as Analyst using the privately supplied credential. Show the dashboard and Products/Inventory/Orders/Payments.
2. As Operations Manager, run `Find why the payment for ORD-0101 failed`, inspect steps and execute. Show the stored insufficient-funds reason and separate business/presentation evidence.
3. From Overview run `Compare SKU-001, SKU-002 and SKU-003`, then repeat from its validated Products result. Modeled cost changes from 5 to 2; these are operation weights, not measured human clicks or time.
4. As Operations Manager, use `Show Asha Demo's tickets` and choose the intended authorized customer. This demonstrates clarification, not arbitrary name resolution.
5. For a safe write, use `Assign TKT-002 to support agent B` once on a fresh demo state. Check the assignee and workflow history. Other judges' earlier writes may already have changed it; no automatic reseed hides that fact.
6. As Analyst, try `Refund INR 500 for PAY-0102 because of damage`. The server must deny it. If separately authorized for the protected walkthrough, Operations Manager can simulate the INR 500 refund only through its exact approval dialog. No real transfer occurs.
7. Export `November 2026 net receipts report as CSV`, reopen history and inspect Trust evidence. The fixed fixture business clock is 5 December 2026, 12:00 Asia/Kolkata even when viewed later.

All Task 05 results remain local controlled-study evidence: 70% recognition, 83.33% parameters, 54/54 scripted UI goals, 13.51% aggregate/0% median reduction, 60/60 returned optimal plans among 129 bounded cases, 17/17 defined blocks with only 3/17 correlated rejection audits, 5/5 recoverable faults and 21/21 integrity. No human usability study or newly measured cloud performance is claimed.

If the host sleeps, cold starts or reaches a quota, report that actual behavior. Do not claim always-on access on an unverified free tier. Cloud maintenance/restart and access changes remain owner-controlled. No judge session may connect to the owner's local database.
