# GitHub readiness and exact publishing commands

**Not published.** No Git remote is configured. The owner must approve the exact destination URL and repository visibility before any remote write. Task 07 authorizes preparation, not an unspecified push. Authentication/payment/registration details belong in the owner's own account UI, never chat or source.

Current source includes application, locks, migrations, deterministic generator, scripts, tests, Task 05 raw measurements/figures, genuine screenshots, release materials and upstream notices. No owner database, `.env`, local private config, node_modules, venv or local ZIP is tracked. Known synthetic test-only password literals are confined to explicit tests/benchmarks; they are unrelated to any local or future judge password. Production Docker COPY/build context excludes fixture servers and benchmark hooks.

## Review before publishing

```powershell
cd B:\SpectoVX
git status --short
git log -3 --oneline
git remote -v
backend/.venv/Scripts/python.exe scripts/audit_secrets.py
backend/.venv/Scripts/python.exe deploy/audit_repository.py
git ls-files .env data .aws .codex .agents
```

The last command should print nothing. Read [repository-audit.json](../deploy/evidence/repository-audit.json) for actual tracked/historical checks and largest file sizes. The scan tests current configured secrets and token/private-key patterns in historical text blobs; it is not a proof against every unknown secret. PNG/SVG chart pairs and genuine screenshots are intentional submission evidence. No tracked file approaches GitHub's [100 MiB hard file limit](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github) in the reviewed tree. Keep accepted benchmark artifacts unchanged rather than dropping unfavorable results for repository size.

Review [third-party notices](THIRD_PARTY_NOTICES.md), `submission/THIRD_PARTY_NOTICES.txt` and dependency metadata. The owner has not selected an open-source license for original code. Choose licensing intentionally; do not imply a license grant merely by making a repository evaluator-accessible. Do not commit deployment passwords, signing secrets, private logs, DB backups, billing details or tokens. Blank `.env.example`, `.env.production.example` and `deploy/production.env.example` are field references, not credentials.

## Owner-run commands after exact destination approval

Create an **empty** repository in the owner-approved GitHub account with the approved visibility. Do not initialize a conflicting README/license/history there. Sign into GitHub through the owner's normal credential manager/browser flow. Then run:

```powershell
cd B:\SpectoVX
$approvedRepo = Read-Host 'Paste the exact owner-approved GitHub HTTPS repository URL'
if ($approvedRepo -notmatch '^https://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+(?:\.git)?$') { throw 'Use the reviewed GitHub repository URL, without tokens, query or fragment.' }
if (git remote) { throw 'A remote already exists. Inspect it privately before changing anything.' }
git remote add origin $approvedRepo
git remote -v
# Read-only destination inspection, then publish ONLY after approval:
git ls-remote origin
git push -u origin main
```

Do not embed a token in `$approvedRepo` or a command. Do not force-push, alter benchmark history, or publish an unrelated branch to resolve a destination conflict. Stop and coordinate if the remote contains existing work. This preparation did not execute any of the remote-write commands.

After publication, open the repository in a signed-out session and check evaluator access to README, code, diagrams and referenced figures. A private source repository needs explicit evaluator access. Authorize Render for only the approved repository. Automatic deploys stay off; deployment creation still requires explicit owner approval of account/cost. Source publication does not authorize paid hosting or hackathon submission.
