# Лабораторная работа № 3. Распределение газет по почтовым отделениям

Сафонова Арина, K3341. Вариант 6.

[Документация API](https://rrriash.github.io/ITMO_ICT_WebDevelopment_2026-2027/lab3.html) · [Практики 3.1 и 3.2](../../../practical_works/Safonova_Arina/simple_drf_project/)

## Установка

Python 3.9 или 3.10, PostgreSQL. Команды выполняются из `laboratory_work_3`.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

По умолчанию используется локальный сокет PostgreSQL на порту `55433`. Для действующего сервера с другим портом и пользователем параметры задаются через `PGHOST`, `PGPORT`, `PGUSER`, `PGPASSWORD` и `PGDATABASE`.

Пример создания отдельного локального кластера на macOS

```bash
initdb -D pgdata --auth-local=peer --auth-host=reject --encoding=UTF8 --locale=en_US.UTF-8
pg_ctl -D pgdata -l postgres.log -o "-h '' -p 55433" start
createdb -p 55433 lab3_distribution
```

## Запуск

```bash
python manage.py migrate
python manage.py runserver 127.0.0.1:8000
```

Регистрация выполняется через `POST /auth/users/`, вход — через `POST /auth/token/login/`. Оба запроса принимают `username` и `password`. Для `GET /auth/users/me/` и [ресурсов API](http://127.0.0.1:8000/api/) используется заголовок `Authorization: Token <auth_token>`.

## Проверка

```bash
python manage.py check
python manage.py test
mkdocs build --strict
```
