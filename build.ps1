# One command rebuilds everything from inputs.py and data/*.csv:
#   powershell -ExecutionPolicy Bypass -File build.ps1
# Needs Python 3.12+ and desktop Excel for Windows (data tables, recalculation and sheet renders).
$ErrorActionPreference = "Stop"
Set-Location (Split-Path -Parent $MyInvocation.MyCommand.Path)

function Step($name, [scriptblock]$cmd) {
    Write-Host "==> $name" -ForegroundColor Cyan
    & $cmd
    if ($LASTEXITCODE -ne 0) { throw "$name failed" }
}

Step "Build Excel workbook"            { python build.py }
Step "Data tables and recalculation"   { powershell -NoProfile -ExecutionPolicy Bypass -File finalize.ps1 }
Step "Independent Python verification" { python verify.py | Out-Null }
Step "Build tearsheet"                 { python build_tearsheet.py }
Step "Export README images"            { powershell -NoProfile -ExecutionPolicy Bypass -File scripts/export_images.ps1 }
Step "Run tests"                       { python -m pytest -q }
Write-Host "Build complete." -ForegroundColor Green
