# Практики 3.1 и 3.2

Сафонова Арина, K3341. [Запросы ORM и методы API](https://rrriash.github.io/ITMO_ICT_WebDevelopment_2026-2027/practice3.html).

Проект использует Python 3.9 или 3.10 и PostgreSQL. Для практик нужна отдельная база `lab3_practice`. Сервер по умолчанию доступен через локальный сокет на порту `55433`. Настройки подключения читаются из `PGHOST`, `PGPORT`, `PGUSER`, `PGPASSWORD` и `PGDATABASE`.

## Установка

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
createdb -p 55433 lab3_practice
python manage.py migrate
```

## Практика 3.1

```bash
python manage.py shell < queries.py
```

## Практика 3.2

```bash
python manage.py test
python manage.py runserver 127.0.0.1:8001
```

[Воины](http://127.0.0.1:8001/warriors/) · [Профессии](http://127.0.0.1:8001/professions/) · [Навыки](http://127.0.0.1:8001/skills/)
