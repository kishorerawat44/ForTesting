@echo off
REM JN MailPilot — stop backend + frontend
setlocal

echo Stopping JN MailPilot...

REM Stop backend (uvicorn on port 8000)
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":8000 " ^| findstr "LISTENING"') do (
  taskkill /PID %%a /F >nul 2>nul
)

REM Stop frontend (vite on port 5173)
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":5173 " ^| findstr "LISTENING"') do (
  taskkill /PID %%a /F >nul 2>nul
)

echo Done. JN MailPilot stopped.
endlocal
