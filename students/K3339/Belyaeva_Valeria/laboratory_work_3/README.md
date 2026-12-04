# ЛР3 — Завуч школы

Вариант 3, Беляева Валерия Андреевна, K3339, Web 2.2. Серверная часть на Django REST Framework, PostgreSQL и Djoser.

## Запуск на macOS

1. Установи Python и PostgreSQL 16. Запусти `./start.command` из папки проекта. Скрипт запускает PostgreSQL на порту 55433, применяет миграции и загружает демоданные.
2. При первом запуске создай администратора. Выполни команду в другом терминале из той же папки.

   ```zsh
   DJANGO_SECRET_KEY="$(cat .runtime/django-key)" .venv/bin/python manage.py createsuperuser
   ```

3. Войди через [форму DRF](http://127.0.0.1:8003/api-auth/login/?next=/api/). Для запросов с токеном см. [документацию API](../docs/lr3/api.md). Обычному пользователю можно выдать разрешение `school.manage_school` в [админке Django](http://127.0.0.1:8003/admin/auth/user/).

Для подключения к собственной PostgreSQL установи зависимости из `requirements.txt` и задай в окружении `DJANGO_SECRET_KEY`, `PGDATABASE`, `PGUSER`, `PGPASSWORD`, `PGHOST`, `PGPORT`. Затем выполни `python manage.py migrate`, `python manage.py seed_demo` и `python manage.py runserver 127.0.0.1:8003`.

## Отчёт

`./.venv/bin/python -m mkdocs build --strict` собирает [отчёт](../docs/lr3/index.md) в `site/`. Команда `./.venv/bin/python -m mkdocs serve -a 127.0.0.1:8004` открывает его для просмотра на порту 8004.

[Отчёт на GitHub Pages](https://valeriabelyaeva.github.io/ITMO_ICT_WebDevelopment_2026-2027/lr3/)
