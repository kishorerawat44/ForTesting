@echo off
REM JN MailPilot — environment diagnostic. Prints PASS/FAIL for everything needed.
setlocal EnableDelayedExpansion
cd /d "%~dp0"

echo ============================================
echo  JN MailPilot — Setup check
echo ============================================
echo.

set "FAILS=0"

REM 1. Python
py --version >nul 2>nul
if not errorlevel 1 (
  for /f "tokens=*" %%v in ('py --version 2^>^&1') do echo [PASS] Python: %%v
) else (
  python --version >nul 2>nul
  if not errorlevel 1 (
    for /f "tokens=*" %%v in ('python --version 2^>^&1') do echo [PASS] Python: %%v
  ) else (
    echo [FAIL] Python not found. Install Python 3.11+ from python.org and tick "Add to PATH".
    set /a FAILS+=1
  )
)

REM 2. Backend venv + deps
if exist "backend\.venv\Scripts\python.exe" (
  echo [PASS] Backend virtual environment exists
  backend\.venv\Scripts\python -c "import fastapi, sqlalchemy, pandas, openpyxl, httpx" >nul 2>nul
  if not errorlevel 1 (
    echo [PASS] Backend dependencies import correctly
  ) else (
    echo [FAIL] Backend dependencies missing. Run setup.bat
    set /a FAILS+=1
  )
) else (
  echo [FAIL] Backend virtual environment missing. Run setup.bat
  set /a FAILS+=1
)

REM 3. Node + frontend
where npm >nul 2>nul
if not errorlevel 1 (
  for /f "tokens=*" %%v in ('node --version 2^>^&1') do echo [PASS] Node.js: %%v
) else (
  echo [FAIL] Node.js not found. Install Node 20 LTS from nodejs.org
  set /a FAILS+=1
)
if exist "frontend\node_modules" (
  echo [PASS] Frontend dependencies installed
) else (
  echo [FAIL] Frontend dependencies missing. Run setup.bat
  set /a FAILS+=1
)

REM 4. .env
if exist ".env" (
  echo [PASS] .env file exists
) else (
  echo [WARN] No .env file — defaults will be used. setup.bat creates one.
)

REM 5. App running?
curl -s -o nul -w "%%{http_code}" http://127.0.0.1:8000/api/health 2>nul | findstr "200" >nul 2>nul
if not errorlevel 1 (
  echo [PASS] Backend is running on port 8000
) else (
  echo [INFO] Backend is not running — start it with start.bat
)
curl -s -o nul -w "%%{http_code}" http://127.0.0.1:5173 2>nul | findstr "200" >nul 2>nul
if not errorlevel 1 (
  echo [PASS] Frontend is running on port 5173
) else (
  echo [INFO] Frontend is not running — start it with start.bat
)

REM 6. LM Studio
echo.
echo --- LM Studio check ---
curl -s -o nul -w "%%{http_code}" http://localhost:1234/v1/models 2>nul | findstr "200" >nul 2>nul
if not errorlevel 1 (
  echo [PASS] LM Studio server is running at http://localhost:1234
  echo        Models: 
  curl -s http://localhost:1234/v1/models 2>nul | findstr /R "\"id\"" | head -5 2>nul
) else (
  echo [INFO] LM Studio server not detected at http://localhost:1234
  echo        That's fine if you haven't set it up yet. To connect AI:
  echo          1. Open LM Studio and load a chat model
  echo          2. Developer tab ^(^</^> icon^) ^-^> Start Server
  echo          3. In the app: AI Settings ^-^> Test connection
)

echo.
echo ============================================
if %FAILS% EQU 0 (
  echo  Result: everything needed is present.
) else (
  echo  Result: %FAILS% problem^(s^) found — fix the [FAIL] lines above.
)
echo ============================================
pause
endlocal
