# Запуск проекта

## Установка

```bash
cd hotel_project
python -m venv venv
venv\Scripts\activate.bat
pip install -r ../requirements.txt
```

## База данных

Создать базу в PostgreSQL:

```sql
CREATE DATABASE hotels_db;
```

Параметры подключения берутся из переменных окружения, по умолчанию `postgres/postgres@localhost:5432`, база `hotels_db`:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.environ.get('DB_NAME', 'hotels_db'),
        'USER': os.environ.get('DB_USER', 'postgres'),
        'PASSWORD': os.environ.get('DB_PASSWORD', 'postgres'),
        'HOST': os.environ.get('DB_HOST', 'localhost'),
        'PORT': os.environ.get('DB_PORT', '5432'),
    }
}
```

Если Postgres под рукой нет, для проверки можно задать переменную `USE_SQLITE=1`, тогда будет использоваться SQLite.

## Миграции и тестовые данные

```bash
python manage.py migrate
python manage.py seed
python manage.py runserver
```

Команда `seed` (`hotels/management/commands/seed.py`) создаёт 8 отелей с типами номеров и комнатами, удобства, пользователей, брони за последний месяц и отзывы. Это нужно, чтобы сразу было видно пагинацию и таблицу постояльцев.

Тестовые аккаунты:

| Логин | Пароль | Роль |
|---|---|---|
| admin | admin123 | администратор |
| ivan, petr, maria, oleg, elena | user12345 | пользователь |

## Отчёт

```bash
mkdocs serve
```
