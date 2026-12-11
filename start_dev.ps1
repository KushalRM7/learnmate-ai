# Launch LEARNMATE AI Backend (port 8000) and Frontend (port 5173)
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path

$BackendProc = Start-Process -FilePath "$Root\backend\.venv\Scripts\python.exe" `
  -ArgumentList "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8000" `
  -WorkingDirectory "$Root\backend" `
  -PassThru

Write-Host "Started FastAPI Backend (PID $($BackendProc.Id)) on http://127.0.0.1:8000"

$env:PATH = "C:\Users\LENOVO\AppData\Local\Programs\nodejs;" + $env:PATH
Set-Location "$Root\frontend"
Write-Host "Starting Vite Frontend on http://localhost:5173 ..."
try {
  & npm.cmd run dev
} finally {
  if (!$BackendProc.HasExited) {
    Stop-Process -Id $BackendProc.Id -Force
  }
}
