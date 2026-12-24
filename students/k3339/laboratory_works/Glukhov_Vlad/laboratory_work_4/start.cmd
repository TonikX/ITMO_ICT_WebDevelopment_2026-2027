@echo off
setlocal
cd /d "%~dp0" || exit /b 1
node -e "const [m,n]=process.versions.node.split('.').map(Number);process.exit(m>22||(m===22&&n>=12)?0:1)" >nul 2>&1
if errorlevel 1 goto missing
where npm.cmd >nul 2>&1 || goto missing
if exist "node_modules\.bin\vite.cmd" goto ready
call npm.cmd ci --no-fund --no-audit || goto fail
:ready
node -e "fetch('http://127.0.0.1:8001/api/').then(r=>process.exit([200,401,403].includes(r.status)?0:1)).catch(()=>process.exit(1))"
if errorlevel 1 echo Start the LR3 server on port 8001 before signing in.
call npm.cmd run dev -- --open
if errorlevel 1 goto fail
exit /b 0
:missing
echo Install Node.js 22.12 or newer with npm, then reopen this file.
:fail
pause
exit /b 1
