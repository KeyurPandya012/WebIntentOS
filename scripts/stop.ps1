$ErrorActionPreference='Stop'
$projectRoot=Split-Path $PSScriptRoot -Parent
$statePath=Join-Path $projectRoot '.tmp/native-launch/active.json'
if (-not (Test-Path -LiteralPath $statePath)) { Write-Host 'No launcher record. Manually started servers remain untouched; use Ctrl+C in their terminals.'; return }
$record=Get-Content -LiteralPath $statePath -Raw | ConvertFrom-Json
if ($record.workspace -ne $projectRoot) { throw 'Launcher record belongs to another workspace; nothing stopped.' }
$unresolved=$false
foreach ($entry in @($record.processes)) {
 $proc=Get-Process -Id $entry.pid -ErrorAction SilentlyContinue
 if (-not $proc) { continue }
 if ($proc.StartTime.ToUniversalTime().Ticks.ToString() -ne $entry.start_ticks -or $proc.Path -ne $entry.executable) {
  Write-Warning "PID $($entry.pid) identity differs from launcher record; left untouched."; $unresolved=$true; continue
 }
 Stop-Process -Id $proc.Id -ErrorAction Stop
 Write-Host "Stopped launcher $($entry.name)."
}
if ($unresolved) { throw 'Preserved unmatched processes and launcher record for inspection.' }
Remove-Item -LiteralPath $statePath
Write-Host 'Launcher services stopped. Databases, fixtures and logs preserved.'
