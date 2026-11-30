# Лабораторная работа №3. Реализация серверной части приложения средствами Django и Django REST Framework

**Студент:** Макогон Никита Игоревич  
**Группа:** К3339  
**Вариант:** 1 — «Администратор гостиницы»

---

## Цель работы

Овладеть практическими навыками проектирования реляционных моделей данных в Django ORM, реализации REST API средствами Django REST Framework (DRF), подключения токен-авторизации через Djoser, работы с СУБД PostgreSQL и документирования API в MkDocs.

**Используемый стек:** Python, Django, Django REST Framework, Djoser, PostgreSQL (Docker), MkDocs.

---

## 1. Практическая работа 3.1 (Django ORM: запросы, фильтрация, агрегация)

На базе учебного проекта `django_project_makogon` (`project_first_app`) доработаны модели: добавлена связь `ManyToManyField` (`CarOwner.cars` через промежуточную таблицу `Ownership`) и заданы параметры `related_name` (`ownerships`, `licenses`, `owners`) для обратных запросов.

### Выполненные задачи (`practice_3_1.py`)

1. **Создание объектов:** созданы 7 автовладельцев (`CarOwner`, наследуемый от `AbstractUser`), 6 автомобилей (`Car`), 7 водительских удостоверений (`DriverLicense`) и 12 записей владения (`Ownership`), включая привязку через M2M-метод `.add(..., through_defaults=...)`.
2. **Фильтрация с `related_name`:**
   - Машины марки `Toyota`: `Car.objects.filter(brand="Toyota")` → 3 автомобиля.
   - Водители с именем `Олег`: `CarOwner.objects.filter(first_name="Олег")` → 2 владельца.
   - Удостоверение случайного владельца по его `id`: `DriverLicense.objects.get(owner_id=random_owner_id)`.
   - Владельцы красных машин: `CarOwner.objects.filter(ownerships__car__color="Красный").distinct()` → 3 владельца.
   - Владельцы с годом начала владения от 2010: `CarOwner.objects.filter(ownerships__start_date__year__gte=2010).distinct()` → 5 владельцев.
3. **Агрегация, аннотация и сортировка:**
   - Самое раннее ВУ: `DriverLicense.objects.aggregate(oldest_issue_date=Min("issue_date"))` → `2003-05-17`.
   - Самая поздняя дата владения `Camry`: `Ownership.objects.filter(car__model_name="Camry").aggregate(latest_start_date=Max("start_date"))` → `2023-11-03`.
   - Количество машин у каждого водителя: `CarOwner.objects.annotate(cars_count=Count("cars", distinct=True))`.
   - Количество машин каждой марки: `Car.objects.values("brand").annotate(count=Count("id")).order_by("-count")` (`Toyota`: 3, `Mazda`: 1, `BMW`: 1, `Audi`: 1).
   - Сортировка владельцев по дате выдачи ВУ: `CarOwner.objects.order_by("licenses__issue_date").distinct()`.

---

## 2. Практическая работа 3.2 (Django REST Framework)

В отдельном проекте `warriors_project` (`warriors_app`) реализованы модели `Warrior`, `Profession`, `Skill`, `SkillOfWarrior` и эндпоинты на базе `APIView` и `Generic`-классов:

| Метод | URL | Назначение |
| :--- | :--- | :--- |
| `GET` | `/war/skills/` | Просмотр всех скилов (`APIView`) |
| `POST` | `/war/skills/create/` | Добавление нового скила (`APIView`) |
| `POST` | `/war/profession/create/` | Добавление профессии (`APIView`) |
| `GET` | `/war/warriors/professions/` | Список всех воинов с вложенной профессией (`ListAPIView`) |
| `GET` | `/war/warriors/skills/` | Список всех воинов с вложенными скилами (`ListAPIView`) |
| `GET` | `/war/warriors/<id>/` | Полная информация о воине: профессия и скилы (`RetrieveAPIView`) |
| `PUT` / `PATCH` | `/war/warriors/<id>/update/` | Редактирование воина (`RetrieveUpdateAPIView`) |
| `DELETE` | `/war/warriors/<id>/delete/` | Удаление воина по `id` (`RetrieveDestroyAPIView`) |

---

## 3. Основная часть ЛР3 — «Администратор гостиницы» (`hotel_project`)

### 3.1. Модель базы данных (PostgreSQL)

Схема базы данных нормализована до 3НФ и включает 7 предметных таблиц и стандартную таблицу `auth_user` для учётных записей администраторов (Djoser).

| Таблица (Модель Django) | Назначение | Основные поля и связи |
| :--- | :--- | :--- |
| `room_type` (`RoomType`) | Справочник типов номеров | `id`, `name` (unique), `capacity` (1–3), `price_per_day` |
| `floor` (`Floor`) | Этажи гостиницы | `id`, `number` (unique) |
| `room` (`Room`) | Номерной фонд | `id`, `room_number` (unique), `phone` (unique), `floor` (FK), `room_type` (FK) |
| `client` (`Client`) | Проживающие клиенты | `id`, `passport_number` (unique), ФИО, `city`; M2M `rooms` через `Stay` |
| `stay` (`Stay`) | История заселений и проживаний | `id`, `client` (FK), `room` (FK), `check_in_date`, `check_out_date`, `price_per_day` |
| `staff` (`Staff`) | Служащие гостиницы | `id`, ФИО, `hire_date`, `dismissal_date`, `is_active`; M2M `floors` через `CleaningSchedule` |
| `cleaning_schedule` (`CleaningSchedule`) | График уборки по дням недели | `id`, `staff` (FK), `floor` (FK), `day_of_week` (1–7) |
| `auth_user` (`User`) | Администраторы системы | Стандартная модель Django для регистрации и токен-авторизации |

#### ER-диаграмма

```mermaid
erDiagram
    ROOM_TYPE ||--o{ ROOM : "1:N"
    FLOOR ||--o{ ROOM : "1:N"
    CLIENT ||--o{ STAY : "1:N"
    ROOM ||--o{ STAY : "1:N"
    STAFF ||--o{ CLEANING_SCHEDULE : "1:N"
    FLOOR ||--o{ CLEANING_SCHEDULE : "1:N"
```

#### Ограничения целостности и бизнес-правила

- **Вместимость номера:** при активном заселении (`check_out_date IS NULL`) проверяется, что число проживающих в номере не превышает `room.room_type.capacity`.
- **Интервалы проживания:** ограничение `CheckConstraint` гарантирует `check_out_date >= check_in_date`. Сериализатор `StaySerializer` запрещает пересекающиеся проживания одного клиента.
- **Фиксация тарифа:** стоимость суток автоматически копируется из `RoomType` в `Stay` при заселении, чтобы изменение цен не искажало прошлые квартальные отчёты.
- **График уборки:** составные уникальные ограничения `(staff_id, day_of_week)` и `(floor_id, day_of_week)` гарантируют, что в один день недели служащий убирает не более одного этажа, а за этажом закреплён один ответственный сотрудник.
- **Увольнение служащего:** выполняется мягкое увольнение (`is_active = False`, фиксируется `dismissal_date`), а актуальные смены сотрудника удаляются из `cleaning_schedule`.

---

### 3.2. Ключевые блоки кода

#### Подключение PostgreSQL, DRF и Djoser (`hotel_project/settings.py`)

```python
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": "hotel_db",
        "USER": "hotel_user",
        "PASSWORD": "hotel_pass",
        "HOST": "127.0.0.1",
        "PORT": "5433",
    }
}

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework.authentication.TokenAuthentication",
        "rest_framework.authentication.SessionAuthentication",
    ),
    "DEFAULT_PERMISSION_CLASSES": (
        "rest_framework.permissions.IsAuthenticated",
    ),
}
```

#### Вложенные сериализаторы для связей 1:N и M2M (`hotel/serializers.py`)

```python
# 1:N — этаж с вложенным списком номеров
class FloorWithRoomsSerializer(serializers.ModelSerializer):
    rooms = RoomSerializer(many=True, read_only=True)

    class Meta:
        model = Floor
        fields = ["id", "number", "rooms"]


# M2M — служащий с вложенным графиком уборки и этажами
class StaffWithScheduleSerializer(serializers.ModelSerializer):
    cleaning_schedules = CleaningScheduleNestedSerializer(many=True, read_only=True)

    class Meta:
        model = Staff
        fields = [
            "id", "last_name", "first_name", "patronymic",
            "hire_date", "dismissal_date", "is_active", "cleaning_schedules",
        ]
```

---

### 3.3. Описание эндпоинтов API

Все эндпоинты `/api/...` защищены правами `IsAuthenticated` и требуют заголовок `Authorization: Token <token>` (либо активную сессию).

#### Аутентификация (Djoser)

| Метод | URL | Описание |
| :--- | :--- | :--- |
| `POST` | `/auth/users/` | Регистрация нового администратора (`username`, `password`) |
| `POST` | `/auth/token/login/` | Авторизация и получение токена (`auth_token`) |
| `POST` | `/auth/token/logout/` | Отзыв текущего токена |
| `GET` | `/auth/users/me/` | Получение данных о текущем авторизованном пользователе |

#### CRUD-операции и действия администратора

| Метод | URL | Описание |
| :--- | :--- | :--- |
| `GET`, `POST`, `PUT`, `PATCH`, `DELETE` | `/api/room-types/` (и `/<id>/`) | CRUD для типов номеров |
| `GET`, `POST`, `PUT`, `PATCH`, `DELETE` | `/api/floors/` (и `/<id>/`) | CRUD для этажей |
| `GET`, `POST`, `PUT`, `PATCH`, `DELETE` | `/api/rooms/` (и `/<id>/`) | CRUD для номеров |
| `GET`, `POST`, `PUT`, `PATCH`, `DELETE` | `/api/clients/` (и `/<id>/`) | CRUD для клиентов |
| `GET`, `POST`, `PUT`, `PATCH`, `DELETE` | `/api/stays/` (и `/<id>/`) | CRUD для проживаний (поселение клиента) |
| `POST` | `/api/stays/<id>/check-out/` | Выселение клиента (фиксация `check_out_date`) |
| `GET`, `POST`, `PUT`, `PATCH`, `DELETE` | `/api/staff/` (и `/<id>/`) | CRUD для служащих (приём на работу) |
| `POST` | `/api/staff/<id>/dismiss/` | Увольнение служащего и очистка его графика уборки |
| `GET`, `POST`, `PUT`, `PATCH`, `DELETE` | `/api/schedules/` (и `/<id>/`) | Изменение расписания работы служащих |

#### Вложенные GET-запросы (1:N и M2M)

| Связь | Метод | URL | Описание |
| :--- | :--- | :--- | :--- |
| `1:N` | `GET` | `/api/floors/with-rooms/` | Список этажей с вложенными номерами |
| `1:N` | `GET` | `/api/room-types/with-rooms/` | Типы номеров с вложенными номерами |
| `M2M` | `GET` | `/api/clients/with-stays/` | Клиенты с историей проживаний и номерами |
| `M2M` | `GET` | `/api/staff/with-schedule/` | Служащие с графиком уборки и этажами |

#### Аналитические запросы и квартальный отчёт

| № | Метод | URL и query-параметры | Описание |
| :--- | :--- | :--- | :--- |
| 1 | `GET` | `/api/analytics/room-clients/?room_number=101&start_date=2026-10-01&end_date=2026-10-31` | Клиенты, проживавшие в заданном номере в заданный период |
| 2 | `GET` | `/api/analytics/clients-by-city/?city=Москва` | Количество и список клиентов из заданного города |
| 3 | `GET` | `/api/analytics/client-cleaner/?client_id=4&day_of_week=1` | Служащий, убирающий номер указанного клиента в заданный день недели |
| 4 | `GET` | `/api/analytics/free-rooms/` | Количество и список свободных номеров в гостинице |
| 5 | `GET` | `/api/analytics/same-period-clients/?client_id=1&start_date=2026-10-01&end_date=2026-10-31` | Клиенты (с указанием города), проживавшие в те же дни, что и заданный клиент |
| 6 | `GET` | `/api/analytics/quarterly-report/?quarter=4` (опц. `&year=2026`) | Квартальный отчёт: число клиентов и доход по каждому номеру, количество номеров на этаже, суммарный доход гостиницы |

---

## Вывод

В ходе лабораторной работы №3 были выполнены практические задания 3.1 и 3.2, а также спроектирована и реализована серверная часть информационной системы «Администратор гостиницы» на Django, Django REST Framework, Djoser и PostgreSQL. Реализованы все CRUD-операции, вложенные представления для связей `1:N` и `M2M`, бизнес-валидация, токен-авторизация, 5 аналитических запросов и автоматический квартальный отчёт.