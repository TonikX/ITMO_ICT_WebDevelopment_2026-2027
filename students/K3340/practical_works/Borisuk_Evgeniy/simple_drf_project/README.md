# Практические работы 3.1–3.2

Отдельный учебный проект: запросы по автовладельцам и REST API по воинам.
Приложение `project_first_app` продолжает собственную модель из практики 2.1;
приложение `warriors` реализует предметную область, заданную в практике 3.2.
Backend бильярдного клуба находится отдельно в `laboratory_works`.

## Требования и запуск

Python 3.14, Django 5.2, DRF 3.18, PostgreSQL 18, Docker Compose, MkDocs.
Команды выполняются из `simple_drf_project`:

```sh
python3.14 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python scripts/setup_env.py
docker compose up -d --wait db
.venv/bin/python manage.py migrate
.venv/bin/python manage.py run_orm_exercises
.venv/bin/python manage.py seed_warriors
.venv/bin/python manage.py runserver 127.0.0.1:8001
```

По умолчанию используется отдельная база `web_practices`, порт PostgreSQL 5434.
Она не использует данные бильярдного клуба. Для внешней локальной PostgreSQL
укажите свои параметры в `.env`; тестовая роль должна уметь создавать базы.
`.env`, окружение и собранная документация исключены из Git.

Данные автовладельцев вымышлены; пароли этих аккаунтов отключены. API воинов
в этой учебной практике доступен без авторизации и запускается на localhost.
Система прав Djoser реализована в лабораторной части по бильярдному клубу.

## Структура

- `project_first_app/models.py` — пользователи-владельцы, автомобили, удостоверения, владение.
- `project_first_app/exercises.py` — создание данных и десять ORM-запросов.
- `project_first_app/management/commands/run_orm_exercises.py` — запуск практики 3.1.
- `warriors/` — модели, сериализаторы, APIView, generic views, маршруты и тесты практики 3.2.
- `docs/` — отчёт, запросы, ответы, результаты проверок и исходные условия.
- `docs/orm-results.json` — реальный вывод команды на отдельной чистой PostgreSQL.

## Проверка

```sh
.venv/bin/python manage.py check --database default
.venv/bin/python manage.py makemigrations --check --dry-run
.venv/bin/python manage.py test project_first_app warriors --noinput
.venv/bin/ruff check .
.venv/bin/ruff format --check .
.venv/bin/python -m compileall -q config project_first_app warriors scripts manage.py
.venv/bin/python -m mkdocs build --strict
git diff --check
```

Отчёт: [запуск](docs/index.md), [ORM](docs/orm.md), [REST API](docs/rest.md),
[описание запросов](docs/orm.md). Просмотр MkDocs:

```sh
.venv/bin/python -m mkdocs serve --dev-addr 127.0.0.1:8002
```
