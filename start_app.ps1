# start_app.ps1
# Launches the FastAPI backend and the React frontend in two new windows.
# Run from anywhere: paths are resolved relative to this script.

$root = $PSScriptRoot
$frontend = Join-Path $root "frontend"

Write-Host "============================="
Write-Host "  Starting SKGG Application"
Write-Host "============================="

Start-Process powershell -WorkingDirectory $root -ArgumentList "-NoExit", "-Command", "Write-Host 'Starting FastAPI backend on port 8000...'; python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000"

Start-Process powershell -WorkingDirectory $frontend -ArgumentList "-NoExit", "-Command", "Write-Host 'Starting Vite dev server...'; npm run dev"

Write-Host "`nTwo new windows will open for the backend and frontend logs."
Write-Host "Open http://localhost:5173/ in your browser."
