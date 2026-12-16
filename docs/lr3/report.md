# Лабораторная работа №3. Django REST Framework

**Вариант 1 — «Администратор гостиницы».** Серверная часть на Django, Django REST Framework и Djoser, база данных — PostgreSQL.

## Модель данных

Схема взята из согласованного документа, с одним изменением: в одном заселении может участвовать несколько клиентов. Поэтому `guest_id` убран из `stay`, а связь «заселение — клиент» вынесена в отдельную таблицу `stay_guest` (M:N).

```mermaid
erDiagram
    room_type ||--o{ room : "определяет"
    floor ||--o{ room : "включает"
    room ||--o{ stay : "занимается"
    stay ||--|{ stay_guest : "состоит из"
    guest ||--o{ stay_guest : "проживает"
    employee ||--o{ cleaning_schedule : "убирает"
    floor ||--o{ cleaning_schedule : "убирается по"
```

| Таблица | Назначение | Основные поля |
|---|---|---|
| `room_type` | тип номера | `name`, `places` (1–3), `price_per_day` |
| `floor` | этаж | `number` |
| `room` | номер | `room_type`, `floor`, `room_number`, `phone` |
| `guest` | клиент | `passport`, ФИО, `city` |
| `stay` | заселение | `room`, `check_in`, `check_out` (пусто — ещё проживают) |
| `stay_guest` | клиенты в заселении | `stay`, `guest` |
| `employee` | служащий | ФИО, `hired_at`, `fired_at`, `is_active` |
| `cleaning_schedule` | расписание уборки | `employee`, `floor`, `weekday` (1–7) |

Что ограничено на уровне базы:

- `UNIQUE (employee, weekday)` в `cleaning_schedule` — в один день служащий убирает один этаж;
- `UNIQUE (stay, guest)` в `stay_guest` — клиент не может быть в одном заселении дважды;
- `CHECK (check_out >= check_in)` в `stay`;
- внешние ключи на `room_type`, `floor`, `room`, `guest` — `PROTECT`, поэтому удалить номер или клиента с историей проживаний нельзя (API отвечает `409`). Расписание удаляется вместе со служащим (`CASCADE`).

Связи в Django (`related_name`): `Floor.rooms`, `RoomType.rooms`, `Room.stays`, `Guest.stays` (M2M через `StayGuest`), `Employee.schedule`, `Floor.cleaning_schedule`.

## Проверки при заселении

Их делает `StaySerializer.validate()`:

1. клиентов не больше, чем мест в номере (`room_type.places`);
2. номер не занят в этот период;
3. ни один из клиентов в этот период не живёт в другом номере.

Периоды считаются пересекающимися, если одно заселение началось раньше конца другого и закончилось позже его начала, так что заехать в день выезда предыдущих жильцов можно.

```python
def overlapping():
    qs = Stay.objects.all()
    if inst:
        qs = qs.exclude(pk=inst.pk)
    qs = qs.filter(Q(check_out__isnull=True) | Q(check_out__gt=check_in))
    if check_out:
        qs = qs.filter(check_in__lt=check_out)
    return qs
```

## Авторизация (Djoser)

Используется токен-авторизация. Все эндпоинты `/api/` требуют заголовок `Authorization: Token <токен>`.

| Метод | URL | Что делает |
|---|---|---|
| POST | `/auth/users/` | регистрация (`username`, `password`) |
| POST | `/auth/token/login/` | получить токен |
| POST | `/auth/token/logout/` | удалить токен |
| GET | `/auth/users/me/` | данные текущего пользователя |

## Эндпоинты

CRUD (`GET` список, `POST`, `GET/PUT/PATCH/DELETE` по `{id}`) есть у: `/api/room-types/`, `/api/floors/`, `/api/rooms/`, `/api/guests/`, `/api/stays/`, `/api/employees/`, `/api/cleaning-schedule/`. У номеров, клиентов и служащих работают `?search=`.

### Операции администратора

| Операция | Запрос |
|---|---|
| Поселить клиентов | `POST /api/stays/` — `{"room": 1, "guests": [1, 2], "check_in": "2026-12-01"}` |
| Выселить | `POST /api/stays/{id}/check-out/` — необязательно `{"check_out": "2026-12-05"}`, по умолчанию сегодня |
| Принять служащего | `POST /api/employees/` |
| Уволить | `POST /api/employees/{id}/fire/` — ставит `fired_at` и `is_active = false` |
| Изменить расписание | `POST/PATCH/DELETE /api/cleaning-schedule/` |

### Вложенные GET-запросы

| URL | Связь | Что возвращает |
|---|---|---|
| `/api/floors/{id}/rooms/` | 1:N | номера этажа, внутри тип и этаж |
| `/api/rooms/{id}/stays/` | 1:N | проживания в номере, внутри клиенты |
| `/api/guests/{id}/stays/` | M:N | проживания клиента, внутри номер и все его соседи по заселению |
| `/api/employees/{id}/schedule/` | 1:N | расписание уборки, внутри этаж и название дня |
| `/api/rooms/free/` | — | свободные номера и их количество |

### Аналитика

| Запрос из задания | Эндпоинт |
|---|---|
| Клиенты, жившие в номере в период | `GET /api/rooms/{id}/guests/?date_from=2026-01-01&date_to=2026-03-31` |
| Сколько клиентов из города | `GET /api/analytics/guests-by-city/?city=Москва` (без `city` — по всем городам) |
| Кто убирал номер клиента в день недели | `GET /api/analytics/cleaners/?guest=1&weekday=3` |
| Сколько свободных номеров | `GET /api/rooms/free/` |
| Клиенты, жившие в те же дни, что заданный | `GET /api/analytics/cohabitants/?guest=1&date_from=...&date_to=...` |
| Отчёт за квартал | `GET /api/reports/quarterly/?quarter=1&year=2026` |

В отчёте за квартал по каждому номеру считаются клиенты, ночи и доход (ночи × цена в сутки; у ещё не выселенных ночи считаются до сегодняшнего дня), плюс число номеров на каждом этаже и итоговые суммы по гостинице. Год по умолчанию — текущий.

Фильтр по периоду вынесен в одну функцию, чтобы условия на `check_in` и `check_out` всегда относились к одному и тому же заселению:

```python
def period_q(start, end, prefix=""):
    q = Q()
    if end:
        q &= Q(**{f"{prefix}check_in__lte": end})
    if start:
        q &= Q(**{f"{prefix}check_out__isnull": True}) | Q(**{f"{prefix}check_out__gte": start})
    return q
```

## Запуск

```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # и задать параметры PostgreSQL
createdb hotel_db
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Тесты: `python manage.py test` (при `USE_SQLITE=1` работают без PostgreSQL).
