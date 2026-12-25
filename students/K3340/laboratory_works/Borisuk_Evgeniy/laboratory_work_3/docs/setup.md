# Установка и запуск

Нужны Python 3.14 и PostgreSQL 18 либо Docker Compose.
Команды выполняются из laboratory_work_3.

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

В seed_demo замените admin логином созданного администратора. Команда создаёт
три стола, два типа бильярда, тариф 600 RUB/час и расписание ежедневно 10:00–23:00.
Повторный запуск не дублирует каталог; при конфликте существующих данных изменения
откатываются. Клиентские аккаунты создаются через API.

Каталог: <http://127.0.0.1:8000/api/tables/>.
Управление выполняется через REST API с токеном администратора.
Ответы возвращаются в JSON. Главная страница / отсутствует.
[Методы и примеры запросов](api.md).

Файл .env создайте один раз; при обновлении проекта используйте существующий.
Случайный ключ можно получить командой `python -c "import secrets; print(secrets.token_urlsafe(48))"`.
Окружение и секреты исключены из Git. requirements.txt содержит зависимости
приложения, requirements-dev.txt — также MkDocs и Ruff.

Compose публикует PostgreSQL на 127.0.0.1:5433. Данные сохраняются в именованном томе.
Для собственной PostgreSQL укажите параметры POSTGRES_* в .env. Роль должна
иметь возможность установить btree_gist и создать тестовую базу.

## Проверки и документация

```sh
.venv/bin/python manage.py check --database default
.venv/bin/python manage.py makemigrations --check --dry-run
.venv/bin/python manage.py test accounts club bookings api --noinput
.venv/bin/ruff check .
.venv/bin/ruff format --check .
.venv/bin/python -m mkdocs build --strict
.venv/bin/python -m mkdocs serve --dev-addr 127.0.0.1:8002
```

Тесты проверяют права, API, расчёт цены, отмену и конкурентные изменения.
SQLite не используется: запрет пересечений зависит от PostgreSQL.
