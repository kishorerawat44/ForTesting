@echo off
REM JN MailPilot — start backend + frontend and open the dashboard
setlocal
cd /d "%~dp0"

if not exist "backend\.venv\Scripts\python.exe" (
  echo [ERROR] Backend not set up. Run setup.bat first.
  pause
  exit /b 1
)
if not exist "frontend\node_modules" (
  echo [ERROR] Frontend not set up. Run setup.bat first.
  pause
  exit /b 1
)

if not exist "data" mkdir data

echo Starting JN MailPilot backend on http://127.0.0.1:8000 ...
start "JN MailPilot Backend" cmd /k "cd /d %~dp0backend && .venv\Scripts\python -m uvicorn app.main:app --host 127.0.0.1 --port 8000"

timeout /t 2 /nobreak >nul

echo Starting JN MailPilot frontend on http://127.0.0.1:5173 ...
start "JN MailPilot Frontend" cmd /k "cd /d %~dp0frontend && npm run dev"

timeout /t 3 /nobreak >nul

echo Opening dashboard in your default browser...
start "" "http://127.0.0.1:5173"

echo.
echo JN MailPilot is running.
echo   Dashboard : http://127.0.0.1:5173
echo   Backend   : http://127.0.0.1:8000 (API docs at /docs)
echo.
echo Use stop.bat to stop both servers.
endlocal
