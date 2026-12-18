# Лабораторная работа № 3

Вариант 18 — «Страхование». Серверная часть приложения на Django ORM, Django REST Framework, Djoser и PostgreSQL.

- [Лабораторная работа](laboratory_work_3.md): модель, логика и API.
- [Практика 3.1](practice_31.md): ORM-запросы.
- [Практика 3.2](practice_32.md): REST API для воинов.

## Запуск

Из корневой папки `laboratory_work_3` выполните следующие команды (Python 3.10, Linux):

```bash
python3.10 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
docker compose up -d db
```

После готовности PostgreSQL (`docker compose ps` показывает healthy):

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py seed_demo
python manage.py practice_31
python manage.py runserver
```

API: <http://127.0.0.1:8000/api/>. Войти в браузерный интерфейс DRF можно через <http://127.0.0.1:8000/api-auth/login/>. Документация запускается в отдельном терминале командой `mkdocs serve` (адрес <http://127.0.0.1:8000/> по умолчанию; при работающем Django используйте `mkdocs serve -a 127.0.0.1:8001`).

Проверка: `python manage.py check`, `python manage.py makemigrations --check --dry-run`, `python manage.py test`, `mkdocs build --strict`.
