$ErrorActionPreference = "Stop"

Write-Host "Starting VoteVault Backend..."
$backendProcess = Start-Process -FilePath "powershell" -ArgumentList "-NoExit", "-Command", "cd backend; if (!(Test-Path .venv)) { python -m venv .venv }; .\.venv\Scripts\Activate.ps1; pip install -r requirements.txt; uvicorn main:app --reload --host 0.0.0.0 --port 8000" -PassThru

Write-Host "Starting VoteVault Celery Worker..."
$celeryProcess = Start-Process -FilePath "powershell" -ArgumentList "-NoExit", "-Command", "cd backend; .\.venv\Scripts\Activate.ps1; celery -A celery_app worker --loglevel=INFO" -PassThru

Write-Host "Starting VoteVault Frontend..."
$frontendProcess = Start-Process -FilePath "powershell" -ArgumentList "-NoExit", "-Command", "cd frontend; npm install; npm run dev" -PassThru

Write-Host "All services started in separate windows."
Write-Host "Close the spawned PowerShell windows to stop the services."
