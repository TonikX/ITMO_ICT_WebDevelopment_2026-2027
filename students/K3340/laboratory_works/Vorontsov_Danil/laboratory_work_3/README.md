# Лабораторная работа 3. Альпинистский клуб

Вариант 15. Серверная часть на Django REST Framework и PostgreSQL. В этом же проекте находятся практики 3.1 и 3.2.

## Запуск в PowerShell

Нужны Python 3.12 и запущенный Docker Desktop. Выполните команды из папки с файлом manage.py.

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe init_local_env.py
docker compose -p web-lab3-variant15 up -d --wait db
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_demo
.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py runserver
~~~

Откройте [API](http://127.0.0.1:8000/api/) и войдите в созданную учётную запись через кнопку Log in. Страницы DRF позволяют просматривать ответы и отправлять запросы. Для работы по токену используйте маршруты из [описания API](docs/api.md#uchotnye-zapisi).

PostgreSQL доступен на локальном порту 55432. Если он занят, задайте другой порт через `$env:POSTGRES_PORT` перед запуском Docker и Django. При наличии своего PostgreSQL задайте `POSTGRES_HOST`, `POSTGRES_PORT`, `POSTGRES_DB`, `POSTGRES_USER` и `POSTGRES_PASSWORD` в PowerShell и пропустите запуск Docker.

Команда `init_local_env.py` создаёт случайные значения для ключа Django и пароля PostgreSQL в локальном `.env`. Файл исключён из Git. Сохраните его для следующих запусков. Переменные окружения, заданные вручную, имеют приоритет. Если база PostgreSQL уже создана, при смене пароля роль необходимо обновить в самой базе.

## Практические работы

Практика 3.1 использует отдельную учебную базу SQLite и модели автовладельцев на основе практики 2.1. Запуск печатает результаты всех трёх заданий.

~~~powershell
.\.venv\Scripts\python.exe manage.py migrate --settings=practice_3_1.settings
.\.venv\Scripts\python.exe manage.py practice31 --settings=practice_3_1.settings
~~~

Практика 3.2 доступна после обычного запуска сервера. Для неё предусмотрены маршруты [умений](http://127.0.0.1:8000/practice-3-2/skills/), [профессий](http://127.0.0.1:8000/practice-3-2/professions/), [воинов](http://127.0.0.1:8000/practice-3-2/warriors/) и [воинов с умениями](http://127.0.0.1:8000/practice-3-2/warriors/skills/). Запросы для проверки приведены в [документации практик](docs/practices.md).

## Документация и проверка

~~~powershell
.\.venv\Scripts\python.exe -m mkdocs serve
~~~

Сайт документации открывается по адресу [127.0.0.1:8000](http://127.0.0.1:8000/). Если Django уже запущен, используйте `-a 127.0.0.1:8001`.

~~~powershell
.\.venv\Scripts\python.exe manage.py test mountaineering practice_3_2
.\.venv\Scripts\python.exe -m mkdocs build --strict
~~~

Для быстрой проверки на SQLite без Docker можно задать `$env:LAB3_SQLITE = "1"` перед миграциями и запуском. Основная конфигурация проекта использует PostgreSQL.
