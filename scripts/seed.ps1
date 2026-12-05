param([switch]$ResetDemo, [switch]$ValidateOnly)
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path $PSScriptRoot -Parent
Set-Location -LiteralPath $projectRoot
$env:PYTHONPATH = Join-Path $projectRoot 'backend'
$seedArgs = @('-m', 'app.db.seed')
if ($ResetDemo) { $seedArgs += '--reset-demo' }
if ($ValidateOnly) { $seedArgs += '--validate-only' }
& backend/.venv/Scripts/python.exe @seedArgs
if ($LASTEXITCODE -ne 0) { throw 'Demo seed/validation failed; existing data was not replaced.' }
