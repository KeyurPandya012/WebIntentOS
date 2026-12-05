# Safe owner recording runbook

## Prepare the workspace

Use PowerShell in the repository root. Run `scripts/setup.ps1` if dependencies are missing. Preserve the owner `.env`, database and credentials. Never run owner `seed.ps1 -ResetDemo` for rehearsal.

If the app was started by the launcher, run `scripts/stop.ps1`. For separate-terminal servers use Ctrl+C in those exact terminals. The launcher refuses occupied ports 8000/5173 and never kills their occupants. A stale launcher record must be reconciled with `stop.ps1`, which checks PID creation time and executable before stopping it.

```powershell
cd B:\SpectoVX
.\scripts\start.ps1 -Demo
```

On first launch, enter and confirm a 12+ character password at the secure prompt. This creates **only** `.tmp/task06-demo/recording.db`, migrates it and seeds fixture `webintentos-demo-v1.1`. It stores a separate random session secret in ignored `.tmp/task06-demo/local.json`. Treat that file as private. Neither value is printed or committed. Existing recording data is preserved on later launches.

If a recording fixture already exists and you need your own password:

```powershell
.\scripts\start.ps1 -Demo -SetDemoPassword
```

This updates only recognized recording accounts and revokes their sessions. It preserves business data. The script restores its parent environment after spawning the two child services. Owner configuration remains untouched. Do not pass passwords in command-line arguments or paste them into chat.

The real recording app is at **http://localhost:5173**. API **http://localhost:8000**, health `/health`, readiness `/ready`. Sign in using the exact accounts in [README](../README.md). Use a private browser window or sign out of owner sessions first. The recording database has a different signing secret; old sessions cannot cross over.

## Before recording

1. Confirm launcher mode says **isolated recording database** and all three readiness checks returned HTTP 200.
2. Use 1440×1050 or a readable 16:9 browser viewport at 100% zoom. Hide password entry, developer tools, `.env`, secret files and browser storage.
3. Use Operations Manager `ops.a` for the main flow and Analyst `analyst.a` for denial. Administrator `admin` and Support Agent `support.a` are available for optional role checks.
4. Confirm TKT-002 starts unassigned (version 1) and PAY-0102 starts captured INR 5,000 with no new simulation refund. Prior rehearsal writes persist; use a fresh recording fixture for a fresh take.
5. Follow [the 4:45 script](DEMO_VIDEO_SCRIPT.md). The fixed business clock remains 5 December 2026 12:00 Asia/Kolkata, so use explicit November 2026 report dates.
6. Keep the actual-result slide ready from presentation slide 9 and use genuine Task 05 charts. Do not relabel the scripted study as a human study.

## Repeat a take without touching owner data

Stop recording services first. Archive the exact recording directory locally rather than deleting or resetting an unknown path. The archive contains a local secret and password hashes; keep it private under ignored `.tmp/`.

```powershell
.\scripts\stop.ps1
$recordingRoot = [IO.Path]::GetFullPath((Join-Path $PWD '.tmp/task06-demo'))
$expectedRoot = [IO.Path]::GetFullPath('B:\SpectoVX\.tmp\task06-demo')
if ($recordingRoot -ne $expectedRoot) { throw 'Unexpected recording path; stop and inspect.' }
if (-not (Test-Path -LiteralPath (Join-Path $recordingRoot 'local.json'))) { throw 'No recognized recording configuration; stop and inspect.' }
$archiveRoot = Join-Path (Split-Path $recordingRoot -Parent) ('task06-demo-archive-' + (Get-Date -Format 'yyyyMMdd-HHmmss-fff'))
Move-Item -LiteralPath $recordingRoot -Destination $archiveRoot
.\scripts\start.ps1 -Demo
```

The resolved source is explicitly checked inside this workspace. This does not move `data/`, `.env`, owner databases, or unrelated files. On another checkout, intentionally update the explicit expected path after checking it. Never copy an owner database into a public asset directory. The new recording launch prompts for a new password and preserves the private archived take.

## Failures and truthful presentation

No fault injection runs in the recording launcher. Normal successful workflows may show zero retries. For recovery explanation use `benchmarks/screenshots/QA-recovery.png` and label it **isolated regression fixture: one injected transient export failure**. Do not imply that still image is a live recording action. If UI acknowledgment is pending, use History and Open result view for the same actor. Never create a new refund solely to repair presentation.

If startup fails, inspect `.tmp/native-launch/*.err.log` locally. Do not publish logs until secret-scanned. If a port belongs to another program, coordinate it manually. If a DB/config marker is unexpected, preserve it and investigate. No launcher branch resets business records.

## Finish

Run `scripts/stop.ps1`. Restore the ordinary owner app with `scripts/start.ps1` if desired. Sign out before switching fixtures. Keep the recording fixture private. The owner records and reviews the actual video, ensures duration ≤5:00, uploads it and tests its link. No video has been fabricated, recorded or uploaded by this task.
