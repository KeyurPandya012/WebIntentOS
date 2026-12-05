$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path $PSScriptRoot -Parent
Set-Location -LiteralPath (Join-Path $projectRoot 'frontend')
if (Get-NetTCPConnection -State Listen -LocalPort 5173 -ErrorAction SilentlyContinue) {
    throw 'Port 5173 is occupied. Leave that process intact and coordinate any origin change.'
}
npm run dev
if ($LASTEXITCODE -ne 0) { throw 'Frontend startup failed.' }
