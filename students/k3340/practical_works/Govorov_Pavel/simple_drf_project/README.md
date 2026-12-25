# Практические работы 3.1 и 3.2

В практике 3.1 используются модели и база проекта автомобилей. Настройте `.env` в каталоге `simple_django_web_project`. Из каталога `simple_drf_project` выполните миграции и запустите скрипт.

```bash
python ../simple_django_web_project/manage.py migrate
python orm_queries.py
```

`orm_queries.py` также можно запустить кнопкой Run Python File в редакторе.

Для практики 3.2 выполните команды из каталога `simple_drf_project`.

```bash
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver 8002
```

Откройте в браузере страницы [профессий](http://127.0.0.1:8002/professions/),
[навыков](http://127.0.0.1:8002/skills/) и [воинов](http://127.0.0.1:8002/warriors/).

[Результаты и примеры запросов](../../../../../docs/lr3/practice.md).
