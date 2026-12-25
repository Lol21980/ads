$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
$Venv = Join-Path $env:LOCALAPPDATA "population_analytics_venv"
$Python = Join-Path $Venv "Scripts\python.exe"
if (-not (Test-Path $Python)) {
    & py -3.12 -m venv $Venv
    if ($LASTEXITCODE -ne 0) { throw "Cannot create virtual environment" }
}
& $Python -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw "Dependency installation failed" }
if (-not (Test-Path "data\population.csv")) {
    & $Python -m src.download_wdi
    if ($LASTEXITCODE -ne 0) { throw "Data download failed" }
}
& $Python -m src.analysis
if ($LASTEXITCODE -ne 0) { throw "Analysis failed" }
& $Python -m src.exploration
if ($LASTEXITCODE -ne 0) { throw "Exploration failed" }
& $Python -m pytest -q
if ($LASTEXITCODE -ne 0) { throw "Tests failed" }
& $Python -m uvicorn src.service:app --host 127.0.0.1 --port 8000
