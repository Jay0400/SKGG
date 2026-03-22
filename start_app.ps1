# start_app.ps1
# Helper script to launch both the backend and frontend for the SKGG App.

Write-Host "============================="
Write-Host "  Starting SKGG Application"
Write-Host "============================="

# Start the FastAPI Backend in a new PowerShell window
Start-Process powershell -ArgumentList "-NoExit -Command `"cd 'c:\Users\Jay Karki\OneDrive - AlgoLeap Technologies Pvt Ltd\Documents\Python\SKGG'; Write-Host 'Starting FastAPI Backend on port 8000...'; uvicorn backend.app.main:app --host 127.0.0.1 --port 8000`""

# Start the React Frontend in a new PowerShell window
Start-Process powershell -ArgumentList "-NoExit -Command `"cd 'c:\Users\Jay Karki\OneDrive - AlgoLeap Technologies Pvt Ltd\Documents\Python\SKGG\frontend'; Write-Host 'Starting Vite Frontend React Dev Server...'; npm run dev`""

Write-Host "`n✅ Commands dispatched successfully!"
Write-Host "-> Two new terminal windows will appear for your backend and frontend logs."
Write-Host "-> Go to http://localhost:5173/ in your browser to view the app!"
Write-Host "`n(You can close this window at any time)"
