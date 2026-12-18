# Лабораторная работа № 3. Вариант 18 — Страхование

Учебный сервер Django REST Framework + Djoser + PostgreSQL. В архиве есть основной проект, обе практические работы, миграции, демонстрационные данные, тесты и MkDocs.

## 1. Запуск на Linux

Рекомендуется **Python 3.10** (Django 3.2 — версия из задания; ветка устарела и предназначена только для локальной учебной работы).

```bash
cd laboratory_work_3
python3.10 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Если на компьютере Python 3.11–3.13, установите Python 3.10 и создайте окружение именно им. Не нужно помещать `venv` в репозиторий.

### PostgreSQL через Docker (если Docker установлен)

```bash
docker compose up -d db
docker compose ps
```

Дождитесь состояния `healthy`. Локальный порт 5432 должен быть свободен. Если PostgreSQL уже запущен локально, можно использовать его вместо Docker. В Ubuntu/Debian после установки PostgreSQL выполните от имени администратора БД:

```bash
sudo -u postgres psql
```

```sql
CREATE ROLE insurance_user WITH LOGIN PASSWORD 'insurance_dev' CREATEDB;
CREATE DATABASE insurance_db OWNER insurance_user;
\q
```

В проекте по умолчанию используется PostgreSQL на `127.0.0.1:5432`, БД `insurance_db`, логин `insurance_user`, пароль `insurance_dev` (локальные учебные значения). При необходимости переопределите настройки окружением `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`, `POSTGRES_PORT`. Для запуска тестов пользователь БД должен иметь право CREATEDB.

### Миграции и запуск API

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py seed_demo
python manage.py practice_31
python manage.py runserver
```

Откройте <http://127.0.0.1:8000/api/>. Войдите через <http://127.0.0.1:8000/api-auth/login/> с созданным суперпользователем (он выполняет роль директора). Для проверки Djoser используйте `/auth/users/`, `/auth/token/login/`, `/auth/users/me/`, `/auth/token/logout/`. Можно работать через браузер DRF или curl с `Authorization: Token <token>`.

Данные `seed_demo` полностью вымышленные. Даты страховых и трудовых договоров формируются относительно даты запуска, чтобы аналитика была наглядной. Команда не перезаписывает уже загруженный набор. Для выполнения практики 3.1 достаточно одной команды `python manage.py practice_31` (выведет ответы всех заданий).

## 2. Документация

В отдельном терминале активируйте то же виртуальное окружение и выполните:

```bash
mkdocs serve -a 127.0.0.1:8001
```

<http://127.0.0.1:8001/> — описание модели, ER-схема, все маршруты, примеры JSON и результаты учебных данных. Основная страница для сдачи: `docs/laboratory_work_3.md`, схема `docs/insurance_schema.svg`, отдельные страницы для практик.

## 3. Проверка

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
mkdocs build --strict
```

При необходимости для предварительной проверки без PostgreSQL есть отдельные тестовые настройки: `python manage.py test --settings=config.settings_sqlite`. Это запасной режим, не основной вариант БД для сдачи.

В `CHECKLIST.md` указано, что проверено в среде подготовки и какие команды нужно выполнить на компьютере после установки зависимостей. Не используйте Django 3.2 для публичного сервиса.

## 4. Сдача

Папку `laboratory_work_3` поместите в `students/группа/laboratory_works/фамилия_имя/` своего репозитория курса. Перенесите страницу `docs/laboratory_work_3.md`, схему и страницы практик в раздел общего MkDocs-сайта курса, добавьте соответствующие пункты в его `mkdocs.yml`. Не перезаписывайте общую документацию предыдущих работ. Файл `.gitignore` уже есть.

Согласование схемы с преподавателем и личную защиту необходимо выполнить самостоятельно. Исходные файлы ранее сделанного проекта практики 2.1 не были переданы, поэтому для практики 3.1 создано автономное приложение с той же предметной областью; если преподаватель требует именно исходную модель, перенесите ORM-запросы в ранее согласованный проект.
