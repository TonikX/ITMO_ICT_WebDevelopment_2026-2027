@echo off
setlocal
cd /d "%~dp0"
set "PYTHONUTF8=1"
set "PY=.venv\Scripts\python.exe"
if exist "%PY%" goto check
if exist "..\..\..\..\..\.venv\Scripts\python.exe" (
  set "PY=..\..\..\..\..\.venv\Scripts\python.exe"
  goto run
)
py -3.10 -m venv .venv
if errorlevel 1 goto fail
:check
"%PY%" -c "import django, djoser, rest_framework, openpyxl" 2>nul
if not errorlevel 1 goto run
"%PY%" -m pip install -r requirements.txt
if errorlevel 1 goto fail
:run
"%PY%" college\quick_demo.py
if errorlevel 1 goto fail
echo Demo completed. The Excel file is in this folder.
pause
exit /b 0
:fail
echo Demo failed. See README.md for Python 3.10 setup.
pause
exit /b 1
