#!/bin/sh
set -eu
cd "$(dirname "$0")"
base="$HOME/.local/share/web-lab2"
venv="$HOME/.venvs/web-lab2"
umask 077
mkdir -p "$base"
if [ ! -x "$venv/bin/python" ]; then
    uv venv --python 3.10 "$venv"
fi
uv pip install --python "$venv/bin/python" -r requirements.txt
if [ ! -f "$base/secret" ]; then
    "$venv/bin/python" -c 'import secrets; print(secrets.token_urlsafe(50))' > "$base/secret"
fi
export DJANGO_SECRET_KEY="$(cat "$base/secret")"
if [ ! -f "$base/pgdata/PG_VERSION" ]; then
    initdb -D "$base/pgdata" -A peer --auth-host=reject --locale=C -E UTF8
fi
if ! pg_ctl -D "$base/pgdata" status >/dev/null; then
    pg_ctl -D "$base/pgdata" -l "$base/postgres.log" -o "-k '$base' -p 55432 -c listen_addresses=''" start
fi
export POSTGRES_HOST="$base" POSTGRES_PORT=55432 POSTGRES_DB=voyage_lab2_ru
unset POSTGRES_USER POSTGRES_PASSWORD
if ! psql -h "$base" -p 55432 -d postgres -Atc "SELECT 1 FROM pg_database WHERE datname='voyage_lab2_ru'" | grep -qx 1; then
    createdb -h "$base" -p 55432 -T template0 --locale-provider=icu --icu-locale=ru-RU voyage_lab2_ru
fi
"$venv/bin/python" manage.py migrate --noinput
if [ ! -f "$base/pgdata/.demo-loaded" ]; then
    "$venv/bin/python" manage.py seed_tours
    touch "$base/pgdata/.demo-loaded"
fi
export SHOW_DEMO_ACCOUNTS=1
exec "$venv/bin/python" manage.py runserver 127.0.0.1:8000 --noreload
