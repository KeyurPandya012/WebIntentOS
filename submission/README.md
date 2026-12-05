# WebIntentOS local submission package

**From User Intent to Verified Action** · Web Development · challenge SNH-WD-05.

Prepared for Project Manager review under Task 06. This directory organizes materials and references original large assets without duplicating them. It does not contain owner registration/contact details, a published repository URL, an exported/uploaded deck or a recorded video. The assigned submission Project ID is still owner-supplied. Nothing has been pushed, hosted or submitted.

| Deliverable | Exact source |
| --- | --- |
| Project overview / setup | [README](../README.md) |
| Slide-by-slide content in official order | [PRESENTATION_CONTENT.md](../docs/PRESENTATION_CONTENT.md) |
| Genuine screenshots and measured figures | [ASSET_INDEX.md](ASSET_INDEX.md), [presentation/assets.json](presentation/assets.json) |
| Architecture / workflow | [diagrams/architecture.svg](diagrams/architecture.svg), [diagrams/workflow.svg](diagrams/workflow.svg), editable `.mmd` beside each |
| Owner video recording plan, target 4:45 | [DEMO_VIDEO_SCRIPT.md](../docs/DEMO_VIDEO_SCRIPT.md) |
| Isolated fixture / password / rehearsal procedure | [DEMO_RUNBOOK.md](../docs/DEMO_RUNBOOK.md), [QUICK_DEMO_COMMANDS.md](../docs/QUICK_DEMO_COMMANDS.md) |
| Submission text and required owner links | [HACKATHON_SUBMISSION.md](../docs/HACKATHON_SUBMISSION.md) |
| Actual numerical results | [FINAL_EVALUATION_SUMMARY.md](../docs/FINAL_EVALUATION_SUMMARY.md), [raw/results](../benchmarks/README.md) |
| Release verification / checklist | [release-verification.json](release-verification.json), [RELEASE_CHECKLIST.md](RELEASE_CHECKLIST.md) |
| Deployment preparation and local-only status | [DEPLOYMENT.md](../docs/DEPLOYMENT.md) |
| AI / third-party / licensing | [AI_USE_DISCLOSURE.md](../docs/AI_USE_DISCLOSURE.md), [THIRD_PARTY_NOTICES.md](../docs/THIRD_PARTY_NOTICES.md), [dependencies.json](dependencies.json), [notice texts](THIRD_PARTY_NOTICES.txt) |
| Limits and remaining manual actions | [KNOWN_LIMITATIONS.md](../docs/KNOWN_LIMITATIONS.md), [Task 06 report](../docs/TASK_06_COMPLETION_REPORT.md) |

The repository is the primary source package. `scripts/package_release.py` also creates local source/runtime ZIPs under ignored `.tmp/task06-release/`, with hashes and source checkpoint in `submission/release-artifacts.json`. The source archive includes clearly separated tests/benchmarks for reproducibility. The runtime archive includes application/migrations/built frontend and notices, excluding test fixture/fault-injection modules, secrets, databases and private logs. No archive is published automatically.

Owner actions: verify identity/assigned Project ID, assemble/export presentation, record and inspect the real ≤5-minute video, authorize source publication if desired, upload materials, test all required links signed out, and submit manually before the official deadline. See the official-source links in the form-copy document. Local preparation is complete independently of those public actions.

## Reproduce release checks and packages

Stop existing servers before browser regression. Use installed locked dependencies and Edge. The QA exporter reads these exact log/JUnit paths; all writes/tests use isolated fixtures.

```powershell
New-Item -ItemType Directory -Force .tmp | Out-Null
.\scripts\seed.ps1 -ValidateOnly | Out-File .tmp/task06-owner-before.json -Encoding UTF8
$env:PYTHONPATH = (Resolve-Path backend).Path
backend/.venv/Scripts/python.exe -m pytest backend/tests -q --basetemp=.tmp/task06-reproduce --tb=short -o junit_family=xunit1 --junitxml=.tmp/task06-final.xml *> .tmp/task06-final-backend.txt
# Check each command's exit code before continuing:
Push-Location frontend
npm test *> ../.tmp/task06-final-frontend.txt
npm run build *> ../.tmp/task06-final-build.txt
npm run smoke *> ../.tmp/task06-final-browser.txt
Pop-Location
.\scripts\seed.ps1 -ValidateOnly | Out-File .tmp/task06-owner-after.json -Encoding UTF8
backend/.venv/Scripts/python.exe scripts/verify_release.py
backend/.venv/Scripts/python.exe scripts/prepare_submission_assets.py
backend/.venv/Scripts/python.exe scripts/write_release_report.py
backend/.venv/Scripts/python.exe scripts/validate_submission.py --allow-unpackaged
```

The report generator describes this accepted release run; changing timing/protocol requires updating its observed-run narrative too. The native startup/occupied-port/stop observations in the checked-in JSON are actual Task 06 lifecycle observations. Re-running the QA exporter replaces its evidence JSON; perform and record the native lifecycle checks again for a new release.

After reviewing and locally committing the intended release files (packaging requires a clean tree):

```powershell
backend/.venv/Scripts/python.exe scripts/package_release.py
backend/.venv/Scripts/python.exe scripts/validate_submission.py
backend/.venv/Scripts/python.exe scripts/audit_secrets.py
```

Packaging generates the ignored ZIPs and updates `release-artifacts.json` with the archived source checkpoint, entries, sizes and SHA-256 hashes. Review and commit that manifest separately. It intentionally does not include itself retroactively in the archive it describes. No publishing occurs.
