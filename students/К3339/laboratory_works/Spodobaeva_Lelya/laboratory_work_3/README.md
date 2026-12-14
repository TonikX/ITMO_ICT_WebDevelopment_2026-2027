# Лабораторная работа №3 Библиотека

Леля Сподобаева, К3339. Вариант №2. Проект предназначен для сотрудников библиотеки. В нём можно вести фонд, выдавать и возвращать экземпляры, регистрировать читателей и формировать отчёты.

[Отчёт ЛР3 в MkDocs](https://lalalalalalalalalalalalata-del.github.io/ITMO_ICT_WebDevelopment_2026-2027/lr3/report/). Ссылка будет доступна после публикации документации.

## Установка на macOS

Команды выполняются из папки `students/К3339/laboratory_works/Spodobaeva_Lelya/laboratory_work_3/`. Проверено на Python 3.12.16 (arm64), Django 5.2.19, Django REST Framework 3.17.2, Djoser 2.3.5 и PostgreSQL 18.3.

На новом компьютере установите Python 3.12 и создайте отдельное окружение.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Запустите сервер в Postgres.app. Один раз создайте базу `library_db` под локальной ролью. В примере имя роли совпадает с именем пользователя macOS.

```bash
export PATH="/Applications/Postgres.app/Contents/Versions/latest/bin:$PATH"
pg_isready -h 127.0.0.1 -p 5432
createdb -h 127.0.0.1 -p 5432 -U "$USER" library_db
```

При первом запуске создайте локальный `.env` со случайным ключом. Файл игнорируется Git.

```bash
if [ ! -f .env ]; then
  (
    umask 077
    {
      printf 'DJANGO_SECRET_KEY='
      python -c 'from secrets import token_urlsafe; print(token_urlsafe(48))'
      sed '/^DJANGO_SECRET_KEY=/d' .env.example
    } > .env
  )
fi
```

Укажите `POSTGRES_USER` и `POSTGRES_PASSWORD` в этом файле, если PostgreSQL требует другие данные подключения.

## Запуск

В подготовленной папке достаточно активировать `.venv`. Миграции и демонстрационные данные применяются к `library_db`.

```bash
source .venv/bin/activate
python manage.py migrate
python manage.py seed_data
python manage.py createsuperuser
python manage.py runserver 127.0.0.1:8003
```

Команда `createsuperuser` нужна один раз. Для встроенного интерфейса войдите с этим аккаунтом через страницу входа DRF. Для запросов из терминала получите токен в `POST /auth/token/login/` и передайте его в заголовке `Authorization: Token <токен>`. Обычному аккаунту права сотрудника выдаёт администратор Django с помощью флага `is_staff`.

- [Интерфейс DRF](http://127.0.0.1:8003/api/)
- [Вход в DRF](http://127.0.0.1:8003/api-auth/login/?next=/api/)
- [Django Admin](http://127.0.0.1:8003/admin/)
- [Отчёт за демонстрационный месяц](http://127.0.0.1:8003/api/reports/monthly/?year=2026&month=11)

`seed_data` сообщает месяц для отчёта. Команда не добавляет дубликатов при повторном запуске.

## Проверки и отчёт

Роли PostgreSQL нужно право `CREATEDB`. Django использует отдельную тестовую базу `test_library_db`.

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
```

Для локального просмотра запустите MkDocs из рабочей копии с документацией, где находятся `mkdocs.yml` и `docs/lr3`. Используйте активное виртуальное окружение ЛР3.

```bash
mkdocs serve --dev-addr 127.0.0.1:8004
```

Локальный отчёт открывается по адресу [локальный отчёт MkDocs](http://127.0.0.1:8004/ITMO_ICT_WebDevelopment_2026-2027/lr3/report/). В нём приведены схема, все маршруты и примеры JSON.
