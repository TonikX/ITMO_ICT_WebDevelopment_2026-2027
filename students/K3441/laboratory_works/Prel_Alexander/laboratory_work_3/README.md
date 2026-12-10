# ЛР3. API администратора гостиницы

Прель Александр · К3441 · вариант 1. Сервер на Django REST Framework, база PostgreSQL. [Отчёт MkDocs](https://alexander-prel.github.io/ITMO_ICT_WebDevelopment_2026-2027/lr3/report.html) · [Схема базы данных](docs/schema.md).

## Запуск на macOS или Linux

Потребуются Python 3.9 или 3.10 и PostgreSQL 16 с ICU. Утилиты PostgreSQL должны быть в PATH. Из корня репозитория выполните команды ниже. Для Python 3.10 замените python3.9 в первой команде создания окружения на python3.10.

~~~bash
cd students/K3441/laboratory_works/Prel_Alexander/laboratory_work_3
python3.9 -m venv .venv-lr3
.venv-lr3/bin/python -m pip install -r requirements-lock.txt
python3 tools/lr3.py setup
python3 tools/lr3.py start
~~~

Команда setup создаёт локальную базу, применяет миграции и загружает демонстрационные записи. Откройте http://127.0.0.1:9030/api/ и нажмите Log in. Учебный администратор — admin / DemoAdmin!2026. Практики ORM запускаются командой python3 tools/lr3.py practice. Для остановки нажмите Ctrl+C и выполните python3 tools/lr3.py stop-db.

Для локальной сборки отчёта установите MkDocs 1.6.1 и выполните в папке работы команду `python3 -m mkdocs build --strict`.
