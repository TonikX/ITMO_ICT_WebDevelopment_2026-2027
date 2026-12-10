# Практические работы 3.1 и 3.2

В практике 3.1 используется проект автомобилей из практики 2.1. Запустите `manage.py shell -c` из каталога `simple_django_web_project` после настройки базы и миграций.

```bash
python manage.py shell -c "from pathlib import Path; exec(Path('../simple_drf_project/orm_queries.py').read_text(encoding='utf-8'))"
```

Для практики 3.2 выполните команды из каталога `simple_drf_project`.

```bash
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

[Результаты и примеры запросов](../../../../../docs/lr3/practice.md).
