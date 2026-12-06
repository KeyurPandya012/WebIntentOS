# TASK 07B — Render Free repair report

## 1. Exact root cause

The authorized Render API confirmed **zero configured environment variables** on the existing manually created service. `SESSION_SECRET` was therefore missing, causing production Settings validation to fail. The old generic catch hid the field name. Docker/frontend/image publication had succeeded at 35a484f. Even with valid settings, the old persistent bootstrap would refuse Render Free's unmounted filesystem. The existing service also lacked its `/ready` health-check configuration.

## 2. Corrections

Added the explicitly authorized `free-demo` profile with isolated ephemeral SQLite, strong generated/private secrets, safe missing-DB initialization and non-destructive preservation of recognized DBs. Production validation, HTTPS origin, Secure cookies, CSRF/RBAC, exact approval and idempotency remain. Administrator login stays disabled. Kept the persistent profile and its mount/first-initialization requirements in `deploy/render.persistent.yaml`. Root Docker/Render configuration uses Free compute, main, no disk and `/ready`. Diagnostics identify invalid field names without input values; deployment does not load the owner's `.env`.

## 3. Tests

Original regression: **199 backend + 22 frontend + 10 actual Edge browser tests = 231 passed**. Production build/TypeScript passed; unchanged `index-wZFyK5yR.js`. Backend 110.01 s, frontend 19.17 s, browser 2.5 m, Vite build 7.36 s. **38 separate Free-profile checks and all 22 original persistent-profile checks passed**, including filesystem loss, credential stability, admin denial, CSRF and persistent mount enforcement. No assertions or timeouts were weakened. App source and Task 05 evaluation artifacts are unchanged.

## 4. GitHub

Owner-authorized repository: https://github.com/KeyurPandya012/WebIntentOS. Correction **c1066b1** was committed and successfully pushed to main, without force-push or history rewriting. Render automatically deployed that exact commit. This later evidence/handoff update is pushed separately with auto-deploy paused so documentation changes do not erase the verified ephemeral demo. Runtime files remain identical to c1066b1. Resolve the final handoff checkpoint with `git log -1 --format=%h -- docs/TASK_07B_COMPLETION_REPORT.md`.

## 5. Render status

**Live and independently verified.** Existing service: `srv-dcafm2lg1s2s73autbgg`, owner workspace verified through authorized official CLI/API. Compute remains **Free**, Docker, main. Deployment **dep-dcagae3bc2fs73efuq1g** built and went live at c1066b1. Strong private environment values and `/ready` are configured. No new service, paid disk or upgrade was created. Actual plan/deploy metadata: [render-live-service.json](../deploy/evidence/task07b/render-live-service.json).

## 6. Actual assigned URL

**https://webintentos-klb6.onrender.com**. Real HTTPS homepage, `/health` and `/ready` returned HTTP 200. A fresh installed Edge session, with certificate verification enabled and no mocked responses, passed **54 public-browser checks**: all three judge logins, secure HttpOnly cookie, dashboard/records, payment investigation, actual modeled costs 5 then 2, clarification, verified assignment, Workflow Studio/Trust, exact approved simulation refund, CSV, history, Analyst rejection and mobile layout. A focused loaded-inventory mobile check also passed at 390×844. Re-executing the same approved live refund produced **zero extra effects**. Evidence: [live browser](../deploy/evidence/task07b/live-verification.json), [mobile](../deploy/evidence/task07b/mobile-followup.json), [live idempotency](../deploy/evidence/task07b/live-idempotency.json), [genuine screenshot index](../deploy/evidence/task07b/LIVE_SCREENSHOTS.md).

## 7. Judge login IDs

`analyst.a@webintent.example`, `ops.a@webintent.example`, `support.a@webintent.example`. Administrator is disabled; Support B stays an assignment target, not a shared judge login.

## 8. Secure passwords

Open **`.tmp/task07b-private/judge-login.txt` locally and privately** for the three judge login passwords. This owner-facing file excludes the server signing secret. The underlying ignored operational JSON and authorized Render environment also retain the private settings. No actual passwords, signing secrets or CLI tokens are printed, committed or placed in screenshots. Share only the needed account through a private judge channel. The owner completed one CLI authorization step; all technical configuration was handled by the agent.

## 9. Free limitations

**Actual Free-service restart verified data loss and safe recovery:** TKT-002 returned from Support B/version 2 to Unassigned/version 1, PAY-0102 returned from one INR 500 refund/INR 4,500 remaining to no refunds/INR 5,000 remaining, and history returned from 7 workflows to 0. The old session received HTTP 401, and the configured judge password logged in again. [Restart evidence](../deploy/evidence/task07b/live-restart.json). Sleep/restart/redeploy may discard sessions, mutations, history, artifacts, audits and idempotency. These controls are durable only within the lifetime of that DB. This is not persistent cloud storage or a real financial service. Cold starts and free quotas apply. All unfavorable Task 05 results remain unchanged.

## 10. Remaining actions and preservation

No remaining owner technical setup or account authorization is required for this repair. The verified service is left on Free with a fresh canonical synthetic fixture for judges; auto-deploy is deliberately off to prevent report-only pushes from resetting it. Future code deployment can be triggered through the existing Render Manual Deploy/official CLI; enabling automatic deploys is optional. Local native services are restored separately. Owner counts/integrity and business hash **129eaeab0a65a416d9cd6b621d1ddd441ad6c57c9e44cc3b04bf092abbefbcd4** are unchanged. No owner password/configuration/database was copied or changed. No hackathon submission was made.

The first live probe checked history before its loading state completed; that probe/screenshot is retained, and the corrected driver waits for rendered history rows. An initial restart scoring check expected null while the API labels it Unassigned; raw observations and the first scoring are retained, and the corrected predicate was verified on a real subsequent restart. These are verification-harness corrections, not application fixes or altered Task 05 metrics.
