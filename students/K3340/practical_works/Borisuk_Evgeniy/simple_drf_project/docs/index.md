# Практические работы 3.1–3.2

Практика 3.1 посвящена созданию объектов, фильтрации, агрегации и аннотации
в Django ORM. Практика 3.2 использует APIView, вложенные сериализаторы и
generic views Django REST Framework.

Проект хранится отдельно от системы бронирования бильярдного клуба.
Модель автовладельцев перенесена из собственной практики 2.1.

## Локальный запуск

Python 3.14, PostgreSQL 18 и Docker Compose:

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

База `web_practices` доступна на `127.0.0.1:5434`. Скрипт создаёт случайные
секреты в `.env` один раз и не перезаписывает существующий файл.
Можно использовать собственную PostgreSQL, изменив настройки `.env`.
API учебных воинов доступен без токена только в локальной конфигурации.

- [Запросы и результаты практики 3.1](orm.md).
- [Endpoint-ы и примеры практики 3.2](rest.md).

Проверка и сборка:

```sh
.venv/bin/python manage.py test project_first_app warriors --noinput
.venv/bin/python -m mkdocs build --strict
.venv/bin/python -m mkdocs serve --dev-addr 127.0.0.1:8002
```
