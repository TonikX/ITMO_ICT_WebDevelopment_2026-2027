# Практическая работа 2.1

Бандурин Егор Сергеевич, K3339.

Проект Django, модели автомобилей и владельцев, миграции, админка и страница владельца.

Это самостоятельный проект в состоянии после практики 2.1. Используются Python 3.13, Django 5.2.19 и SQLite.

## Запуск

Из корня репозитория:

```bash
cd students/K3339/practical_works/Bandurin_Egor/practice_2_1
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py loaddata practice_21
python manage.py createsuperuser
python manage.py runserver
```

Адрес сайта: `http://127.0.0.1:8000/`. У проекта собственная база `db.sqlite3` в его папке.

## Что показать

| Адрес | Назначение |
| --- | --- |
| `/owner/1/` | Страница владельца |
| `/admin/` | Управление данными |

## Где находится код

| Файл | Содержание |
| --- | --- |
| `project_first_app/models.py` | Owner, Car, Ownership, DriverLicense |
| `project_first_app/views.py` | Функция owner_detail |
| `project_first_app/admin.py` | Регистрация моделей и проверка владения |

Маршруты приложения находятся в `project_first_app/urls.py`, настройки проекта в `django_project_bandurin/settings.py`, HTML-шаблоны в `templates`.

## Данные

Два владельца, четыре автомобиля, шесть периодов владения и два удостоверения.

## Проверка

```bash
python manage.py check
python manage.py test
python manage.py makemigrations --check --dry-run
```

## Отчёт

[Отчёт по практике 2.1](../../../../../docs/practices/practice-21.md).
