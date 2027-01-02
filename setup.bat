@echo off
REM JN MailPilot - one-time setup for Windows. Safe to re-run.
setlocal
cd /d "%~dp0"

echo ============================================
echo  JN MailPilot - Setup
echo ============================================
echo.

REM --- Find Python ---
set "PYCMD="
py --version >nul 2>nul
if not errorlevel 1 set "PYCMD=py -3"
if defined PYCMD goto py_found
python --version >nul 2>nul
if not errorlevel 1 set "PYCMD=python"
:py_found
if not defined PYCMD goto no_python
for /f "tokens=*" %%v in ('%PYCMD% --version 2^>^&1') do echo [1/4] Python found: %%v
goto python_ok

:no_python
echo [ERROR] Python not found.
echo         Install Python 3.11+ from https://www.python.org/downloads/
echo         IMPORTANT: tick "Add python.exe to PATH" in the installer.
echo         Close this window, reopen it, and run setup.bat again.
pause
exit /b 1

:python_ok
if exist "backend\.venv\Scripts\python.exe" goto venv_exists
echo       Creating Python virtual environment...
%PYCMD% -m venv backend\.venv
if errorlevel 1 goto venv_fail

:venv_exists
echo       Installing backend dependencies, this may take a minute...
backend\.venv\Scripts\python -m pip install --quiet --upgrade pip >nul 2>nul
backend\.venv\Scripts\python -m pip install --quiet -r backend\requirements.txt
if errorlevel 1 goto pip_fail
echo [2/4] Backend dependencies installed.
goto node_check

:venv_fail
echo [ERROR] Could not create the virtual environment.
pause
exit /b 1

:pip_fail
echo [ERROR] Backend dependency install failed.
echo         Check your internet connection and run setup.bat again.
pause
exit /b 1

:node_check
where npm >nul 2>nul
if errorlevel 1 goto no_node
for /f "tokens=*" %%v in ('node --version 2^>^&1') do echo       Node.js found: %%v
echo       Installing frontend dependencies, this may take a minute...
pushd frontend
call npm install --silent
if errorlevel 1 goto npm_fail
popd
echo [3/4] Frontend dependencies installed.
goto env_step

:no_node
echo [ERROR] Node.js not found.
echo         Install Node 20 LTS from https://nodejs.org/ and tick "Add to PATH".
echo         Close this window, reopen it, and run setup.bat again.
pause
exit /b 1

:npm_fail
popd
echo [ERROR] npm install failed. Check your internet connection and retry.
pause
exit /b 1

:env_step
if exist ".env" goto env_exists
copy ".env.example" ".env" >nul
echo [4/4] Created .env from .env.example - defaults are fine to start.
goto db_step

:env_exists
echo [4/4] .env already exists - keeping it.

:db_step
echo       Preparing database...
pushd backend
.venv\Scripts\python -m alembic upgrade head >nul 2>nul
if errorlevel 1 echo       [WARN] Database migration reported an issue - the app will retry on first start.
popd

echo.
echo ============================================
echo  Setup complete.
echo.
echo  Next: run start.bat - it opens the dashboard at http://127.0.0.1:5173
echo  Then: in the app open AI Settings and follow the 4-step LM Studio guide.
echo.
echo  If something fails, run check-setup.bat for a diagnosis.
echo ============================================
pause
endlocal
