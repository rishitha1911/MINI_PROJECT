$ErrorActionPreference = "Stop"

Set-Location $PSScriptRoot

if (-not (Test-Path ".venv313/Scripts/python.exe")) {
  Write-Host "Python environment .venv313 not found."
  Write-Host "Please tell me and I will set it up for you."
  exit 1
}

if (-not (Test-Path "backend/src/models/crash_model.joblib")) {
  Write-Host "Model not found. Generating dataset and training model..."
  .venv313/Scripts/python.exe ml_model/generate_dataset.py
  .venv313/Scripts/python.exe ml_model/train.py
}

Write-Host "Starting backend on http://127.0.0.1:8001 ..."
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location '$PSScriptRoot'; .venv313/Scripts/uvicorn.exe backend.src.app:app --host 127.0.0.1 --port 8001"

Write-Host "Starting frontend on http://127.0.0.1:5173 ..."
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location '$PSScriptRoot/frontend'; npm run dev -- --host 127.0.0.1 --port 5173"

Start-Sleep -Seconds 3
Start-Process "http://127.0.0.1:5173"

Write-Host "Project started."
Write-Host "Frontend: http://127.0.0.1:5173"
Write-Host "Backend:  http://127.0.0.1:8001"
