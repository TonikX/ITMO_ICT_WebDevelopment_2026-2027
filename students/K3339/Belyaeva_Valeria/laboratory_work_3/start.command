#!/bin/zsh
set -e
cd "${0:A:h}"
if [[ ! -x .venv/bin/python ]]; then
  python3 -m venv .venv
  .venv/bin/python -m pip install -r requirements.txt
fi
export PATH="/opt/homebrew/opt/postgresql@16/bin:/usr/local/opt/postgresql@16/bin:$PATH"
mkdir -p .runtime
if [[ ! -f .runtime/postgres/PG_VERSION ]]; then
  initdb -D .runtime/postgres -A trust -U web_lab --no-locale -E UTF8
fi
if ! pg_ctl -D .runtime/postgres status >/dev/null 2>&1; then
  pg_ctl -D .runtime/postgres -l .runtime/postgres.log -o '-p 55433 -h 127.0.0.1' start
fi
if [[ -z $(psql -h 127.0.0.1 -p 55433 -U web_lab postgres -Atc "SELECT 1 FROM pg_database WHERE datname='school_lab'") ]]; then
  createdb -h 127.0.0.1 -p 55433 -U web_lab school_lab
fi
if [[ ! -f .runtime/django-key ]]; then
  (umask 077; .venv/bin/python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())' > .runtime/django-key)
fi
export DJANGO_SECRET_KEY="$(<.runtime/django-key)"
export DJANGO_DEBUG=1
.venv/bin/python manage.py migrate
.venv/bin/python manage.py seed_demo
exec .venv/bin/python manage.py runserver 127.0.0.1:8003 --noreload
