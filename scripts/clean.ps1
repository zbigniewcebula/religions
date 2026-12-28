# Remove only the generated history branches. Run from anywhere:
#   powershell -ExecutionPolicy Bypass -File scripts\clean.ps1
$ErrorActionPreference = "Stop"
$python = Get-Command python -ErrorAction SilentlyContinue
if (-not $python) { $python = Get-Command py -ErrorAction SilentlyContinue }
if (-not $python) { Write-Error "Python 3 was not found on PATH."; exit 1 }
& $python.Source (Join-Path $PSScriptRoot "clean.py") @args
exit $LASTEXITCODE
