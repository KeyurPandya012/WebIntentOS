$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path $PSScriptRoot -Parent
Set-Location -LiteralPath $projectRoot
$env:PYTHONPATH = Join-Path $projectRoot 'backend'
& backend/.venv/Scripts/python.exe backend/scripts/set_passwords.py
if ($LASTEXITCODE -ne 0) { throw 'Demo password setup failed.' }
