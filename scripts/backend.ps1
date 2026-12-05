$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path $PSScriptRoot -Parent
Set-Location -LiteralPath $projectRoot
if (Get-NetTCPConnection -State Listen -LocalPort 8000 -ErrorAction SilentlyContinue) {
    throw 'Port 8000 is occupied. Leave that process intact and choose a coordinated API/origin configuration.'
}
& backend/.venv/Scripts/python.exe -m uvicorn app.main:create_app --factory --app-dir backend --host localhost --port 8000 --no-access-log
if ($LASTEXITCODE -ne 0) { throw 'Backend startup failed.' }
