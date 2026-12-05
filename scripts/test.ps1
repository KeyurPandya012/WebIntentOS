param([switch]$Browser)
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path $PSScriptRoot -Parent
Set-Location -LiteralPath $projectRoot
$env:PYTHONPATH = Join-Path $projectRoot 'backend'
& backend/.venv/Scripts/python.exe -m pytest backend/tests -q
if ($LASTEXITCODE -ne 0) { throw 'Backend tests failed.' }
Push-Location frontend
try {
    npm test
    if ($LASTEXITCODE -ne 0) { throw 'Frontend tests failed.' }
    npm run build
    if ($LASTEXITCODE -ne 0) { throw 'Frontend build failed.' }
    if ($Browser) {
        Write-Host 'Browser tests need ports 8000 and 5173 free; they use an isolated test database and installed Microsoft Edge.'
        npm run smoke
        if ($LASTEXITCODE -ne 0) { throw 'Browser smoke tests failed.' }
    }
} finally { Pop-Location }
