# Лабораторная работа 2. Вариант 1: Список отелей

Django + PostgreSQL + шаблонизатор Jinja2 + Bootstrap.

## Запуск

1. Установить PostgreSQL и создать базу: `createdb hotels_db`
2. Создать `.env` по образцу `.env.example` (имя пользователя, порт PostgreSQL)
3. Окружение и зависимости:
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
4. Миграции и демо-данные:
   python manage.py migrate
   python manage.py seed_demo
5. Запуск: `python manage.py runserver` → http://127.0.0.1:8000/
6. Тесты: `python manage.py test`

Демо-учётные записи: admin / admin12345 (персонал), ivan, anna, maria, john / guest12345.