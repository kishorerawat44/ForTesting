@echo off
REM JN MailPilot - environment diagnostic. Prints PASS/FAIL for everything needed.
setlocal
cd /d "%~dp0"

echo ============================================
echo  JN MailPilot - Setup check
echo ============================================
echo.

set "FAILS=0"

REM --- 1. Python ---
set "PYCMD="
py --version >nul 2>nul
if not errorlevel 1 set "PYCMD=py"
if defined PYCMD goto py_found
python --version >nul 2>nul
if not errorlevel 1 set "PYCMD=python"
:py_found
if not defined PYCMD goto no_python
for /f "tokens=*" %%v in ('%PYCMD% --version 2^>^&1') do echo [PASS] Python: %%v
goto py_done
:no_python
echo [FAIL] Python not found. Install Python 3.11+ from python.org and tick "Add to PATH".
set /a FAILS+=1
:py_done

REM --- 2. Backend venv + dependencies ---
if not exist "backend\.venv\Scripts\python.exe" goto venv_missing
echo [PASS] Backend virtual environment exists
backend\.venv\Scripts\python -c "import fastapi, sqlalchemy, pandas, openpyxl, httpx" >nul 2>nul
if errorlevel 1 goto deps_missing
echo [PASS] Backend dependencies import correctly
goto backend_done
:venv_missing
echo [FAIL] Backend virtual environment missing. Run setup.bat
set /a FAILS+=1
goto backend_done
:deps_missing
echo [FAIL] Backend dependencies missing. Run setup.bat
set /a FAILS+=1
:backend_done

REM --- 3. Node.js + frontend dependencies ---
where npm >nul 2>nul
if errorlevel 1 goto node_missing
for /f "tokens=*" %%v in ('node --version 2^>^&1') do echo [PASS] Node.js: %%v
goto node_done
:node_missing
echo [FAIL] Node.js not found. Install Node 20 LTS from nodejs.org
set /a FAILS+=1
:node_done

if exist "frontend\node_modules" goto frontend_ok
echo [FAIL] Frontend dependencies missing. Run setup.bat
set /a FAILS+=1
goto frontend_done
:frontend_ok
echo [PASS] Frontend dependencies installed
:frontend_done

REM --- 4. .env file ---
if exist ".env" goto env_ok
echo [WARN] No .env file - defaults will be used. setup.bat creates one.
goto env_done
:env_ok
echo [PASS] .env file exists
:env_done

REM --- 5. Are the servers running? ---
curl -s -o nul -w "%%{http_code}" http://127.0.0.1:8000/api/health 2>nul | findstr "200" >nul 2>nul
if errorlevel 1 goto backend_down
echo [PASS] Backend is running on port 8000
goto backend_check_done
:backend_down
echo [INFO] Backend is not running - start it with start.bat
:backend_check_done

curl -s -o nul -w "%%{http_code}" http://127.0.0.1:5173 2>nul | findstr "200" >nul 2>nul
if errorlevel 1 goto frontend_down
echo [PASS] Frontend is running on port 5173
goto frontend_check_done
:frontend_down
echo [INFO] Frontend is not running - start it with start.bat
:frontend_check_done

REM --- 6. LM Studio ---
echo.
echo --- LM Studio check ---
curl -s -o nul -w "%%{http_code}" http://localhost:1234/v1/models 2>nul | findstr "200" >nul 2>nul
if errorlevel 1 goto lm_missing
echo [PASS] LM Studio server is running at http://localhost:1234
echo        Loaded models:
curl -s http://localhost:1234/v1/models 2>nul | findstr "id"
goto lm_done
:lm_missing
echo [INFO] LM Studio server not detected at http://localhost:1234
echo        That is fine if you have not set it up yet. To connect AI:
echo          1. Open LM Studio and load a chat model
echo          2. Developer tab - click Start Server
echo          3. In the app: AI Settings - Test connection
:lm_done

echo.
echo ============================================
if %FAILS% EQU 0 goto result_ok
echo  Result: %FAILS% problem(s) found - fix the [FAIL] lines above.
goto result_done
:result_ok
echo  Result: everything needed is present.
:result_done
echo ============================================
pause
endlocal
