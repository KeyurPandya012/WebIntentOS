$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path $PSScriptRoot -Parent
Set-Location -LiteralPath $projectRoot
function Check-Exit { if ($LASTEXITCODE -ne 0) { throw "Setup command failed with exit code $LASTEXITCODE" } }
if (-not (Test-Path -LiteralPath 'backend/.venv/Scripts/python.exe')) {
    python -m venv backend/.venv
    Check-Exit
}
& backend/.venv/Scripts/python.exe -m pip install -r backend/requirements.lock.txt --index-url https://pypi.org/simple
Check-Exit
Push-Location frontend
try {
    npm ci --offline --no-audit --no-fund
    if ($LASTEXITCODE -ne 0) {
        Write-Host 'Cache incomplete. Trying the public registry with a command-local offline override.'
        npm ci --offline=false --registry=https://registry.npmjs.org/ --no-audit --no-fund --fetch-retries=1 --fetch-timeout=30000
        Check-Exit
    }
} finally { Pop-Location }
& backend/.venv/Scripts/python.exe scripts/configure_local.py
Check-Exit
& backend/.venv/Scripts/python.exe -m alembic -c backend/alembic.ini upgrade head
Check-Exit
Write-Host 'Setup complete. Next: ./scripts/seed.ps1 (prompts for a local demo password).'
