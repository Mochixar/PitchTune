$log = "C:\temp\vocal-viz\backend_supervisor.log"
while ($true) {
  "Starting backend: $(Get-Date -Format o)" | Out-File -FilePath $log -Append
  try {
    & "C:\temp\vocal-viz\.venv\Scripts\python.exe" -m uvicorn backend.app.main:app --port 8000 2>> $log
  } catch {
    "Process crashed: $_" | Out-File -FilePath $log -Append
  }
  "Restarting in 2s..." | Out-File -FilePath $log -Append
  Start-Sleep -Seconds 2
}
