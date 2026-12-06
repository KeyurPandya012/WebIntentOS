# Developer setup

For product access, use the [live application](https://webintentos-klb6.onrender.com). This guide covers local development; it does not change the public hosting configuration.

## Prerequisites

The native workflow was verified on Windows 11 with Python **3.13.6**, Node **24.16.0**, npm **11.13.0**, Git and PowerShell. The launcher requires Node 24 or later. Microsoft Edge is needed for browser regression. Docker is not required for this native workflow. Dependency versions are in the repository lockfiles.

## Install and initialize a new checkout

```powershell
git clone https://github.com/KeyurPandya012/WebIntentOS.git
cd WebIntentOS
.\scripts\setup.ps1
# NEW empty database only; enter a private password at the secure prompt:
.\scripts\seed.ps1
.\scripts\start.ps1
```

Setup creates `backend/.venv`, installs locked Python packages from public PyPI and frontend packages via npm (cache first, public registry fallback), creates an ignored `.env` with a fresh signing secret if absent, and applies Alembic migrations. Existing configuration and business records are preserved. Seeding refuses a populated database. Respect organization-managed PowerShell policy.

**Existing database:** skip seeding. For a recognized local synthetic database, `scripts/passwords.ps1` securely configures account passwords and revokes sessions without changing business records. It refuses production/non-demo databases. Never commit `.env`, credentials or databases.

## Run and stop

| Local service | Development address |
| --- | --- |
| React application | http://localhost:5173 |
| FastAPI / development API documentation | http://localhost:8000 / http://localhost:8000/docs |
| Health / readiness | http://localhost:8000/health / http://localhost:8000/ready |

Use `localhost` consistently for origins and cookies. The launcher checks dependencies, configuration, migration/account state and ports, starts both services with hidden windows, and prints their addresses. It never resets data or terminates unrelated processes. Logs and process identity records are ignored under `.tmp/native-launch/`.

```powershell
.\scripts\start.ps1 -CheckOnly
.\scripts\start.ps1
# After use, stop only processes recorded by this launcher:
.\scripts\stop.ps1
```

Run preflight/start while those ports are free. If launched services are already running, stop them before starting again. Fallback: run `scripts/backend.ps1` and `scripts/frontend.ps1` in separate terminals; stop with Ctrl+C in each.

## Isolated walkthrough

Stop native services, then run `scripts/start.ps1 -Demo` to use a separate synthetic recording fixture. The first launch securely prompts for a private password; subsequent launches preserve that fixture. `scripts/start.ps1 -Demo -SetDemoPassword` updates its password through a secure prompt. This mode uses the normal application factory without test fault injection. See the [recording runbook](DEMO_RUNBOOK.md) for isolation and reset safeguards.

## Verify

```powershell
.\scripts\seed.ps1 -ValidateOnly
.\scripts\test.ps1
# Stop local servers first: browser tests use isolated fixtures on ports 8000/5173.
.\scripts\test.ps1 -Browser
backend/.venv/Scripts/python.exe scripts/audit_secrets.py
```

The test script runs backend/frontend checks and the production build; `-Browser` additionally runs real Edge regression. Test databases are separate from local business data. Browser regression refreshes historical screenshot paths, so inspect generated changes before committing. Do not regenerate frozen benchmark files during routine verification. For reproducible evaluation, follow the [benchmark protocol](../benchmarks/README.md) in a separate controlled run.

## Cloud profiles

The [Free demo guide](RENDER_FREE_DEMO.md) describes ephemeral Render hosting. The [persistent deployment guide](DEPLOYMENT.md) covers environments with durable storage. Native development configuration is not a production secret template.
