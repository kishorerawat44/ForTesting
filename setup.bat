@echo off
REM JN MailPilot — one-time setup for Windows
setlocal
cd /d "%~dp0"

echo ============================================
echo  JN MailPilot — Setup
echo ============================================

REM --- Python backend ---
where python >nul 2>nul
if errorlevel 1 (
  echo [ERROR] Python not found. Install Python 3.11+ from https://python.org
  pause
  exit /b 1
)
if not exist "backend\.venv" (
  echo Creating Python virtual environment...
  python -m venv backend\.venv
)
echo Installing Python dependencies...
backend\.venv\Scripts\python -m pip install --quiet --upgrade pip
backend\.venv\Scripts\python -m pip install --quiet -r backend\requirements.txt
if errorlevel 1 (
  echo [ERROR] Python dependency install failed.
  pause
  exit /b 1
)

REM --- Node frontend ---
where npm >nul 2>nul
if errorlevel 1 (
  echo [ERROR] Node.js / npm not found. Install Node 20 LTS+ from https://nodejs.org
  pause
  exit /b 1
)
echo Installing frontend dependencies...
cd frontend
call npm install --silent
cd ..
if errorlevel 1 (
  echo [ERROR] npm install failed.
  pause
  exit /b 1
)

REM --- .env ---
if not exist ".env" (
  copy ".env.example" ".env" >nul
  echo Created .env from .env.example — edit it to configure LM Studio / SMTP.
)

echo.
echo Setup complete. Run start.bat to launch JN MailPilot.
pause
endlocal
