@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  py -3.13 -m venv .venv || goto fail
)
set "PY=.venv\Scripts\python.exe"
set "USE_SQLITE=1"
"%PY%" -m pip install -r requirements.txt || goto fail
if exist package-lock.json (
  if not exist node_modules\.bin\vite.cmd call npm.cmd ci --no-audit --no-fund || goto fail
) else (
  call npm.cmd install --no-audit --no-fund || goto fail
)
"%PY%" backend\manage.py migrate || goto fail
"%PY%" backend\manage.py lab_demo || goto fail
echo Save the passwords printed above. Press any key to start.
pause
start "College API" cmd /k .venv\Scripts\python.exe backend\manage.py runserver 127.0.0.1:8000
call npm.cmd run dev -- --open
exit /b
:fail
echo Setup failed. See the error above.
pause
exit /b 1


