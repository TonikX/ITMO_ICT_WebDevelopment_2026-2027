# Справочник API

Локальный адрес сервера — `http://127.0.0.1:8001`. Для тела запроса используется `Content-Type: application/json`. После входа клиент передаёт заголовок `Authorization: Token <токен>`. Параметр `id` в пути означает первичный ключ объекта.

## Учётная запись

| Метод | Путь | Вход и результат |
| --- | --- | --- |
| POST | `/auth/users/` | username, email, password. Регистрация обычного пользователя, 201. |
| POST | `/auth/token/login/` | username, password. Ответ содержит auth_token. |
| GET, PATCH | `/auth/users/me/` | Чтение профиля, изменение first_name, last_name и email. is_staff доступен только для чтения. |
| POST | `/auth/token/logout/` | Отзыв токена, 204. |

## Ресурсы

Запрос `GET /api/rooms/?page=1` возвращает count, next, previous и массив results. Страница содержит до 50 записей. Аналогичный формат у остальных списков, зарегистрированных в роутере. GET одного объекта выполняется по пути коллекции с добавлением `{id}/`. POST создаёт запись в коллекции. PUT заменяет данные, PATCH обновляет часть полей, DELETE удаляет запись по идентификатору.

| Коллекция | Методы коллекции / объекта | Особенности |
| --- | --- | --- |
| `/api/floors/` | GET, POST / GET | number. Детальный GET возвращает вложенный список rooms (1:N). |
| `/api/rooms/` | GET, POST / GET, PUT, PATCH, DELETE | number, floor, kind (1–3), phone, daily_rate. Поиск по номеру и телефону через search. |
| `/api/guests/` | GET, POST / GET, PUT, PATCH, DELETE | first_name, last_name, patronymic, city, passport_number. Поиск через search. Детальный GET содержит уникальные rooms через Stay (M:N). |
| `/api/employees/` | GET, POST / GET, PUT, PATCH, DELETE | first_name, last_name, patronymic, active. DELETE отмечает увольнение. |
| `/api/shifts/` | GET, POST / GET, PUT, PATCH, DELETE | employee — ID сотрудника, weekday — от 1 до 7 с понедельника, floor — номер этажа. |
| `/api/stays/` | GET, POST / GET | guest, room — ID, check_in — дата. Для открытых проживаний добавляется `?active=1`. |
| `/api/stays/{id}/checkout/` | POST | check_out — дата выезда. По умолчанию используется сегодня. |

Читать этажи, номера и доступность может любой вошедший пользователь. Остальные операции доступны персоналу с `is_staff=True`. Ссылки на этаж в JSON передаются через его номер, в базе хранится первичный ключ. Удаление номера или гостя с историей запрещено.

## Пример заселения

```http
POST /api/stays/ HTTP/1.1
Authorization: Token <токен>
Content-Type: application/json

{"guest": 2, "room": 4, "check_in": "2026-12-20"}
```

Пример ответа HTTP 201 для свободного номера при отсутствии пересечений у гостя.

```json
{
  "id": 10, "guest": 2, "guest_name": "Ким Илья",
  "room": 4, "room_number": "201", "check_in": "2026-12-20",
  "check_out": null, "daily_rate": "3200.00"
}
```

Повторное заселение в этот номер вернёт HTTP 400 с пояснением в поле `room`. Для выезда отправляется `POST /api/stays/10/checkout/` с телом `{"check_out":"2026-12-22"}`. Идентификаторы в примере условные.

## Поиск и аналитика

Даты записываются в формате ГГГГ-ММ-ДД. Период включает start и исключает end. Поиск по истории использует внутренние ID гостя и номера.

| GET | Что возвращается |
| --- | --- |
| `/api/availability/` | Текущая дата, число свободных номеров и список rooms. |
| `/api/search/room-visits/?room=1&start=2026-01-01&end=2027-01-01` | Проживания в комнате с ID 1 за указанный период. |
| `/api/search/city/?city=Казань` | Число уникальных гостей из города, у которых было проживание. |
| `/api/search/cleaners/?guest=1&weekday=3` | Действующие сотрудники по графику на этаже текущего номера гостя. История изменений графика не ведётся. |
| `/api/search/co-guests/?guest=1&start=2026-01-01&end=2027-01-01` | ФИО и города других гостей, у которых совпала хотя бы одна ночь. |
| `/api/reports/quarterly/?quarter=4` | За квартал текущего года возвращаются rooms с guest_count и revenue, rooms_per_floor и total_revenue. |

## Ошибки

Сервер отвечает 400 при неверных данных, 401 при отсутствии или отзыве токена, 403 при недостатке прав, 404 при неизвестном объекте. Успешный GET или PATCH возвращает 200, создание — 201, удаление — 204 без тела.

??? info "Реализация запросов и расчёта выручки"

    ```python
    --8<-- "reception/views.py"
    ```

??? info "Сериализаторы и валидация полей"

    ```python
    --8<-- "reception/serializers.py"
    ```
