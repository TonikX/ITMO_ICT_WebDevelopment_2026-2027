# Практическая работа 2.3

Бандурин Егор Сергеевич, K3339.

Возможности 2.2, владелец на основе AbstractUser, паспорт, адрес и национальность, регистрация, вход и выход.

Это самостоятельный проект в состоянии после практики 2.3. Используются Python 3.13, Django 5.2.19 и SQLite.

## Запуск

Из корня репозитория:

```bash
cd students/K3339/practical_works/Bandurin_Egor/practice_2_3
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py loaddata practice_23
python manage.py createsuperuser
python manage.py runserver
```

Адрес сайта: `http://127.0.0.1:8000/`. У проекта собственная база `db.sqlite3` в его папке.

## Что показать

| Адрес | Назначение |
| --- | --- |
| `/owners/` | Список пользователей |
| `/owners/add/` | Регистрация |
| `/login/` | Вход |
| `/owner/1/` | Карточка пользователя |
| `/cars/` | Автомобили и операции из 2.2 |
| `/admin/` | Пользователи и дополнительные поля |

## Где находится код

| Файл | Содержание |
| --- | --- |
| `project_first_app/models.py` | Owner(AbstractUser) и дополнительные поля |
| `project_first_app/forms.py` | Регистрация через UserCreationForm |
| `project_first_app/views.py` | Регистрация и вывод данных пользователя |
| `project_first_app/admin.py` | OwnerAdmin(UserAdmin) |
| `project_first_app/migrations/0002_owner_user.py` | Перенос владельцев и прежних пользователей |

Маршруты приложения находятся в `project_first_app/urls.py`, настройки проекта в `django_project_bandurin/settings.py`, HTML-шаблоны в `templates`.

## Данные

Семь обычных пользователей, семь автомобилей, шесть периодов владения и два удостоверения. Пароли в наборе данных непригодны для входа. Для входа создайте суперпользователя или зарегистрируйтесь через сайт.

## Проверка

```bash
python manage.py check
python manage.py test
python manage.py makemigrations --check --dry-run
```

## Отчёт

[Отчёт по практике 2.3](../../../../../docs/practices/practice-23.md).
