# Модель данных

Схема БД — 7 таблиц по согласованной инфологической модели (IDEF1X).
Учётная запись администратора реализована стандартной моделью
`django.contrib.auth.User` (таблица `auth_user`: логин + хэш пароля) —
Djoser работает с ней из коробки; остальные 6 таблиц — модели приложения
`hotel`.

## Сущности

| Таблица | Модель | Поля (кратко) |
|---|---|---|
| ROOM | `Room` | `room_number` (unique), `capacity` (1/2/3), `floor`, `phone_number`, `price_per_night` |
| CLIENT | `Client` | `passport_number` (unique), `last_name`, `first_name`, `middle_name` (NULL), `city` |
| STAY | `Stay` | FK client, FK room, `settlement_date`, `departure_date` (NULL = проживает) |
| EMPLOYEE | `Employee` | `last_name`, `first_name`, `middle_name` |
| CLEANING_SCHEDULE | `CleaningSchedule` | FK employee, `weekday` (1–7), `floor` |
| CLEANING_LOG | `CleaningLog` | FK room, FK employee, `cleaning_date`, `result` (done/attention/issue) |

## Связи

| Связь | Тип | `on_delete` | Обоснование |
|---|---|---|---|
| CLIENT → STAY | FK (обязательная) | `PROTECT` | история проживания нельзя потерять |
| ROOM → STAY | FK (обязательная) | `PROTECT` | то же |
| EMPLOYEE → CLEANING_SCHEDULE | идентифицирующая, зависимая сущность | `CASCADE` | без служащего запись расписания бессмысленна |
| ROOM → CLEANING_LOG | FK (обязательная) | `PROTECT` | журнал — факты истории |
| EMPLOYEE → CLEANING_LOG | FK (обязательная) | `PROTECT` | то же |

Обратные связи заданы через `related_name`: `client.stays`, `room.stays`,
`room.cleaning_logs`, `employee.cleaning_schedule`, `employee.cleaning_logs` —
на них построены вложенные GET и информационные запросы.

## Бизнес-правила и их реализация

| Правило | Где реализовано |
|---|---|
| `room_number`, `passport_number` уникальны | `unique=True` (UNIQUE в БД) |
| вместительность только 1/2/3 | `IntegerChoices` + `CheckConstraint` в БД |
| цена неотрицательная | `CheckConstraint price_per_night >= 0` в БД |
| выезд не раньше заезда; NULL = проживает | `CheckConstraint` в БД + `validate()` сериализатора |
| в номере не больше `capacity` проживающих | `validate()` сериализатора Stay (логика приложения) |
| `(employee, weekday)` уникальна в расписании | `UniqueConstraint` — аналог составного ключа (Django не поддерживает композитные PK) |
| результат уборки из перечисленного множества | `TextChoices` + `CheckConstraint` в БД |


Итоговая схема в PostgreSQL (проверено `\d hotel_stay`): FK на
`hotel_client` и `hotel_room`, CHECK `departure_date IS NULL OR
departure_date >= settlement_date`. Служебные таблицы Django
(`auth_user`, `django_migrations` и др.) созданы миграциями автоматически.
