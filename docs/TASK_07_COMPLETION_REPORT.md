# TASK 07 — Cloud deployment preparation and verification report

WebIntentOS · SNH-WD-05 · 6 December 2026 (Asia/Kolkata).

## 1. Selected hosting platform and justification

**Recommended: Render Docker Web Service, 0.5c-512mb with a 1 GB persistent disk, subject to explicit owner account/cost approval.** Its exact-host health probes fit the unchanged FastAPI TrustedHost policy, and one service can serve React production assets and the API at one HTTPS origin. Render Free cannot preserve SQLite across restarts. Railway has a free-credit documentation conflict and a special health hostname requiring compatibility work; Azure adds account/storage validation. Read [HOSTING_COMPARISON.md](HOSTING_COMPARISON.md). No service has been purchased or provisioned.

## 2. Actual pricing and resource limits

Render list price: **US$7/month**, **0.5 CPU / 512 MB RAM**, plus **US$0.25/month for 1 GB disk**, estimated **US$7.25/month base**, excluding taxes/overages. Render Free: $0, 512 MB/0.1 CPU, 15-minute idle suspension and no persistent disk. Railway trial: one-time $5/up to 30 days, up to 1 GB RAM and 0.5 GB volume; Free up to 0.5 GB RAM with 0.5 GB volume, but official recurring allowance pages disagree ($1 versus $5). Hobby minimum $5 is not an unlimited-use price. Azure F1: $0, shared 60 CPU minutes/day, 1 GB RAM/storage. Public retail API for B1 Linux/Central India: $0.018/hour, estimated $13.14/730 hours, 1 core/1.75 GB RAM/10 GB storage. Actual account checkout, quotas and regional availability remain unverified. [Pricing evidence](../deploy/evidence/pricing-review.json), [Azure raw query](../deploy/evidence/azure-retail-prices.json).

## 3. Deployment architecture

Prepared [Dockerfile](../Dockerfile), [.dockerignore](../.dockerignore), [render.yaml](../render.yaml) and [production field reference](../deploy/production.env.example). Node 24 builds locked frontend assets; Python 3.13 serves them with FastAPI and one Uvicorn worker. Only app/migrations/bootstrap/build/notices enter runtime. No owner data, test-server fixture or benchmark fault hook is copied. Production bundle uses `/api/v1` and contains no localhost backend literals. [Configuration checks](../deploy/evidence/configuration-checks.json) are local syntax/structural checks, not provider validation. Docker Linux engine is unavailable; **image build and Linux execution remain unverified**.

## 4. Persistent storage configuration

Attach a real 1 GB disk at **/var/data** and use **sqlite:////var/data/webintentos.db**. SQLite holds business state, sessions, workflow history, approvals, report/CSV artifacts, idempotency and audits. Linux bootstrap checks mountinfo and refuses an unattached data directory. It initializes only the mount directory ownership and drops to UID/GID 10001 before DB/API work; Linux permissions still require image/host verification. One worker/instance only. Existing recognized DBs receive migrations but never automatic reseeding/reset/password rotation. Unrecognized files are preserved and refused. Local restart tests retained assignment/refund effects, user hashes, workflow and CSV. **A cloud-volume restart has not been verified.**

## 5. Production security controls

Production requires exact HTTPS Origin, Secure/HttpOnly/SameSite cookies, strong stable secret, CSRF, trusted server roles/scope and simulation-only payments. Root/private backend paths and production docs are absent. The existing approval, idempotency and version gateway is unchanged. Bootstrap resolves only Render’s actual assigned default HTTPS origin when no custom origin is configured; it never guesses a URL. No wildcard Host exception or arbitrary forwarded-proxy trust was added. New public-demo initialization disables Administrator access. Existing 3/17 correlated rejection auditing remains incomplete and is not relabeled as universal auditing. No credentials, billing data or environment secrets were printed/exported by Task 07.

## 6. Demo database configuration

The [guarded bootstrap](../deploy/bootstrap.py) creates only the approved deterministic synthetic fixture on a missing DB with **PUBLIC_DEMO_DEPLOYMENT=true** and explicit first-boot **INITIALIZE_PUBLIC_DEMO=true**. It requires distinct private Analyst/Operations/Support passwords. Administrator, Ops B and Analyst B start inactive. Support B remains an active canonical assignment target with an unretained random credential. Judge accounts are analyst.a@webintent.example, ops.a@webintent.example and support.a@webintent.example; private passwords are chosen in the approved host dashboard, never source. Set first-init false after success. Restart preserves existing writes/accounts/passwords even if first-init was left true. The owner database/configuration/passwords were never copied or modified. [Judge guide](JUDGE_ACCESS.md).

## 7. GitHub publishing status

**Not pushed. No Git remote configured or destination approved.** [GITHUB_PUBLISHING.md](GITHUB_PUBLISHING.md) contains exact owner-run publishing commands and approval/authentication steps. Repository audit reviewed current tracked/untracked text and 364 historical text blobs, finding zero configured-secret/token patterns and zero private runtime paths. Largest reviewed tracked file is 989,375 bytes. Locks, upstream notices, synthetic generator, tests and measured artifacts are retained. Synthetic test-only literals are separated from actual local/judge credentials and excluded from the runtime image. [Audit evidence](../deploy/evidence/repository-audit.json).

## 8. Public deployment status

**Not deployed.** No owner-authorized cloud account/destination or paid-cost approval was supplied. Render/Railway/Azure CLIs are absent; no account login or remote creation was attempted. [CLOUD_DEPLOYMENT_GUIDE.md](CLOUD_DEPLOYMENT_GUIDE.md) gives the exact owner login, repository authorization, paid review, volume/environment, initialization and restart procedure. Independent public-browser login/dashboard/commands/context/clarification/denial/history/report/mobile checks remain pending. [LIVE_DEMO_VERIFICATION.md](LIVE_DEMO_VERIFICATION.md) lists required evidence. No localhost image was relabeled as a deployed screenshot.

## 9. Actual URL if available

**Public URL: unavailable (null).** No public URL or deployed screenshots are invented. Local native application is restored at **http://localhost:5173**, backend **http://localhost:8000**. Health/readiness/frontend HTTP 200 checks are local availability evidence only. Actual owner environment inspected as development mode, with local origin and existing data; the production candidate is a separate configuration/volume.

## 10. Test results

Original regression: **199 backend passed**, zero failed/skipped, **55.13 s**; **22 frontend passed**, **9.56s**; **10 actual Edge browser tests passed**, **1.8m**, no retries. **231 total**, plus TypeScript/production build passed, Vite **6.12s**, unchanged `index-wZFyK5yR.js`. Two upstream deprecations remain. **22 separate deployment checks passed**: init gates, distinct secrets, owner path/unknown DB refusal, missing Linux mount refusal, restricted accounts, CSRF/RBAC, exact refund approval/idempotency, assignment/report/history persistence and actual local HTTP production server startup. These are not added to the original 231 count. TestClient HTTPS semantics and local HTTP do not verify a public TLS endpoint. YAML/static COPY/origin checks and source secret scan passed. Docker build, provider validation, public browser and cloud restart are explicitly unverified. [Regression commands/evidence](../deploy/evidence/release-regression.json), [deployment checks](../deploy/evidence/local-production-smoke.json).

## 11. Known limitations

Task 05 remains unchanged: recognition 21/30 (70%), parameters 25/30 (83.33%), scripted UI goals 54/54, manual/intent units 111/96 (13.51% aggregate / 0% median reduction), returned optimal plans 60/60 among 129 bounded cases, 17/17 defined forbidden blocks with only 3/17 correlated rejection audits, recoverable faults 5/5 and integrity 21/21 with zero false successes. Same-agent post-development corpus, zero human participants. Public shared demo writes change later judges’ state; coordinate scenarios rather than automatically resetting. Single-node SQLite, small 512 MB candidate, process-local throttling, cooperative deadlines, synchronous execution and accessibility/production gaps remain. No new cloud performance measurement, trained model, real financial service or universal security claim. [Limitations](KNOWN_LIMITATIONS.md).

## 12. Remaining owner actions

1. Approve the exact GitHub repository URL/visibility/branch. 2. Approve the hosting account/workspace and Render base estimate US$7.25/month plus reviewed taxes/usage limits, or choose an explicitly approved alternative. 3. Authenticate/authorize repository privately and review actual billing before creation. 4. Build/provision the candidate and mount the separate disk. 5. Configure private judge passwords and first-init gate, then turn the gate off after success. 6. Verify public TLS/login/business pages, canonical commands, context/clarification, protected write, role denial, history/CSV and mobile in an independent browser. 7. Restart the same service/disk and prove persisted evidence; save genuine deployed captures. 8. Provide the actual verified URL to judges privately with appropriate credentials. No password/API key is requested in chat. Hackathon submission is not performed by this task.

## 13. Final checkpoint and working tree status

Baseline **b1f590c** is preserved in Git history; application code remains **57364f1** and all Task 05 benchmark files remain byte-for-byte unchanged relative to **1437068**. Only deployment configuration/tooling/documentation/evidence changed. Owner business hash remains **129eaeab0a65a416d9cd6b621d1ddd441ad6c57c9e44cc3b04bf092abbefbcd4**, counts/integrity unchanged. Historical screenshots refreshed by browser regression were restored. Local checkpoint is resolved by `git log -1 --format=%h -- docs/TASK_07_COMPLETION_REPORT.md`; handoff tree is checked clean. No remote push, purchase, public deployment or hackathon submission. **Preparation/available local verification complete; actual public deployment remains pending the explicit owner gates above.**
