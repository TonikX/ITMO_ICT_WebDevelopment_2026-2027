#!/bin/sh

if [ -n "$POSTGRES_HOST" ]; then
  echo "Waiting for postgres at $POSTGRES_HOST:$POSTGRES_PORT..."
  while ! nc -z "$POSTGRES_HOST" "$POSTGRES_PORT"; do
    sleep 0.5
  done
  echo "PostgreSQL started"
fi

python manage.py migrate
python manage.py init_airport_data

exec "$@"
