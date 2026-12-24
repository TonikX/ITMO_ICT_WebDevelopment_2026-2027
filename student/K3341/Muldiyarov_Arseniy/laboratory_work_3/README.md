# Лабораторная работа 3

Арсений Мульдияров, K3341. Тема — библиотека видеоигр и учёт игрового прогресса.
В проекте три независимые части: две практики и основное REST API.
Используются Python 3.10+ (рекомендуется 3.12), Django 5.2, DRF, Djoser и PostgreSQL 16.

## Установка (macOS)

Распаковать архив, открыть папку laboratory_work_3 в PyCharm.
В терминале из этой папки:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Если окружение уже создано, достаточно активировать его и повторить установку зависимостей.

## Лабораторная работа: PostgreSQL и REST API

Запустить Docker Desktop. Из laboratory_work_3:

```bash
cp -n .env.example .env
docker compose up -d --wait
docker compose ps
cd game_library
python manage.py migrate
python manage.py createsuperuser
```

При создании администратора указать собственный логин (например, admin), email и пароль.
Пароль при вводе в терминале не отображается. Затем:

```bash
python manage.py seed_demo --username admin
python manage.py test
python manage.py runserver 8004
```

Вместо admin подставить выбранный логин. seed_demo добавит демонстрационные
игры и примеры в библиотеку этого пользователя. Повторный запуск не дублирует данные.
Названия игр, студий и даты в примерах условные.
Два дополнительных учётных аккаунта для статистики не имеют доступного пароля.

Открыть http://127.0.0.1:8004/api/ — корень API.
Войти через http://127.0.0.1:8004/api-auth/login/ для работы в браузере;
каталог доступен без авторизации, запись в каталог — только администраторам.

Основные адреса:

- http://127.0.0.1:8004/api/games/
- http://127.0.0.1:8004/api/studios/
- http://127.0.0.1:8004/api/studios/1/games/
- http://127.0.0.1:8004/api/games/1/details/
- http://127.0.0.1:8004/api/library/
- http://127.0.0.1:8004/api/stats/genres/
- http://127.0.0.1:8004/api/stats/platforms/
- http://127.0.0.1:8004/api/stats/popularity/
- http://127.0.0.1:8004/api/stats/my/
- http://127.0.0.1:8004/admin/

На новой базе идентификаторы начинаются с 1, но если данные добавлялись раньше,
ID нужно взять из ответа соответствующего списка.

Для регистрации и проверки токенов см. docs/auth.md.
Для всех CRUD-запросов и примеров — docs/api.md.
Секреты в .env предназначены для локальной разработки; не используйте их на публичном сервере.
Если имеется установленный PostgreSQL, Docker не обязателен: создать отдельную БД,
пользователя с правом CREATEDB (для тестов) и заполнить .env своими настройками.
SQLite для основной работы не используется.

Остановка сервера: Control+C. Из game_library:

```bash
cd ..
docker compose stop
```

Команда сохраняет данные. Не использовать down -v, если нужно сохранить БД.

## Практика 3.1

Из laboratory_work_3:

```bash
cd practice_3_1
python manage.py migrate
python manage.py shell -c 'from orm_queries import run; run()'
cd ..
```

Отдельная копия модели из ЛР2 с минимальной конфигурацией для ORM.
Старый проект не меняется.

## Практика 3.2

```bash
cd practice_3_2
python manage.py migrate
python manage.py seed_demo
python manage.py test
python manage.py runserver 8003
```

http://127.0.0.1:8003/api/warriors/professions/ и
http://127.0.0.1:8003/api/warriors/skills/. Остановить Control+C и вернуться cd ..

## MkDocs

Из laboratory_work_3:

```bash
mkdocs serve -a 127.0.0.1:8000
```

Открыть http://127.0.0.1:8000/. Для публикации в существующий сайт курса см.
docs/submission.md. Не заменять старую документацию.

Проверка кода выполнена на PostgreSQL 16.2 (основное API, 9 тестов);
практика 3.2 проверена на SQLite (5 тестов).
Docker Compose — способ запуска на Mac; Docker Desktop отдельно нужен на компьютере.
