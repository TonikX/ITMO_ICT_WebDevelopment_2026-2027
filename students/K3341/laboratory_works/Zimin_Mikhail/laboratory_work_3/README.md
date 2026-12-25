# Лабораторная работа № 3. Табло рейсов и бронирование мест

Зимин Михаил, K3341.

Серверная часть на Django 3.2, Django REST Framework и PostgreSQL. Регистрация, токены и профиль реализованы через Djoser.

## Запуск

1. Создайте пустую базу PostgreSQL с именем `flight_board`.
2. Выполните команды ниже из папки проекта. После копирования `.env.example` укажите в `.env` пользователя, пароль и порт вашей базы.
3. Для проверки операций сотрудника создайте отдельную учётную запись командой `createsuperuser`.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py runserver
```

Базовый адрес API в локальном режиме имеет вид `http://127.0.0.1:8000/api/`. Для запросов с токеном передавайте заголовок `Authorization: Token <auth_token>`. Готовый пример публичного запроса использует путь `/api/flights/`.

[Отчёт, модель данных и документация API](https://mishgenn.github.io/ITMO_ICT_WebDevelopment_2026-2027/lr3/report/)
