# REST API

Адрес локального сервера — `http://127.0.0.1:8000`. В защищённых запросах
передаётся `Authorization: Token …`. Форматы, правила, ошибки и curl-примеры
описаны ниже. Перечислены все прикладные операции;
HEAD/OPTIONS в таблицу не включены.

## Формы ответов

| Обозначение | Поля |
|---|---|
| Регистрация | `id`, `username`, `email`, `first_name`, `last_name` |
| Профиль | `id`, `username`, `email`, `first_name`, `last_name`, `is_staff` |
| Тип бильярда | `id`, `name`, `description` |
| Тариф | `id`, `code`, `name`, `hourly_price`, `is_active`, `created_at` |
| Стол | `id`, `number`, `billiard_type`, `tariff`, `description`, `is_active` |
| Часы работы | `weekday`, `is_closed`, `opens_at`, `closes_at` |
| Бронь | `id`, `user`, `table`, `tariff`, `starts_at`, `ends_at`, `status`, `total_price`, `created_at`, `cancelled_at` |
| Страница X | `count`, `next`, `previous`, `results` — массив объектов X |

В обычных CRUD-ответах ссылки на связанные объекты представлены целыми ID.
Отдельные вложенные GET-ответы описаны ниже. Время брони — ISO 8601
с часовым поясом, стоимость — десятичная строка. `cancelled_at` равен NULL
до отмены. Пароль и токен не входят в публичные формы объектов.

## Аккаунт

| Метод | URL | Доступ | Параметры | Успешный ответ |
|---|---|---|---|---|
| POST | `/auth/users/` | Гость | JSON: обязательные `username`, `email`, `password`; необязательные `first_name`, `last_name` | 201, Регистрация |
| POST | `/auth/token/login/` | Гость | JSON: `username`, `password` | 200, `auth_token` |
| POST | `/auth/token/logout/` | Клиент | Нет тела | 204, нет тела |
| GET | `/auth/users/me/` | Клиент | Нет | 200, Профиль |
| PATCH | `/auth/users/me/` | Клиент | JSON: переданные `email`, `first_name`, `last_name` | 200, Профиль |
| POST | `/auth/users/set_password/` | Клиент | JSON: `current_password`, `new_password` | 204, нет тела; токен отозван |

Вспомогательный `GET /api/` требует токен и возвращает 200 со ссылками на
`billiard-types`, `tables`, `tariffs`, `opening-hours`, `bookings`.
Маршруты DRF также поддерживают суффикс формата `.json`; это варианты адресации
тех же операций, а не дополнительные предметные действия.

## Каталог и расписание

GET доступен гостю. POST/PUT/PATCH требуют активного администратора.
Для списков необязателен query-параметр `page`.

| Метод | URL | Параметры | Успешный ответ |
|---|---|---|---|
| GET | `/api/billiard-types/` | Query: `page` | 200, Страница типов бильярда |
| POST | `/api/billiard-types/` | JSON: `name`; необязательный `description` | 201, Тип бильярда |
| GET | `/api/billiard-types/{id}/` | Path: `id` | 200, Тип бильярда |
| PUT | `/api/billiard-types/{id}/` | Path: `id`; JSON: `name`, необязательный `description` | 200, Тип бильярда |
| PATCH | `/api/billiard-types/{id}/` | Path: `id`; JSON: переданные `name`, `description` | 200, Тип бильярда |
| GET | `/api/tariffs/` | Query: `page` | 200, Страница тарифов |
| POST | `/api/tariffs/` | JSON: `code`, `name`, `hourly_price` | 201, активный Тариф |
| GET | `/api/tariffs/{id}/` | Path: `id` | 200, Тариф |
| PATCH | `/api/tariffs/{id}/` | Path: `id`; JSON: `is_active` | 200, Тариф |
| GET | `/api/tables/` | Query: `page`, `billiard_type` — положительный ID | 200, Страница столов |
| POST | `/api/tables/` | JSON: `number`, `billiard_type`, `tariff`; необязательные `description`, `is_active` | 201, Стол |
| GET | `/api/tables/{id}/` | Path: `id` | 200, Стол |
| PUT | `/api/tables/{id}/` | Path: `id`; JSON: `number`, `billiard_type`, `tariff`; необязательные `description`, `is_active` | 200, Стол |
| PATCH | `/api/tables/{id}/` | Path: `id`; JSON: переданные `number`, `billiard_type`, `tariff`, `description`, `is_active` | 200, Стол |
| GET | `/api/opening-hours/` | Query: `page` | 200, Страница часов работы |
| GET | `/api/opening-hours/{weekday}/` | Path: `weekday`, 1–7 | 200, Часы работы |
| PATCH | `/api/opening-hours/{weekday}/` | Path: `weekday`; JSON: переданные `is_closed`, `opens_at`, `closes_at` | 200, Часы работы |

PUT использует обязательность полей сериализатора; PATCH изменяет только
переданные поля. Для открытия закрытого дня нужны `is_closed: false` и обе
границы времени. Гости видят активные тарифы и доступные столы, администратор —
также отключённые. Цена существующей версии тарифа не редактируется.

## Доступность и брони

| Метод | URL | Доступ | Параметры | Успешный ответ |
|---|---|---|---|---|
| GET | `/api/tables/{id}/availability/` | Гость | Path: `id`; обязательный query: `date`, YYYY-MM-DD | 200, `table`, `date`, `timezone`, `slot_minutes`, `max_duration_minutes`, `busy`, `free_slots` |
| GET | `/api/bookings/` | Клиент | Query: `page` | 200, Страница собственных броней; администратору — всех |
| POST | `/api/bookings/` | Клиент | JSON: `table`, `starts_at`, `ends_at` | 201, Бронь |
| GET | `/api/bookings/{id}/` | Владелец или администратор | Path: `id` | 200, Бронь |
| POST | `/api/bookings/{id}/cancel/` | Владелец или администратор | Path: `id`; тело не требуется | 200, Бронь со статусом `cancelled` |

Массивы доступности содержат только `starts_at` и `ends_at`, без данных клиента.
Владелец отменяет бронь до начала, администратор — до окончания.
Чужая бронь скрывается ответом 404. Повторная отмена идемпотентна.
Конфликт пересечения или изменения настроек возвращает 409, неверные поля —
400, отсутствие токена — 401, недостаточные права — 403. Запрещённые операции
DELETE и произвольное редактирование брони не предоставляются.

## Правила бронирования

Начало строго в будущем, начало и конец кратны 30 минутам, длительность
30–240 минут в пределах одного календарного дня и часов работы клуба.
Время передаётся в ISO 8601 с явным часовым поясом, проверяется в Europe/Moscow.
Цена вычисляется сервером через Decimal с округлением HALF_UP до копеек.
Новый тариф применяется только к новым броням. Сокращение расписания,
отключение стола или смена дисциплины не могут нарушить незавершённые брони.

Поля владельца, цены, тарифа и статуса не принимаются при создании брони.
Регистрация не принимает права администратора. Email обязателен, вход — по username.
Активация и восстановление пароля по email не подключены.

## Вложенные объекты

| Метод | URL | Доступ | Параметры | Успешный ответ |
|---|---|---|---|---|
| GET | `/api/billiard-types/{id}/tables/` | Гость | Path: `id` типа бильярда | 200, `id`, `name`, `description`, `tables` — массив объектов «Стол» |
| GET | `/api/tables/{id}/clients/` | Администратор | Path: `id` стола | 200, `id`, `number`, `clients` — массив объектов с `id`, `username`, `first_name`, `last_name` |

Первый запрос демонстрирует связь **1:N** между типом бильярда и столами.
Для гостя и клиента вложенный массив содержит только активные столы
с активным тарифом, для администратора — все столы данного типа.

Второй демонстрирует связь **M:N** между пользователями и столами через
`Booking`. Выводятся все когда-либо бронировавшие этот стол пользователи,
включая отменённые брони; повторные бронирования не дублируют клиента.
Данные клиентов доступны только администратору. Пароли, токены и email
в этот ответ не входят. Массивы вложенных объектов не имеют пагинации.
Отсутствующий ID возвращает 404, недостаточные права — 401/403.

Пример ответа для типа бильярда с одним доступным столом:

```json
{
  "id": 1,
  "name": "Пул",
  "description": "",
  "tables": [
    {"id": 1, "number": 1, "billiard_type": 1, "tariff": 1, "description": "", "is_active": true}
  ]
}
```

Пример истории клиентов стола:

```json
{
  "id": 1,
  "number": 1,
  "clients": [{"id": 2, "username": "player", "first_name": "Иван", "last_name": "Петров"}]
}
```

## Аналитические запросы

Все четыре GET-запроса доступны только администратору. Обязательные
query-параметры: `date_from` и `date_to`, формат YYYY-MM-DD. Обе даты включены.
Отбираются брони, начало которых попадает в период по Europe/Moscow;
в SQL используется фильтр по локальной дате начала брони.
Начало периода не может быть позже окончания. Ошибки параметров возвращают 400,
отсутствие токена — 401, права клиента — 403.

| Метод | URL | Параметры | Успешный ответ |
|---|---|---|---|
| GET | `/api/reports/summary/` | Query: `date_from`, `date_to` | 200, `booking_count`, `booking_value`, `booked_minutes`, `client_count`, `cancelled_count` |
| GET | `/api/reports/tables/` | Те же | 200, массив: `table_id`, `table__number`, `booking_count`, `booking_value`, `booked_minutes` |
| GET | `/api/reports/days/` | Те же | 200, массив: `day`, `booking_count`, `booking_value`, `booked_minutes` |
| GET | `/api/reports/clients/` | Те же | 200, массив: `user_id`, `user__username`, `booking_count`, `booking_value`, `booked_minutes` |

`booking_count` — число подтверждённых броней, `booking_value` — сумма
их сохранённой стоимости в RUB строкой с двумя знаками после запятой,
`booked_minutes` — суммарная длительность. Считаются и будущие подтверждённые
брони; это стоимость резервирования, а не оплаченная выручка.
Отменённые брони исключены из этих показателей. Сводка дополнительно
показывает число различных клиентов подтверждённых броней (`client_count`)
и количество отменённых броней (`cancelled_count`). Отбор отменённых
также выполняется по началу брони, не по дате отмены.

Групповые отчёты содержат только группы с подтверждёнными бронями,
без пагинации; порядок — номер стола, дата, ID клиента соответственно.
Пустой период даёт нулевую сводку и пустые массивы. Поле `day` — дата YYYY-MM-DD.

Пример сводки для трёх подтверждённых броней и одной отменённой:

```json
{"booking_count": 3, "booking_value": "1202.03", "booked_minutes": 120, "client_count": 2, "cancelled_count": 1}
```

Примеры строк групповых отчётов для тех же данных:

```json
{
  "tables": {"table_id": 1, "table__number": 1, "booking_count": 2, "booking_value": "901.52", "booked_minutes": 90},
  "days": {"day": "2030-01-07", "booking_count": 2, "booking_value": "901.52", "booked_minutes": 90},
  "clients": {"user_id": 2, "user__username": "player", "booking_count": 2, "booking_value": "901.52", "booked_minutes": 90}
}
```

Каждый групповой эндпоинт возвращает отдельный массив таких строк.

## Проверка через curl

После [установки и заполнения учебной БД](setup.md) зарегистрируйте клиента:

```sh
curl -X POST http://127.0.0.1:8000/auth/users/ \
  -H 'Content-Type: application/json' \
  -d '{"username":"player","email":"player@example.com","password":"Cue-table-741!Long"}'
curl -X POST http://127.0.0.1:8000/auth/token/login/ \
  -H 'Content-Type: application/json' \
  -d '{"username":"player","password":"Cue-table-741!Long"}'
```

Пароль приведён только для локального примера. Полученный токен подставьте
в следующий запрос; дату замените будущим свободным интервалом:

```sh
curl -X POST http://127.0.0.1:8000/api/bookings/ \
  -H 'Authorization: Token <полученный_токен>' \
  -H 'Content-Type: application/json' \
  -d '{"table":1,"starts_at":"2030-01-07T12:00:00+03:00","ends_at":"2030-01-07T13:00:00+03:00"}'
curl -X POST http://127.0.0.1:8000/api/bookings/1/cancel/ \
  -H 'Authorization: Token <полученный_токен>'
```

ID стола и брони берите из фактических ответов. Начальные миграции не гарантируют
конкретные значения ID после удаления данных или повторных экспериментов.

Вложенные запросы и отчёты (для защищённых запросов нужен токен администратора):

```sh
curl http://127.0.0.1:8000/api/billiard-types/1/tables/
curl http://127.0.0.1:8000/api/tables/1/clients/ \
  -H 'Authorization: Token <токен_администратора>'
curl 'http://127.0.0.1:8000/api/reports/summary/?date_from=2030-01-07&date_to=2030-01-08' \
  -H 'Authorization: Token <токен_администратора>'
curl 'http://127.0.0.1:8000/api/reports/tables/?date_from=2030-01-07&date_to=2030-01-08' \
  -H 'Authorization: Token <токен_администратора>'
curl 'http://127.0.0.1:8000/api/reports/days/?date_from=2030-01-07&date_to=2030-01-08' \
  -H 'Authorization: Token <токен_администратора>'
curl 'http://127.0.0.1:8000/api/reports/clients/?date_from=2030-01-07&date_to=2030-01-08' \
  -H 'Authorization: Token <токен_администратора>'
```

## Интерактивная документация

После запуска сервера откройте [Swagger UI](http://127.0.0.1:8000/api/docs/).
Схема OpenAPI доступна по `/api/schema/`; локальная проверка:

```bash
python manage.py spectacular --file /tmp/club-openapi.yaml --validate --fail-on-warn
```

1. Выполните POST `/auth/users/` с собственными username, email и password.
2. Выполните POST `/auth/token/login/` с username и password.
3. Скопируйте `auth_token`, нажмите **Authorize**, введите `Token <auth_token>`.
4. Выберите стол через GET `/api/tables/`, дату через GET availability.
5. В POST `/api/bookings/` замените пример на будущий доступный интервал
   в пределах расписания. Отправьте JSON с table, starts_at, ends_at.
6. Для отчётов нужен токен администратора; date_from и date_to обязательны
   и включают обе даты. Клиенту отчёты вернут 403.

Swagger использует локальные ресурсы drf-spectacular-sidecar. Внешний
валидатор выключен (`validatorUrl: null`); схема и токены не отправляются
стороннему сервису. На GitHub Pages размещён статический отчёт, запросы
выполняются только к запущенному Django-серверу. Для локальных ресурсов
runserver используется с DJANGO_DEBUG=true из инструкции установки.
