@echo off
cd /d "%~dp0"
set "PY=.venv\Scripts\python.exe"
if not exist "%PY%" (
  echo Run start.cmd first.
  pause
  exit /b 1
)
"%PY%" backend\manage.py migrate --settings=practice_settings || goto fail
start "" "http://127.0.0.1:5173/hi"
"%PY%" backend\manage.py runserver 127.0.0.1:8001 --settings=practice_settings
:fail
pause
