# API: авторизация и CRUD

Все запросы, кроме регистрации, требуют заголовок `Authorization: Token <ключ>`.
Настройки DRF:

```python
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": ["rest_framework.authentication.TokenAuthentication"],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
}
```

## Авторизация (Djoser)

| Метод и путь | Назначение |
|---|---|
| `POST /auth/users/` | регистрация администратора (анониму доступна) |
| `POST /auth/token/login/` | вход, возвращает токен |
| `POST /auth/token/logout/` | выход, токен уничтожается |
| `GET /auth/users/me/` | данные текущего пользователя |

```json
POST /auth/token/login/
{"username": "reception", "password": "reception12345"}

200 OK
{"auth_token": "c0c7625ead4a86010da3301a40ad6f98c7559bed"}

GET /auth/users/me/  (с Authorization: Token ...)
200 OK
{"email": "", "id": 2, "username": "reception"}
```

Без токена любой запрос к `/api/...` возвращает `401 Unauthorized`:
`{"detail": "Authentication credentials were not provided."}`

## CRUD-эндпоинты

| Ресурс | Маршрут (Router) | Операция администратора |
|---|---|---|
| Номера | `/api/rooms/` | создание/изменение сведений о номерах |
| Клиенты | `/api/clients/` | регистрация и ведение паспортных данных |
| Проживания | `/api/stays/` | поселение = POST, выселение = PATCH `departure_date` |
| Служащие | `/api/employees/` | приём = POST, увольнение = DELETE |
| Расписание | `/api/cleaning-schedule/` | ведение расписания = POST/PUT/PATCH |
| Журнал уборок | `/api/cleaning-logs/` | фиксация уборки = POST |

Каждый ViewSet даёт полный набор: `GET` (список), `POST`, `GET/PUT/PATCH/DELETE /{id}/`.
Дополнительно: `POST /api/stays/{id}/evict/` — выселение (дата выезда = сегодня).

## Вложенные GET

- «один ко многим»: `GET /api/clients/{id}/` — клиент + все проживания
  с вложенными номерами; `GET /api/rooms/{id}/` — номер + проживания;
- «многие ко многим» через ассоциативные таблицы: `GET /api/rooms/{id}/`
  возвращает также поле `clients` (все клиенты номера через STAY);
  `GET /api/employees/{id}/` — расписание и журнал уборок с вложенными
  номерами (связь служащий–номера через CLEANING_LOG).

```json
GET /api/rooms/1/
{"id": 1, "room_number": "101", "capacity": 1, "floor": 1, "price_per_night": "2500.00",
 "stays": [{"id": 1,
            "client": {"id": 1, "last_name": "Иванов", "first_name": "Игорь", ...},
            "settlement_date": "2026-11-19", "departure_date": null}],
 "clients": [{"id": 1, "last_name": "Иванов", ...}]}
```

Списки (`GET /api/rooms/`) отдают плоский сериализатор (связи — id);
детальные (`GET /api/rooms/{id}/`) — вложенный (`get_serializer_class`).

## Валидация поселения

```json
POST /api/stays/  — попытка поселить второго клиента в занятый одноместный номер
400 Bad Request
{"room": ["В номере 101 нет свободных мест: проживает 1 из 1."]}

PATCH /api/stays/11/  — выезд раньше заезда
400 Bad Request
{"departure_date": ["Дата выезда не может быть раньше даты поселения."]}
```

Проверка вместимости реализована в `StaySerializer.validate()` (правило
«не более `capacity` проживающих» — логика приложения); правило дат
продублировано CHECK-ограничением в PostgreSQL.
