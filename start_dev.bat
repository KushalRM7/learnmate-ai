@echo off
setlocal

set "ROOT=%~dp0"
if "%ROOT:~-1%"=="\" set "ROOT=%ROOT:~0,-1%"

echo Starting LEARNMATE AI Backend on http://127.0.0.1:8000 ...
cd /d "%ROOT%\backend"
start /B "" ".venv\Scripts\python.exe" -m uvicorn app.main:app --host 127.0.0.1 --port 8000

echo Waiting for backend health check...
powershell -NoProfile -Command "for ($i = 0; $i -lt 20; $i++) { try { $r = Invoke-RestMethod -Uri 'http://127.0.0.1:8000/api/health' -TimeoutSec 2; if ($r.status -eq 'ok') { Write-Host 'Backend ready!'; exit 0 } } catch {}; Start-Sleep -Milliseconds 500 }; Write-Host 'Backend did not respond in time.'; exit 1"
if errorlevel 1 (
  echo Failed to start FastAPI backend. Check Python venv in backend\.venv.
  pause
  exit /b 1
)

echo Starting LEARNMATE AI Frontend on http://localhost:5173 ...
set "PATH=C:\Users\LENOVO\AppData\Local\Programs\nodejs;%PATH%"
cd /d "%ROOT%\frontend"
call npm.cmd run dev
