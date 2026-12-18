# ЛР3. REST API рекламного агентства

**Студент:** Субагио Сатрио
**Группа:** K3340
**Дисциплина:** веб-программирование
**Вариант:** 8 — рекламное агентство «Луч»
**Стек:** Python 3.13, Django 5.2, Django REST Framework, Djoser, PostgreSQL

---

## 1. Цель работы

Реализовать серверную часть приложения средствами Django, Django REST
Framework и Djoser с хранением данных в PostgreSQL: спроектировать модель
БД, реализовать CRUD API через сериализаторы, подключить регистрацию,
авторизацию по токенам и вывод текущего пользователя, описать endpoint-ы
в документации MkDocs.

---

## 2. Модель данных

Схема соответствует ERD варианта 8.

| Сущность | Назначение | Связи |
|---|---|---|
| `User` | пользователь системы (`AbstractUser`) | — |
| `Client` | рекламодатель | 1:N → `Order` |
| `Executor` | сотрудник-исполнитель | 1:N → `OrderItem` |
| `Order` | заявка клиента | N:1 → `Client`, 1:1 → `PaymentOrder`, 1:N → `OrderItem` |
| `OrderItem` | позиция заказа | N:1 → `Order`, `Service`, `Executor` |
| `PaymentOrder` | платёжное поручение | 1:1 → `Order` |
| `Service` | услуга из прайс-листа | N:1 → `ServiceType`, `Unit`; M:N → `Material` |
| `ServiceType` | вид рекламных услуг | 1:N → `Service` |
| `Unit` | единица измерения | 1:N → `Service` |
| `Material` | материал услуги | M:N → `Service` |
| `ServiceMaterial` | ассоциативная таблица | N:1 → `Service`, `Material` |

Ограничения целостности:

- `Order.contract_date` пустая или не раньше `order_date`;
- `Order.status` входит в `new, concluded, in_progress, completed, cancelled`;
- `OrderItem.quantity > 0`;
- уникальность пары `(order, service)` и `(service, material)`;
- `PaymentOrder.paid_date` пустая или не раньше `issued_date`;
- один платёжный документ на заказ (`OneToOneField`).

---

## 3. Аутентификация и регистрация (Djoser)

| Метод | Endpoint | Описание |
|---|---|---|
| POST | `/auth/users/` | регистрация пользователя |
| POST | `/auth/token/login/` | получить `auth_token` |
| POST | `/auth/token/logout/` | удалить токен |
| GET | `/auth/users/me/` | данные текущего пользователя |

Токен передаётся в заголовке `Authorization: Token <auth_token>`.
Текущий пользователь сериализуется через `agency.serializers.UserSerializer`
и содержит поля `id, username, first_name, last_name, email, phone, role`.

Пример регистрации:

```bash
curl -X POST http://127.0.0.1:8000/auth/users/ \
  -H "Content-Type: application/json" \
  -d '{"username":"manager","password":"strong-pass-123","email":"m@example.com"}'
```

Пример получения токена:

```bash
curl -X POST http://127.0.0.1:8000/auth/token/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"manager","password":"strong-pass-123"}'
```

Ответ:

```json
{"auth_token": "9944b09199c62bcf9418ad846dd0e4bbdfc6ee4b"}
```

---

## 4. Endpoint-ы REST API

Базовый префикс — `/api/`. Для каждой коллекции доступны стандартные
операции `ModelViewSet`:

| Метод | URL | Операция |
|---|---|---|
| GET | `/api/<resource>/` | список |
| POST | `/api/<resource>/` | создание |
| GET | `/api/<resource>/{id}/` | чтение |
| PUT | `/api/<resource>/{id}/` | полное обновление |
| PATCH | `/api/<resource>/{id}/` | частичное обновление |
| DELETE | `/api/<resource>/{id}/` | удаление |

Ресурсы:

| Ресурс | URL | Фильтры |
|---|---|---|
| Клиенты | `/api/clients/` | — |
| Исполнители | `/api/executors/` | `is_active` |
| Виды услуг | `/api/service-types/` | — |
| Единицы измерения | `/api/units/` | — |
| Материалы | `/api/materials/` | — |
| Услуги | `/api/services/` | `service_type`, `is_active` |
| Материалы услуг | `/api/service-materials/` | — |
| Заказы | `/api/orders/` | `status`, `client` |
| Позиции заказов | `/api/order-items/` | — |
| Платёжные поручения | `/api/payment-orders/` | — |

Пагинация: 10 записей на страницу (`?page=2`).
Чтение доступно без токена, изменение — только авторизованным
(`IsAuthenticatedOrReadOnly`).

Вложенные объекты в ответах:

- `GET /api/orders/{id}/` — поле `items` (связь 1:N);
- `GET /api/services/{id}/` — поле `materials` (связь M:N);
- `GET /api/materials/{id}/` — поле `services` (обратная M:N через
  `related_name`).

### 4.1. Аналитические endpoint-ы

| Endpoint | Назначение | Параметры |
|---|---|---|
| `GET /api/analytics/completed-works/` | выполненные работы: дата оплаты, клиент, код услуги, исполнитель | `date_from`, `date_to` |
| `GET /api/analytics/payment-orders/` | платёжные поручения с клиентом, услугами и статусом оплаты | `date_from`, `date_to`, `paid` |
| `GET /api/analytics/services-by-type/` | номенклатура услуг по видам | — |
| `GET /api/analytics/client-orders/` | заявки по каждому клиенту за период | `client`, `date_from`, `date_to` |
| `GET /api/analytics/executor-workload/` | количество заявок и сумма работ по исполнителям | `date_from`, `date_to` |
| `GET /api/analytics/quarterly-report/` | отчёт о стоимости выполненных работ за квартал | `year`, `quarter` |

### 4.2. Пример: создание заказа

```bash
curl -X POST http://127.0.0.1:8000/api/orders/ \
  -H "Authorization: Token <auth_token>" \
  -H "Content-Type: application/json" \
  -d '{"client":1,"order_date":"2026-12-18","status":"new","note":"Листовки"}'
```

### 4.3. Пример: добавление позиции заказа

```bash
curl -X POST http://127.0.0.1:8000/api/order-items/ \
  -H "Authorization: Token <auth_token>" \
  -H "Content-Type: application/json" \
  -d '{"order":1,"service":1,"executor":1,"quantity":"100.00","unit_price":"15.00"}'
```

### 4.4. Пример: платёжное поручение

```bash
curl -X POST http://127.0.0.1:8000/api/payment-orders/ \
  -H "Authorization: Token <auth_token>" \
  -H "Content-Type: application/json" \
  -d '{"order":1,"number":"PP-001","issued_date":"2026-12-18","amount":"1500.00"}'
```

### 4.5. Пример ответа заказа

```json
{
  "id": 1,
  "client": 1,
  "client_name": "ООО Ромашка",
  "order_date": "2026-12-18",
  "contract_date": null,
  "status": "new",
  "note": "Листовки",
  "items": [
    {
      "id": 1,
      "order": 1,
      "service": 1,
      "service_name": "Печать листовок",
      "executor": 1,
      "executor_name": "Петров Пётр",
      "quantity": "100.00",
      "unit_price": "15.00",
      "subtotal": "1500.00"
    }
  ],
  "total_amount": "1500.00"
}
```

---

## 5. Структура проекта

```
laboratory_work_3/
├── lab3_project/
│   ├── settings.py        # DRF, Djoser, PostgreSQL
│   ├── settings_test.py   # SQLite для тестов
│   └── urls.py            # /admin, /api, /auth
├── agency/
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   ├── urls.py
│   ├── admin.py
│   ├── tests.py
│   └── migrations/
├── requirements.txt
└── manage.py
```

---

## 6. Запуск и проверка

```powershell
pip install -r requirements.txt
Copy-Item .env.example .env
python manage.py migrate
python manage.py runserver
```

Тесты:

```powershell
$env:DJANGO_SETTINGS_MODULE='lab3_project.settings_test'
python manage.py test agency
```

Проверяются регистрация, выдача токена, текущий пользователь, запрет
записи без авторизации, создание заказа с позицией и платежом,
уникальность платежа, положительное количество, уникальность услуги
в заказе, вложенные 1:N и M:N объекты, а также все аналитические
endpoint-ы. Всего 15 тестов.

---

## 7. Вывод

Реализован REST API рекламного агентства: модель данных по ERD,
сериализаторы и ViewSet-ы DRF, регистрация и токен-авторизация Djoser,
хранение в PostgreSQL, ограничения целостности и тесты. Документация
endpoint-ов оформлена в MkDocs.
