# Independent public deployment acceptance

**Not executed against a public URL.** This checklist becomes actual evidence only after owner-authorized deployment. Local production/API smoke results are in [local-production-smoke.json](../deploy/evidence/local-production-smoke.json); they do not prove public TLS, Docker build or mounted cloud storage. Capture genuine deployed screenshots only when the service really exists.

Record privately/review before publishing: actual HTTPS URL, source commit, provider deployment ID, date/time/timezone, instance plan/region, volume identity/path and browser version. Never capture passwords, cookies, session secrets, environment/billing panels or full private logs.

| Check | Independent procedure | Evidence required / current status |
| --- | --- | --- |
| HTTPS and routing | New signed-out/private browser; visit actual assigned URL with certificate checking enabled | Valid cert/HTTPS, same-origin assets/API. Pending |
| Health/readiness | GET `/health` and `/ready` through public origin | HTTP 200 and configured provider health success. Pending |
| Private paths / docs | Request `/.env`, `/backend/app/main.py`, `/docs`, `/openapi.json` | 404/no private content. Pending |
| Login and dashboard | Analyst private credential, then reload | Authenticated real dashboard, HttpOnly/Secure cookie, no secret capture. Pending |
| Business data | Open products, stock, orders and payments | Synthetic DB-backed rows and expected scoped totals. Pending |
| Natural-language investigation | Operations account, ORD-0101 command | Real plan, stored failure reason, business verified and presentation acknowledged. Pending |
| Context | Compare SKU-001/002/003 from Overview, execute, repeat on current Products result | Actual cost 5 then 2 with valid owned cache. Pending |
| Clarification | Operations account, `Show Asha Demo's tickets` | Authorized two-candidate selection and correct result. Pending |
| RBAC / denial | Analyst refund command and customer/ticket detail request | Denied/403, no protected mutation. Pending |
| CSRF / Origin | Owner-controlled test session, omit token/use wrong Origin | Mutation rejected. Never expose session material. Pending |
| Safe mutation | Operations account, assign TKT-002 to Support B once | Verify persisted assignee/version, one effect on duplicate execution. Pending |
| Approval | Review a refund simulation approval, reject for a read-focused take or explicitly approve once in isolated deployment | Exact amount/payment/reason binding and no bypass/real provider. Pending |
| History / Trust | Reopen actor-owned workflow and inspect result/step evidence | Actual persisted history and correct separate presentation status. Pending |
| Report | Generate November 2026 net receipts CSV | Actual download, stored artifact/checksum, correct bounded dates. Pending |
| Mobile | New 390×844 viewport/device | Navigation works, no horizontal page overflow, readable result/dialog. Pending |
| Persistence | Record assignment version, workflow ID and report ID privately; owner restarts same service/disk with same secret, then sign in/reopen | Same assignment/version/history/report/CSV and stable accounts. Pending |

Save genuine screenshots under a new `deploy/evidence/live/` directory after review, named by scenario/role and tagged with source/deploy revision. Do not relabel existing localhost screenshots as deployed evidence. Export only sanitized statuses and business verification; never save auth responses, cookie jars or password inputs. Keep credentials outside repository evidence.

If any required check fails, record the failure honestly and fix only a release blocker. An application-code fix requires affected evaluation/regression review. Do not rewrite Task 05 datasets/results to match the cloud. The owner confirms charges, restart permission and exact source destination before those actions. No hackathon form submission is authorized here.
