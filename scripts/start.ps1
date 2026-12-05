param([switch]$Demo,[switch]$CheckOnly,[switch]$SetDemoPassword)
$ErrorActionPreference='Stop'
if ($SetDemoPassword -and (-not $Demo -or $CheckOnly)) { throw '-SetDemoPassword requires -Demo and cannot be combined with -CheckOnly.' }
$projectRoot=Split-Path $PSScriptRoot -Parent
Set-Location -LiteralPath $projectRoot
$pythonPath=Join-Path $projectRoot 'backend/.venv/Scripts/python.exe'
$vitePath=Join-Path $projectRoot 'frontend/node_modules/vite/bin/vite.js'
if (-not (Test-Path -LiteralPath $pythonPath) -or -not (Test-Path -LiteralPath $vitePath)) { throw 'Dependencies missing. Run .\scripts\setup.ps1 first.' }
$nodePath=(Get-Command node -ErrorAction Stop).Source
$nodeVersion=& $nodePath --version
if ($LASTEXITCODE -ne 0 -or $nodeVersion -notmatch '^v(\d+)\.' -or [int]$Matches[1] -lt 24) { throw 'Node 24 or later is required; this release was tested with Node 24.' }
# Refuse occupied ports, including localhost IPv6. No process is stopped or reused.
foreach ($port in @(8000,5173)) {
 if (Get-NetTCPConnection -State Listen -LocalPort $port -ErrorAction SilentlyContinue) { throw "Port $port is occupied. Stop its known server or coordinate configuration; no process was changed." }
}
$folder=Join-Path $projectRoot '.tmp/native-launch'
New-Item -ItemType Directory -Path $folder -Force | Out-Null
$statePath=Join-Path $folder 'active.json'
if (Test-Path -LiteralPath $statePath) { throw 'A launcher record already exists. Run .\scripts\stop.ps1 to reconcile only its recorded processes.' }
$names=@('APP_ENV','DATABASE_URL','SESSION_SECRET','FRONTEND_ORIGIN','COOKIE_SECURE','SIMULATED_PAYMENTS_ONLY','SERVE_FRONTEND','VITE_API_BASE_URL')
$previous=@{};foreach ($name in $names) { $previous[$name]=[Environment]::GetEnvironmentVariable($name,'Process') }
$started=@()
try {
 if ($Demo) {
  if (-not (Test-Path -LiteralPath '.tmp/task06-demo/local.json')) {
   if ($CheckOnly) { throw 'Prepare a recording fixture with start.ps1 -Demo (interactive password prompt) before -CheckOnly.' }
   & $pythonPath scripts/prepare_demo.py
   if ($LASTEXITCODE -ne 0) { throw 'Isolated recording fixture preparation failed; owner database untouched.' }
  }
  try { $recordingConfig=Get-Content '.tmp/task06-demo/local.json' -Raw | ConvertFrom-Json }
  catch { throw 'Recording configuration could not be read; values withheld. Preserve the file and inspect privately.' }
  $expectedDb='sqlite:///'+((Join-Path $projectRoot '.tmp/task06-demo/recording.db').Replace('\','/'))
  if ($recordingConfig.database_url -ne $expectedDb -or $recordingConfig.fixture_version -ne 'webintentos-demo-v1.1') { throw 'Recording configuration path/marker mismatch; refused.' }
  $env:APP_ENV='development';$env:DATABASE_URL=$recordingConfig.database_url;$env:SESSION_SECRET=$recordingConfig.session_secret
  $env:FRONTEND_ORIGIN='http://localhost:5173';$env:COOKIE_SECURE='false';$env:SIMULATED_PAYMENTS_ONLY='true';$env:SERVE_FRONTEND='false'
 }
 & $pythonPath -m pip check
 if ($LASTEXITCODE -ne 0) { throw 'Python dependency consistency check failed. Run setup.ps1.' }
 & $pythonPath scripts/local_preflight.py
 if ($LASTEXITCODE -ne 0) { throw 'Startup validation failed; no service started.' }
 if ($SetDemoPassword) {
  $previousPythonPath=[Environment]::GetEnvironmentVariable('PYTHONPATH','Process')
  $env:PYTHONPATH=Join-Path $projectRoot 'backend'
  try {
   & $pythonPath backend/scripts/set_passwords.py
   if ($LASTEXITCODE -ne 0) { throw 'Recording password configuration failed.' }
  } finally { [Environment]::SetEnvironmentVariable('PYTHONPATH',$previousPythonPath,'Process') }
 }
 if ($CheckOnly) { Write-Host 'Preflight passed. No services started and no data reset.'; return }
 $env:VITE_API_BASE_URL='http://localhost:8000/api/v1'
 $stamp=Get-Date -Format 'yyyyMMdd-HHmmss-fff'
 $specs=@(
  @{name='backend';exe=$pythonPath;args='-m uvicorn app.main:create_app --factory --app-dir backend --host localhost --port 8000 --no-access-log';cwd=$projectRoot},
  @{name='frontend';exe=$nodePath;args=('"'+$vitePath+'" --host localhost --port 5173 --strictPort');cwd=(Join-Path $projectRoot 'frontend')}
 )
 foreach ($spec in $specs) {
  $proc=Start-Process -FilePath $spec.exe -ArgumentList $spec.args -WorkingDirectory $spec.cwd -WindowStyle Hidden -PassThru -RedirectStandardOutput (Join-Path $folder ($stamp+'-'+$spec.name+'.out.log')) -RedirectStandardError (Join-Path $folder ($stamp+'-'+$spec.name+'.err.log'))
  $started+=@{name=$spec.name;pid=$proc.Id;start_ticks=$proc.StartTime.ToUniversalTime().Ticks.ToString();executable=$spec.exe}
  @{workspace=$projectRoot;mode=$(if($Demo){'isolated-recording'}else{'owner-local'});processes=$started} | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath $statePath -Encoding UTF8
 }
 & $pythonPath scripts/local_preflight.py --wait
 if ($LASTEXITCODE -ne 0) { throw 'Services did not become ready; see launch logs.' }
 foreach ($entry in $started) {
  $running=Get-Process -Id $entry.pid -ErrorAction SilentlyContinue
  if (-not $running -or $running.StartTime.ToUniversalTime().Ticks.ToString() -ne $entry.start_ticks) { throw 'A launched service exited during startup; inspect its log.' }
 }
 Write-Host "Mode: $(if($Demo){'isolated recording database'}else{'existing owner database (preserved)'})"
 Write-Host 'Application: http://localhost:5173  API: http://localhost:8000  Health: http://localhost:8000/health  Readiness: http://localhost:8000/ready'
 Write-Host 'Stop both launcher services: .\scripts\stop.ps1. Logs: .tmp/native-launch. No database was reset.'
} catch {
 if ($started.Count -gt 0) { & (Join-Path $PSScriptRoot 'stop.ps1') }
 throw
} finally {
 foreach ($name in $names) { [Environment]::SetEnvironmentVariable($name,$previous[$name],'Process') }
}
