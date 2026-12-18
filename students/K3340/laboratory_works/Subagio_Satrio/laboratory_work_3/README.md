# Лабораторная работа 3 — REST API рекламного агентства

Вариант 8: рекламное агентство «Луч». Серверная часть реализована на
Django + Django REST Framework + Djoser, база данных — PostgreSQL.

Автор: Субагио Сатрио, группа K3340.

## Возможности

- модели предметной области по ERD: клиенты, исполнители, заказы,
  позиции заказов, платёжные поручения, услуги, виды услуг, единицы
  измерения, материалы;
- CRUD REST API для всех сущностей (`ModelViewSet` + `DefaultRouter`);
- регистрация, авторизация по токену и вывод текущего пользователя
  средствами Djoser;
- фильтрация списков по query-параметрам:
  - `GET /api/orders/?status=new&client=1`
  - `GET /api/services/?service_type=1&is_active=true`
  - `GET /api/executors/?is_active=true`
- ограничения целостности на уровне БД: уникальность услуги в заказе,
  один платёжный документ на заказ, положительное количество, даты.

## Установка

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Создайте базу PostgreSQL и скопируйте настройки в `.env`:

```powershell
Copy-Item .env.example .env
```

Примените миграции и создайте суперпользователя:

```powershell
python manage.py migrate
python manage.py createsuperuser
```

Запуск сервера:

```powershell
python manage.py runserver
```

## Аутентификация

| Метод | Endpoint | Назначение |
|---|---|---|
| POST | `/auth/users/` | регистрация |
| POST | `/auth/token/login/` | получить токен |
| POST | `/auth/token/logout/` | удалить токен |
| GET | `/auth/users/me/` | текущий пользователь |

Токен передаётся в заголовке:

```
Authorization: Token <auth_token>
```

Чтение API доступно без авторизации, изменение — только с токеном
(`IsAuthenticatedOrReadOnly`).

## Тесты

```powershell
$env:DJANGO_SETTINGS_MODULE='lab3_project.settings_test'
python manage.py test agency
```

`settings_test.py` использует SQLite в памяти, поэтому PostgreSQL для
тестов не требуется.

## Структура

```
laboratory_work_3/
├── lab3_project/          # настройки, корневые URL
├── agency/                # приложение предметной области
│   ├── models.py          # модели по ERD
│   ├── serializers.py     # сериализаторы DRF
│   ├── views.py           # ViewSet-ы
│   ├── urls.py            # DefaultRouter
│   ├── admin.py           # Django-admin
│   └── tests.py           # тесты API
├── requirements.txt
├── .env.example
└── manage.py
```
