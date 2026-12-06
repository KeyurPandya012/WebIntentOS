# Render Free temporary demonstration

Task 07B explicitly authorizes an ephemeral synthetic demo on the **existing** Free service `srv-dcafm2lg1s2s73autbgg`, repository `KeyurPandya012/WebIntentOS`, main branch. No paid plan, disk, second service or real payment provider is used. Assigned URL: **https://webintentos-klb6.onrender.com**. Consult [Task 07B report](TASK_07B_COMPLETION_REPORT.md) for actual deployment verification status.

## Profiles

| Profile | Storage and initialization |
| --- | --- |
| `DEPLOYMENT_PROFILE=free-demo` | Automatic safe initialization only when the isolated ephemeral DB is absent; no mount required. Existing recognized public-demo DB/passwords/writes are preserved |
| `DEPLOYMENT_PROFILE=persistent` | Original mount enforcement and explicit first-initialization gate retained. Template `deploy/render.persistent.yaml` is a paid candidate and is **not** applied in Task 07B |

`Dockerfile` and root `render.yaml` now default to the Free demonstration. Root Blueprint specifies Free compute, no disk, main, Docker and `/ready`; it is a configuration reference, not an instruction to create a duplicate service. The already-existing service is repaired through the official Render CLI/API.

Free defaults: production, Secure cookies, same-origin built frontend, simulation-only payments, one worker, data at `/tmp/webintentos-demo/webintentos.db`. Render's actual assigned HTTPS `RENDER_EXTERNAL_URL` supplies the origin. Explicit invalid production settings fail with field names and no input values. The deployment bootstrap does not load the owner's `.env`.

When absent, cryptographic session/judge secrets are generated into `.runtime-secrets.json` with private file permissions, outside `frontend/dist`. They are never logged or served. The authorized service also receives strong locally generated secret environment values via Render API, allowing the owner to obtain judge access privately. Administrator, Ops B and Analyst B remain disabled. Support B remains an assignment target with an unretained random credential.

## Judge access

- Analyst: `analyst.a@webintent.example`.
- Operations Manager: `ops.a@webintent.example` (private protected-action walkthrough only).
- Support: `support.a@webintent.example`.

Passwords are in the owner's ignored local **`.tmp/task07b-private/judge-login.txt`** and the authorized Render environment. Open the local file privately; do not copy it into GitHub, slides, screenshots or chat. That owner-facing text file excludes the server signing secret. Operational `judge-access.json` is also private and must never be shared. Do not publish an administrator credential. The public repository contains only names and generation logic, no actual judge password.

## Free hosting limits

Render Free sleeps with inactivity and can have a cold-start delay. **Filesystem loss during sleep, restart or redeployment can delete business mutations, sessions, workflow history, artifacts, audits and idempotency records.** The next boot creates a fresh approved synthetic fixture when the DB is absent. Authenticated sessions must sign in again. This is temporary demonstration storage, not cloud persistence. Never claim durable financial/audit guarantees beyond the lifetime of that DB. No real financial system exists.

Within the same recognized DB, ordinary app restarts preserve data and passwords. Unknown DB files or ordinary owner/recording fixtures are refused rather than reset. The bootstrap never uploads, opens or replaces the owner's local database. Explicit simulated filesystem-loss checks use only disposable `.tmp/task07b-tests/<unique>` fixtures.

## Reproduce verification

Use the existing backend venv and Node dependencies. Stop existing servers for the browser regression. Run the original backend/frontend/browser tests and build, plus:

```powershell
backend/.venv/Scripts/python.exe deploy/verify_free_profile.py
backend/.venv/Scripts/python.exe deploy/verify_preparation.py
python deploy/check_configuration.py
backend/.venv/Scripts/python.exe scripts/audit_secrets.py
backend/.venv/Scripts/python.exe deploy/audit_repository.py
```

The legacy persistent verifier writes its original evidence path; Task 07B keeps a separate snapshot and restores historical evidence afterward. The new free profile tests cover regeneration after filesystem loss, redacted diagnostics, private credentials, strong production settings, restricted accounts and retained mount enforcement. All Task 05 benchmark files remain unchanged.

Owner account access uses the official Render CLI authorization flow; no API key/password is requested in chat. `deploy/manage_render_free.py` verifies the exact service/repository/workspace and Free plan before scoped configuration. Local private files and CLI authorization state are never committed. No paid service is provisioned.

After the successful c1066b1 deployment and independent live checks, automatic deploys were paused on the existing service. This keeps evidence-only Git pushes from resetting the temporary demo. Runtime code is the tested correction; later source changes are evidence/tests/documentation only. Use the existing service's Manual Deploy or official CLI for a deliberate future code update. A fresh fixture was left for judges after testing.
