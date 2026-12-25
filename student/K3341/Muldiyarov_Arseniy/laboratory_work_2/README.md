# Лабораторная работа 2, вариант 1 «Список отелей»

- `django_project_surname/` практики 2.1, 2.2, 2.3 (SQLite)
- `hotel_project/` сайт со списком отелей (PostgreSQL)
- `docs/`, `mkdocs.yml` отчёт

Быстрый запуск сайта (подробнее в docs/lab_run.md):

```
cd hotel_project
pip install -r ../requirements.txt
python manage.py migrate
python manage.py seed
python manage.py runserver
```

Отчёт: `mkdocs serve` из корня.
