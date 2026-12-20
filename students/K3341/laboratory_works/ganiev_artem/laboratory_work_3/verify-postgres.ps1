[CmdletBinding()]
param(
    [string]$Python = (Join-Path $PSScriptRoot '.venv/Scripts/python.exe'),
    [switch]$Browser
)

$ErrorActionPreference = 'Stop'

function Invoke-Checked {
    param([string]$Executable, [string[]]$Arguments)
    & $Executable @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw "$Executable returned exit code $LASTEXITCODE"
    }
}

function Wait-Http {
    param([string]$Url, [Diagnostics.Process]$Process)
    for ($attempt = 0; $attempt -lt 40; $attempt++) {
        if ($Process.HasExited) { throw "Local server exited: $Url" }
        try {
            $response = Invoke-WebRequest -Uri $Url -TimeoutSec 2
            if ($response.StatusCode -eq 200) { return }
        } catch {
            Start-Sleep -Milliseconds 250
        }
    }
    throw "Local server did not respond: $Url"
}

$Python = (Resolve-Path -LiteralPath $Python).Path
$backend = $null
$frontend = $null
$containerName = 'itmo-rooms-' + [Guid]::NewGuid().ToString('N').Substring(0, 10)
$env:POSTGRES_PASSWORD = [Guid]::NewGuid().ToString('N')
$env:BOOKING_DB_NAME = 'itmo_rooms'
$env:BOOKING_DB_USER = 'itmo_rooms_role'
$env:BOOKING_DB_PASSWORD = [Guid]::NewGuid().ToString('N')
$env:BOOKING_SQLITE = '0'
$env:BOOKING_SECRET_KEY = [Guid]::NewGuid().ToString('N') + [Guid]::NewGuid().ToString('N')
$env:PYTHONUTF8 = '1'
$running = $false

Push-Location -LiteralPath $PSScriptRoot
try {
    docker run --pull never --rm -d --name $containerName -p '127.0.0.1::5432' -e POSTGRES_PASSWORD postgres:17 | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'Could not start the local postgres:17 image.' }
    $running = $true
    $ready = $false
    for ($attempt = 0; $attempt -lt 40; $attempt++) {
        docker exec $containerName pg_isready -q -h 127.0.0.1 -U postgres
        if ($LASTEXITCODE -eq 0) { $ready = $true; break }
        Start-Sleep -Milliseconds 250
    }
    if (-not $ready) { throw 'PostgreSQL did not become ready.' }
    $binding = docker port $containerName 5432/tcp
    if ($LASTEXITCODE -ne 0 -or $binding -notmatch '^127\.0\.0\.1:(\d+)$') {
        throw 'PostgreSQL is not bound to one loopback port.'
    }
    $env:BOOKING_DB_PORT = $Matches[1]
    @(
        "CREATE ROLE itmo_rooms_role WITH LOGIN CREATEDB NOSUPERUSER NOCREATEROLE PASSWORD '$($env:BOOKING_DB_PASSWORD)'",
        'CREATE DATABASE itmo_rooms OWNER itmo_rooms_role'
    ) | ForEach-Object { $_ + [char]59 } | docker exec -i $containerName psql -U postgres -v ON_ERROR_STOP=1 -q
    if ($LASTEXITCODE -ne 0) { throw 'Could not create the dedicated database role.' }
    Invoke-Checked docker @('exec', $containerName, 'psql', '-U', 'postgres', '-Atc', 'SHOW server_version')
    Invoke-Checked $Python @('manage.py', 'migrate', '--no-input')
    Invoke-Checked $Python @('manage.py', 'makemigrations', '--check', '--dry-run')
    Invoke-Checked $Python @('manage.py', 'test', 'rooms', 'roomapi')
    if ($Browser) {
        $client = (Resolve-Path -LiteralPath '../laboratory_work_4/frontend').Path
        foreach ($port in (8000, 5175)) {
            if (Get-NetTCPConnection -State Listen -LocalPort $port -ErrorAction SilentlyContinue) {
                throw "Local port $port already has a listener."
            }
        }
        $node = (Get-Command node.exe).Source
        $env:BOOKING_E2E_STAFF = 'coordinator_' + [Guid]::NewGuid().ToString('N').Substring(0, 10)
        $env:BOOKING_E2E_PASSWORD = 'Lab-' + [Guid]::NewGuid().ToString('N')
        Invoke-Checked $Python @('manage.py', 'seed_rooms')
        Invoke-Checked $Python @('manage.py', 'shell', '-c', 'import os; from django.contrib.auth import get_user_model; get_user_model().objects.create_superuser(os.environ["BOOKING_E2E_STAFF"], password=os.environ["BOOKING_E2E_PASSWORD"])')
        $backend = Start-Process -FilePath $Python -WorkingDirectory $PSScriptRoot -ArgumentList @('manage.py', 'runserver', '127.0.0.1:8000', '--insecure', '--noreload') -WindowStyle Hidden -PassThru
        $frontend = Start-Process -FilePath $node -WorkingDirectory $client -ArgumentList @('node_modules/vite/bin/vite.js', 'preview', '--host', '127.0.0.1', '--port', '5175', '--strictPort') -WindowStyle Hidden -PassThru
        Wait-Http 'http://127.0.0.1:8000/' $backend
        Wait-Http 'http://127.0.0.1:5175/' $frontend
        Invoke-Checked $node @('../laboratory_work_4/verify-browser.mjs')
    }
} finally {
    foreach ($process in @($backend, $frontend)) {
        if ($null -ne $process -and -not $process.HasExited) {
            Stop-Process -Id $process.Id -ErrorAction SilentlyContinue
            $null = $process.WaitForExit(5000)
        }
    }
    if ($running) { docker stop $containerName | Out-Null }
    Pop-Location
}
