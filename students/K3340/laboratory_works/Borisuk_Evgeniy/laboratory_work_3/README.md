# ЛР3 — бронирование столов бильярдного клуба

Django REST Framework, Djoser и PostgreSQL. Каталог столов, версии тарифов,
расписание, доступность, создание и отмена бронирований. Клиенты работают
со своими бронями, администратор управляет клубом.
Вложенные GET-ответы демонстрируют связи 1:N и M:N; четыре отчёта агрегируют
бронирования за период по столам, дням и клиентам и формируют общую сводку.

## Запуск

Python 3.14, PostgreSQL 18 или Docker Compose:

```sh
python3.14 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
cp .env.example .env
# В .env укажите свой DJANGO_SECRET_KEY и пароль PostgreSQL.
docker compose up -d --wait db
.venv/bin/python manage.py migrate
.venv/bin/python manage.py createsuperuser
.venv/bin/python manage.py seed_demo --admin-username admin
.venv/bin/python manage.py runserver 127.0.0.1:8000
```

В seed_demo укажите логин созданного администратора. Каталог:
<http://127.0.0.1:8000/api/tables/>. [Настройки и проверки](docs/setup.md).

## Структура

- config — настройки и маршруты.
- accounts — пользователь и сериализаторы Djoser.
- club — каталог, расписание и административные операции.
- bookings — создание, отмена и история бронирований.
- api — общие проверки полей, права и обработка ошибок.
- docs — [отчёт](docs/index.md), [модель](docs/models.md), [API](docs/api.md).

[Обязательные практики 3.1–3.2](../../../practical_works/Borisuk_Evgeniy/simple_drf_project/README.md)
находятся в отдельном учебном проекте.

## Проверки

```sh
.venv/bin/python manage.py test accounts club bookings api --noinput
.venv/bin/ruff check .
.venv/bin/python -m mkdocs build --strict
```

Один клуб, время Москвы, брони по 30 минут длительностью до четырёх часов.
Платежи, праздники, ночные смены и клиентский интерфейс Vue не входят в эту версию.

Swagger UI после запуска: http://127.0.0.1:8000/api/docs/.
OpenAPI: http://127.0.0.1:8000/api/schema/.
