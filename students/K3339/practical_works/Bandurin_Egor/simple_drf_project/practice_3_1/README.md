# Практика 3.1. Запросы в Django ORM

Бандурин Егор Сергеевич, K3339.

Команда `practice_31` заполняет SQLite данными о владельцах и автомобилях и выполняет десять запросов. Повторный запуск сохраняет записи без дубликатов.

```bash
cd students/K3339/practical_works/Bandurin_Egor/simple_drf_project/practice_3_1
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py practice_31
```

Запросы находятся в [queries.py](project_first_app/queries.py). Тесты запускаются командой `python manage.py test`.

[Отчёт с результатами](../../../../../../docs/practices/practice-31.md)
