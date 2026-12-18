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
- вложенные объекты: `Order.items` (1:N) и `Service.materials` (M:N),
  а также обратная связь `Material.services` через `related_name`;
- аналитические endpoint-ы варианта 8 (см. ниже);
- ограничения целостности на уровне БД: уникальность услуги в заказе,
  один платёжный документ на заказ, положительное количество, даты.

## Аналитические запросы

| Endpoint | Назначение |
|---|---|
| `GET /api/analytics/completed-works/` | выполненные работы: дата оплаты, клиент, услуга, исполнитель |
| `GET /api/analytics/payment-orders/` | платёжные поручения с услугами и статусом оплаты |
| `GET /api/analytics/services-by-type/` | номенклатура услуг по видам |
| `GET /api/analytics/client-orders/` | заявки клиентов за период |
| `GET /api/analytics/executor-workload/` | количество заявок и сумма работ по исполнителям |
| `GET /api/analytics/quarterly-report/` | отчёт о стоимости выполненных работ за квартал |

Параметры: `date_from`, `date_to` (`YYYY-MM-DD`), `client`, `paid`
(`true`/`false`), `year`, `quarter`.

Примеры:

```powershell
GET /api/analytics/completed-works/?date_from=2026-01-01&date_to=2026-12-31
GET /api/analytics/client-orders/?client=1
GET /api/analytics/quarterly-report/?year=2026&quarter=4
```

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

Демонстрационные данные (идемпотентно):

```powershell
python manage.py seed_data
```

| Логин | Пароль | Роль |
|---|---|---|
| `admin` | `admin12345` | суперпользователь |
| `manager` | `pass12345` | менеджер |
| `executor` | `pass12345` | исполнитель |

Запуск сервера:

```powershell
python manage.py runserver
```

## CORS для ЛР4

Клиентская часть на Vite работает на другом origin, поэтому в настройках
подключён `django-cors-headers` и разрешены адреса `http://localhost:5173`
и `http://127.0.0.1:5173`. Если Vite выбрал другой порт, добавьте его в
`CORS_ALLOWED_ORIGINS` в `lab3_project/settings.py` и перезапустите сервер.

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

Чтение API доступно без авторизации. Изменять данные могут только
пользователи с ролью `admin` или `manager`
(`IsAuthenticatedOrReadOnly` + `IsManagerOrAdminOrReadOnly`).
Самостоятельная регистрация создаёт пользователя с ролью `client`.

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
