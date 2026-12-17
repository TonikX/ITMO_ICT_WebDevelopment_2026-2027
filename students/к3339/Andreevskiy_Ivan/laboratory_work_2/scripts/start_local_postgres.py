"""Запуск отдельного локального PostgreSQL-кластера без Docker (например, Homebrew)."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parents[1]
env = dict(dotenv_values(ROOT / '.env'))
env.update({key: value for key, value in os.environ.items() if key.startswith('DB_')})
pg_bin = os.environ.get('PG_BIN')
if pg_bin is None:
    found = shutil.which('pg_ctl')
    pg_bin = str(Path(found).parent) if found else '/opt/homebrew/opt/postgresql@16/bin'
pg_bin = Path(pg_bin)
if not (pg_bin / 'pg_ctl').is_file():
    raise SystemExit('Установите PostgreSQL 16 и задайте PG_BIN (каталог с pg_ctl и initdb).')
local = ROOT / '.local'
local.mkdir(exist_ok=True)
data = local / 'postgres'
user = env.get('DB_USER', 'hotel_lab')
port = env.get('DB_PORT', '55432')
if not (data / 'PG_VERSION').exists():
    password = env.get('DB_PASSWORD', '')
    if not password:
        raise SystemExit('Задайте DB_PASSWORD в .env.')
    with tempfile.NamedTemporaryFile(mode='w', dir=local) as password_file:
        password_file.write(password + '\n')
        password_file.flush()
        subprocess.run([str(pg_bin / 'initdb'), '-D', str(data), '-U', user, '--pwfile', password_file.name, '--auth-local=trust', '--auth-host=scram-sha-256', '-E', 'UTF8', '--locale=C'], check=True, stdout=subprocess.DEVNULL)
status = subprocess.run([str(pg_bin / 'pg_ctl'), '-D', str(data), 'status'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
if status.returncode:
    subprocess.run([str(pg_bin / 'pg_ctl'), '-D', str(data), '-l', str(local / 'postgres.log'), '-o', f'-h 127.0.0.1 -p {int(port)}', 'start'], check=True)
import psycopg2
from psycopg2 import sql
connection = psycopg2.connect(dbname='postgres', user=user, password=env.get('DB_PASSWORD', ''), host='127.0.0.1', port=port)
try:
    connection.autocommit = True
    with connection.cursor() as cursor:
        dbname = env.get('DB_NAME', 'hotel_lab')
        cursor.execute('SELECT 1 FROM pg_database WHERE datname = %s', [dbname])
        if cursor.fetchone() is None:
            cursor.execute(sql.SQL('CREATE DATABASE {}').format(sql.Identifier(dbname)))
finally:
    connection.close()
print(f'PostgreSQL готов на 127.0.0.1:{port}.')
