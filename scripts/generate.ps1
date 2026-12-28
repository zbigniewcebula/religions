# Generate the historical Git branches. Run from anywhere:
#   powershell -ExecutionPolicy Bypass -File scripts\generate.ps1
$ErrorActionPreference = "Stop"
$python = Get-Command python -ErrorAction SilentlyContinue
if (-not $python) { $python = Get-Command py -ErrorAction SilentlyContinue }
if (-not $python) { Write-Error "Python 3 was not found on PATH."; exit 1 }
& $python.Source (Join-Path $PSScriptRoot "generate.py") @args
exit $LASTEXITCODE
