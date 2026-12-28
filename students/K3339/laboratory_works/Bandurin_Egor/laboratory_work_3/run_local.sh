#!/bin/sh
set -eu
cd "$(dirname "$0")"
umask 077

for tool in python3 initdb pg_ctl psql createdb; do
    command -v "$tool" >/dev/null || { echo "Не найдена команда $tool. Нужны Python и PostgreSQL в PATH."; exit 1; }
done
if [ ! -x .venv/bin/python ]; then
    python3 -m venv .venv
fi
python=.venv/bin/python
"$python" -m pip --disable-pip-version-check install -q -r requirements.txt

# Отдельный кластер с доступом через сокет в закрытом каталоге.
mkdir -p .local
export PGDATA="$PWD/.local/pgdata" PGDATABASE=library PGUSER=librarian PGPORT=55433
if [ ! -f "$PGDATA/PG_VERSION" ]; then
    initdb -D "$PGDATA" --username="$PGUSER" --auth-local=trust --auth-host=reject \
        --locale=C --encoding=UTF8 > .local/initdb.log
fi
if pg_ctl -D "$PGDATA" status >/dev/null 2>&1; then
    echo "База ЛР3 уже запущена. Завершите предыдущий запуск."
    exit 1
fi
PGHOST=$(mktemp -d /tmp/itmo-library.XXXXXXXX)
export PGHOST
running=0
finish() {
    if [ "$running" = 1 ]; then
        pg_ctl -D "$PGDATA" -m fast -w stop
    fi
    rmdir "$PGHOST"
}
trap finish EXIT
trap 'exit 130' INT TERM HUP
pg_ctl -D "$PGDATA" -l "$PWD/.local/postgres.log" -w \
    -o "-c listen_addresses='' -k $PGHOST -p $PGPORT" start
running=1
if [ "$(psql -X -d postgres -Atc "SELECT 1 FROM pg_database WHERE datname='library'")" != 1 ]; then
    createdb "$PGDATABASE"
fi
"$python" manage.py migrate --noinput
if [ "$#" -gt 0 ]; then
    "$python" manage.py "$@"
else
    "$python" manage.py seed_demo
    echo "Swagger http://127.0.0.1:8003/api/docs/"
    "$python" manage.py runserver 127.0.0.1:8003 --noreload
fi
