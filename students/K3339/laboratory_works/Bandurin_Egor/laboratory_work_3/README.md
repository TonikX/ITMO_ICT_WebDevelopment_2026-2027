# Лабораторная работа 3. Библиотека

Бандурин Егор Сергеевич, K3339. Вариант 2.

REST API для учёта книг, читателей и выдач. Python 3.13, Django 5.2, DRF, Djoser и PostgreSQL 18.

## Локальный запуск

Из папки лабораторной при установленных Python и PostgreSQL выполните `./run_local.sh`. Скрипт создаёт окружение, запускает PostgreSQL через локальный сокет, применяет миграции и заполняет пустую базу. Данные сохраняются в `.local/pgdata`.

[Swagger UI](http://127.0.0.1:8003/api/docs/) открыт на порту 8003. При первом запуске терминал выводит месяц отчёта и пароль сотрудника `librarian`. Для входа используйте `POST /api/auth/token/login/` и укажите в Authorize строку `Token <ключ>`. После остановки сервера пароль можно сменить командой `./run_local.sh changepassword librarian`.

## Запуск с PostgreSQL в Docker

Скопируйте `.env.example` в `.env` и задайте `PGPASSWORD` и `DJANGO_SECRET_KEY`.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
docker compose up -d --wait db
python manage.py migrate
python manage.py seed_demo
python manage.py runserver 127.0.0.1:8003
```

## Проверка

После остановки локального сервера выполните `./run_local.sh test`. Для базы в Docker используйте `python manage.py test`.

## Документация

[Модель и отчёт](../../../../../docs/lr3/report.md) · [API](../../../../../docs/lr3/api.md) · [Авторизация](../../../../../docs/lr3/auth.md)

Из корня репозитория запустите `python3 -m mkdocs serve` после установки зависимостей из `requirements-docs.txt`.
