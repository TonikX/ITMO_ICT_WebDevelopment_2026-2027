# Практическая работа 2.2

Бандурин Егор Сергеевич, K3339.

Возможности 2.1, связь многие ко многим, списки владельцев и автомобилей, формы создания, редактирования и удаления.

Это самостоятельный проект в состоянии после практики 2.2. Используются Python 3.13, Django 5.2.19 и SQLite.

## Запуск

Из корня репозитория:

```bash
cd students/K3339/practical_works/Bandurin_Egor/practice_2_2
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py loaddata practice_22
python manage.py createsuperuser
python manage.py runserver
```

Адрес сайта: `http://127.0.0.1:8000/`. У проекта собственная база `db.sqlite3` в его папке.

## Что показать

| Адрес | Назначение |
| --- | --- |
| `/owners/` | Список владельцев |
| `/owners/add/` | Добавление владельца |
| `/cars/` | Список автомобилей |
| `/cars/add/` | Добавление автомобиля |
| `/cars/1/` | Карточка автомобиля |
| `/cars/1/edit/` | Редактирование |
| `/cars/1/delete/` | Подтверждение удаления |
| `/admin/` | Управление данными |

## Где находится код

| Файл | Содержание |
| --- | --- |
| `project_first_app/models.py` | Owner.cars через Ownership |
| `project_first_app/views.py` | Функции владельцев и классы автомобилей |
| `project_first_app/forms.py` | OwnerForm и CarForm |

Маршруты приложения находятся в `project_first_app/urls.py`, настройки проекта в `django_project_bandurin/settings.py`, HTML-шаблоны в `templates`.

## Данные

Шесть владельцев, семь автомобилей, шесть периодов владения и два удостоверения.

## Проверка

```bash
python manage.py check
python manage.py test
python manage.py makemigrations --check --dry-run
```

## Отчёт

[Отчёт по практике 2.2](../../../../../docs/practices/practice-22.md).
