@echo off
REM JN MailPilot — start backend + frontend and open the dashboard
setlocal EnableDelayedExpansion
cd /d "%~dp0"

echo ============================================
echo  JN MailPilot — starting
echo ============================================

REM --- Preflight checks with clear guidance ---
if not exist "backend\.venv\Scripts\python.exe" (
  echo [ERROR] Backend is not set up yet.
  echo         Run setup.bat first, then run start.bat again.
  pause
  exit /b 1
)
if not exist "frontend\node_modules" (
  echo [ERROR] Frontend is not set up yet.
  echo         Run setup.bat first, then run start.bat again.
  pause
  exit /b 1
)
if not exist "data" mkdir data

REM --- Warn if ports are already in use ---
netstat -ano | findstr ":8000 " | findstr "LISTENING" >nul 2>nul
if not errorlevel 1 (
  echo [WARN] Port 8000 is already in use — the backend may already be running.
  echo        If the dashboard misbehaves, run stop.bat first, then start.bat again.
)
netstat -ano | findstr ":5173 " | findstr "LISTENING" >nul 2>nul
if not errorlevel 1 (
  echo [WARN] Port 5173 is already in use — the frontend may already be running.
)

echo [1/3] Starting backend on http://127.0.0.1:8000 ...
start "JN MailPilot Backend" cmd /k "cd /d %~dp0backend && .venv\Scripts\python -m uvicorn app.main:app --host 127.0.0.1 --port 8000"

REM --- Wait for the backend to actually answer (up to ~20s) ---
echo       Waiting for backend to respond...
set /a TRIES=0
:wait_backend
set /a TRIES+=1
curl -s -o nul -w "%%{http_code}" http://127.0.0.1:8000/api/health 2>nul | findstr "200" >nul 2>nul
if not errorlevel 1 goto backend_ready
if %TRIES% GEQ 20 (
  echo [WARN] Backend did not answer in 20 seconds. Check the "JN MailPilot Backend" window for errors.
  goto start_frontend
)
timeout /t 1 /nobreak >nul
goto wait_backend

:backend_ready
echo       Backend is up.

:start_frontend
echo [2/3] Starting frontend on http://127.0.0.1:5173 ...
start "JN MailPilot Frontend" cmd /k "cd /d %~dp0frontend && npm run dev"

REM --- Wait for the frontend port, then open the browser ---
set /a TRIES=0
:wait_frontend
set /a TRIES+=1
netstat -ano | findstr ":5173 " | findstr "LISTENING" >nul 2>nul
if not errorlevel 1 goto open_browser
if %TRIES% GEQ 30 (
  echo [WARN] Frontend did not start in 30 seconds. Check the "JN MailPilot Frontend" window for errors.
  goto done
)
timeout /t 1 /nobreak >nul
goto wait_frontend

:open_browser
echo [3/3] Opening dashboard in your browser...
start "" "http://127.0.0.1:5173"

:done
echo.
echo ============================================
echo  JN MailPilot is running.
echo    Dashboard : http://127.0.0.1:5173
echo    Backend   : http://127.0.0.1:8000  ^(API docs at /docs^)
echo.
echo  To connect AI: in the app open "AI Settings" and follow the guide.
echo  To stop      : run stop.bat
echo ============================================
endlocal
