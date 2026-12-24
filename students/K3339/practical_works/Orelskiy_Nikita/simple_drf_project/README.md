# Практики 3.1 и 3.2

Орельский Никита Сергеевич, K3339, Web 2.4.

В `project_first_app` я выполнил запросы к моделям автомобилей и владельцев. В `warriors_app` реализовал API воинов, профессий и навыков. Для практик использовал одну базу SQLite. Примеры запросов и результаты приведены в [отчете](https://nikitaorela.github.io/ITMO_ICT_WebDevelopment_2026-2027/practice3/report/).

## Запуск

В каталоге `simple_drf_project` с файлом `manage.py` выполните команды. Потребуются Python 3.10 и uv.

```sh
uv sync --frozen
uv run --frozen python manage.py migrate
uv run --frozen python manage.py cars
uv run --frozen python manage.py seed_warriors
uv run --frozen python manage.py runserver 127.0.0.1:8000
```

Команда `cars` выводит результаты запросов в терминал. После запуска сервера откройте [список воинов](http://127.0.0.1:8000/warriors/list/) и [профессии](http://127.0.0.1:8000/professions/).

Проверить обе практики можно командой `uv run --frozen python manage.py test`.
