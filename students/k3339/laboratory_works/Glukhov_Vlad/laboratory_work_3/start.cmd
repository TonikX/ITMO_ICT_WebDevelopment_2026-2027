@echo off
setlocal
cd /d "%~dp0" || exit /b 1
chcp 65001 >nul
set "PYTHONUTF8=1"
set "MODE=postgres"
if /I "%~1"=="sqlite" set "MODE=sqlite"
if exist ".venv\Scripts\python.exe" goto ready
py -3.12 -V >nul 2>&1
if errorlevel 1 goto fallback
py -3.12 -m venv .venv || goto fail
goto ready
:fallback
python -c "import sys; assert sys.version_info[:2] in [(3,12),(3,13)]" >nul 2>&1
if errorlevel 1 goto missing
python -m venv .venv || goto fail
:ready
".venv\Scripts\python.exe" start_local.py %MODE%
if errorlevel 1 goto fail
exit /b 0
:missing
echo Install Python 3.12 x64 with the Python launcher and Add Python to PATH.
:fail
echo Check the error above. Without Docker use start-sqlite.cmd.
pause
exit /b 1
