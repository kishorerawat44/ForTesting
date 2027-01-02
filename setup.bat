@echo off
REM JN MailPilot — one-time setup for Windows. Safe to re-run.
setlocal EnableDelayedExpansion
cd /d "%~dp0"

echo ============================================
echo  JN MailPilot — Setup
echo ============================================
echo.

REM --- Find Python: prefer "py" launcher, fall back to python on PATH ---
set "PY=python"
py --version >nul 2>nul
if not errorlevel 1 set "PY=py -3"
%PY% --version >nul 2>nul
if errorlevel 1 (
  echo [ERROR] Python not found.
  echo         Install Python 3.11+ from https://www.python.org/downloads/
  echo         IMPORTANT: tick "Add python.exe to PATH" in the installer.
  echo         Close this window, reopen it, and run setup.bat again.
  pause
  exit /b 1
)
for /f "tokens=2" %%v in ('%PY% --version 2^>^&1') do set "PYVER=%%v"
echo [1/4] Python found: %PYVER%

REM --- Backend venv + dependencies ---
if not exist "backend\.venv\Scripts\python.exe" (
  echo       Creating Python virtual environment...
  %PY% -m venv backend\.venv
  if errorlevel 1 (
    echo [ERROR] Could not create the virtual environment.
    pause
    exit /b 1
  )
)
echo       Installing backend dependencies (may take a minute)...
backend\.venv\Scripts\python -m pip install --quiet --upgrade pip >nul 2>nul
backend\.venv\Scripts\python -m pip install --quiet -r backend\requirements.txt
if errorlevel 1 (
  echo [ERROR] Backend dependency install failed.
  echo         Check your internet connection and run setup.bat again.
  pause
  exit /b 1
)
echo [2/4] Backend dependencies installed.

REM --- Node.js + frontend dependencies ---
where npm >nul 2>nul
if errorlevel 1 (
  echo [ERROR] Node.js not found.
  echo         Install Node 20 LTS from https://nodejs.org/ (tick "Add to PATH").
  echo         Close this window, reopen it, and run setup.bat again.
  pause
  exit /b 1
)
for /f "tokens=1" %%v in ('node --version 2^>^&1') do set "NODEVER=%%v"
echo       Node.js found: %NODEVER
echo       Installing frontend dependencies (may take a minute)...
pushd frontend
call npm install --silent
if errorlevel 1 (
  popd
  echo [ERROR] npm install failed. Check your internet connection and retry.
  pause
  exit /b 1
)
popd
echo [3/4] Frontend dependencies installed.

REM --- .env file ---
if not exist ".env" (
  copy ".env.example" ".env" >nul
  echo [4/4] Created .env from .env.example ^(defaults are fine to start^).
) else (
  echo [4/4] .env already exists — keeping it.
)

REM --- Initialize the database via Alembic migrations ---
echo       Preparing database...
pushd backend
.venv\Scripts\python -m alembic upgrade head >nul 2>nul
if errorlevel 1 (
  echo       [WARN] Database migration reported an issue — the app will retry on first start.
)
popd

echo.
echo ============================================
echo  Setup complete!
echo.
echo  Next:  run start.bat  — it opens the dashboard at http://127.0.0.1:5173
echo  Then:  in the app, open "AI Settings" and follow the 4-step LM Studio guide.
echo.
echo  If anything fails, run check-setup.bat for a diagnosis.
echo ============================================
pause
endlocal
