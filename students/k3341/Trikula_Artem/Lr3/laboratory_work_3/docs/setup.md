# Локальный запуск

Из корня каталога студента установите зависимости Poetry и подготовьте PostgreSQL. В примерах используется отдельная база `lr3_airport_demo`.

```powershell
poetry install
createdb -h 127.0.0.1 -U postgres lr3_airport_demo
if (-not (Test-Path Lr3/laboratory_work_3/.env)) {
    Copy-Item Lr3/laboratory_work_3/.env.example Lr3/laboratory_work_3/.env
}
```

В `Lr3/laboratory_work_3/.env` задайте `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=true`, параметры подключения `POSTGRES_HOST`, `POSTGRES_PORT`, `POSTGRES_USER`, `POSTGRES_PASSWORD` и `POSTGRES_AIRPORT_DB=lr3_airport_demo`.

```powershell
poetry run python Lr3/laboratory_work_3/manage.py migrate
poetry run python Lr3/laboratory_work_3/manage.py seed_airport_demo
poetry run python Lr3/laboratory_work_3/manage.py runserver 127.0.0.1:8000
```

Базовый адрес API — `http://127.0.0.1:8000/api/airport/`. Примеры с фиксированными ключами рассчитаны на исходные учебные данные. Для повторной демонстрации операций записи используйте чистую учебную базу.

## Просмотр и сборка MkDocs

В отдельном терминале выполните:

```powershell
poetry run mkdocs serve -f Lr3/laboratory_work_3/mkdocs.yml -a 127.0.0.1:8001
```

Откройте [справочник MkDocs](http://127.0.0.1:8001/). Статическая сборка работает независимо от Django и PostgreSQL.

```powershell
poetry run mkdocs build --strict -f Lr3/laboratory_work_3/mkdocs.yml
```

Результат сборки появится в `Lr3/laboratory_work_3/site/`.
