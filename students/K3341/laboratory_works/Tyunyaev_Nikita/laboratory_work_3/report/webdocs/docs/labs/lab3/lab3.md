# Лабораторная работа №3: Реализация серверной части приложения средствами Django и Django REST Framework

**Студент:** Тюняев Никита  
**Группа:** K3341  
**Номер в журнале:** 34  
**Вариант:** 14 — «Аэропорт»  

---

## 1. Цель работы и стек технологий

**Цель:** овладеть практическими навыками проектирования и реализации RESTful API средствами Django REST Framework (DRF), освоить сериализацию вложенных связей (1:N и M2M), агрегацию и аннотацию в Django ORM, токен-аутентификацию через Djoser и документирование API.

### Используемые технологии
- **Язык и пакетный менеджер:** Python 3.11, `uv` (`pyproject.toml`, `uv.lock`)
- **Веб-фреймворк и API:** Django 4.2, Django REST Framework 3.15
- **Аутентификация:** Djoser + `rest_framework.authtoken` (Token Auth)
- **Документация API:** OpenAPI 3.0 (`drf-spectacular`: Swagger UI / ReDoc) и MkDocs Material
- **Фильтрация и CORS:** `django-filter`, `django-cors-headers`
- **СУБД и контейнеризация:** PostgreSQL 16 (через `docker-compose.yaml`) + SQLite fallback для локальных тестов

---

## 2. Предметная область (Вариант 14 — «Аэропорт»)

Программная система предназначена для администрации аэропорта компании-авиаперевозчика и обеспечивает учёт:
- **Авиакомпаний (`Airline`)** — компании-владельца аэропорта (`is_owner=True`) и сторонних перевозчиков.
- **Типов самолётов (`AircraftType`)** — марок с характеристиками (число мест, крейсерская скорость, дальность) и связью многие-ко-многим (`M2M`) с маршрутами.
- **Конкретных самолётов (`Aircraft`)** — бортовых номеров, состояния (`in_service`, `repair`, `decommissioned`), вместимости, скорости и принадлежности авиакомпании.
- **Сотрудников (`Employee`)** — ФИО, возраст, образование, стаж, паспортные данные, должность, статус в штате с операциями приёма на работу (`/hire/`) и увольнения (`/fire/`).
- **Маршрутов (`Route`)** — код, пункты вылета и назначения, расстояние, допустимые типы самолётов (`M2M`).
- **Экипажей (`Crew`, `CrewMember`)** — состав из командира корабля, второго пилота, штурмана и стюардов/стюардесс (`M2M through`), обслуживающих различные рейсы на разных самолётах.
- **Рейсов (`Flight`)** — номер рейса, маршрут, самолёт, экипаж, время вылета и прилёта, количество проданных билетов.
- **Транзитных посадок (`TransitStop`)** — пункты посадки, время прибытия и отправления (`1:N` к `Flight`).
- **Допуска экипажа к рейсу (`CrewAdmission`)** — фиксация предполётного допуска и медосмотра каждого члена экипажа (`M2M through`).

---

## 3. Архитектура и ER-диаграмма базы данных

```mermaid
erDiagram
    Airline ||--o{ Aircraft : owns
    Airline ||--o{ Employee : employs
    Airline ||--o{ Crew : forms
    AircraftType ||--o{ Aircraft : defines
    AircraftType }o--o{ Route : "allowed_aircraft_types (M2M)"
    Route ||--o{ Flight : schedules
    Aircraft ||--o{ Flight : operates
    Crew ||--o{ Flight : serves
    Employee }o--o{ Crew : "CrewMember (M2M)"
    Flight ||--o{ TransitStop : "has (1:N)"
    Flight }o--o{ Employee : "CrewAdmission (M2M)"

    Airline {
        int id PK
        string name
        string iata_code
        boolean is_owner
        string country
    }

    AircraftType {
        int id PK
        string name
        string manufacturer
        int seats_count
        int cruise_speed_kmh
        int max_range_km
    }

    Aircraft {
        int id PK
        string tail_number
        int aircraft_type_id FK
        int airline_id FK
        int seats_count
        int flight_speed_kmh
        string status "in_service | repair | decommissioned"
    }

    Employee {
        int id PK
        string full_name
        int age
        string education
        int experience_years
        string passport_data
        string position
        int airline_id FK
        boolean is_employed
        date hired_at
        date fired_at
    }

    Route {
        int id PK
        string code
        string departure_city
        string destination_city
        int distance_km
    }

    Crew {
        int id PK
        string name
        int airline_id FK
        date formed_at
    }

    Flight {
        int id PK
        string flight_number
        int route_id FK
        int aircraft_id FK
        int crew_id FK
        datetime departure_datetime
        datetime arrival_datetime
        int tickets_sold
    }

    TransitStop {
        int id PK
        int flight_id FK
        int stop_order
        string city
        datetime arrival_datetime
        datetime departure_datetime
    }

    CrewAdmission {
        int id PK
        int flight_id FK
        int employee_id FK
        boolean is_admitted
        boolean medical_check_passed
        datetime checked_at
    }
```

### Ключевые фрагменты кода моделей (`airport_app/models.py`)

Для всех связей заданы осмысленные параметры `related_name`, что упрощает обратные запросы, вложенную сериализацию и аналитику:

```python
class Route(models.Model):
    code = models.CharField(max_length=20, unique=True, verbose_name="Код маршрута")
    departure_city = models.CharField(max_length=120, verbose_name="Пункт вылета")
    destination_city = models.CharField(max_length=120, verbose_name="Пункт назначения")
    distance_km = models.PositiveIntegerField(validators=[MinValueValidator(10)])
    allowed_aircraft_types = models.ManyToManyField(
        AircraftType,
        related_name="routes",
        verbose_name="Допустимые типы самолётов",
    )


class Flight(models.Model):
    flight_number = models.CharField(max_length=20, verbose_name="Номер рейса")
    route = models.ForeignKey(Route, on_delete=models.PROTECT, related_name="flights")
    aircraft = models.ForeignKey(Aircraft, on_delete=models.PROTECT, related_name="flights")
    crew = models.ForeignKey(Crew, on_delete=models.PROTECT, related_name="flights")
    departure_datetime = models.DateTimeField()
    arrival_datetime = models.DateTimeField()
    tickets_sold = models.PositiveIntegerField(default=0)
    admitted_members = models.ManyToManyField(
        Employee,
        through="CrewAdmission",
        related_name="admitted_flights",
    )

    @property
    def total_seats(self):
        return self.aircraft.seats_count or self.aircraft.aircraft_type.seats_count

    @property
    def available_seats(self):
        return max(0, self.total_seats - self.tickets_sold)

    @property
    def occupancy_percent(self):
        total = self.total_seats
        return round((self.tickets_sold / total) * 100, 2) if total else 0.0
```

---

## 4. Аутентификация и авторизация (Djoser + TokenAuth)

Подключена библиотека `djoser` и расширенная модель пользователя `User(AbstractUser)` с полями `role`, `phone`, `department`.

| Метод | Эндпоинт | Назначение |
|---|---|---|
| `POST` | `/auth/users/` | Регистрация нового пользователя |
| `POST` | `/auth/token/login/` | Получение токена авторизации (`auth_token`) |
| `POST` | `/auth/token/logout/` | Удаление текущего токена (выход) |
| `GET` / `PATCH` | `/auth/users/me/` | Просмотр и редактирование профиля текущего пользователя |

Для защищённых операций (`POST`, `PUT`, `PATCH`, `DELETE`) требуется заголовок:
```http
Authorization: Token <ваш_токен>
```

---

## 5. Карта эндпоинтов API

### 5.1 Базовые CRUD-эндпоинты (`DefaultRouter`)

| Ресурс | Эндпоинт | Поддерживаемые методы | Примечания |
|---|---|---|---|
| Авиакомпании | `/api/airlines/` | `GET`, `POST`, `PUT`, `PATCH`, `DELETE` | Фильтры: `is_owner`, `country` |
| Типы самолётов | `/api/aircraft-types/` | `GET`, `POST`, `PUT`, `PATCH`, `DELETE` | Поиск по марке и производителю |
| Самолёты | `/api/aircrafts/` | `GET`, `POST`, `PUT`, `PATCH`, `DELETE` | Фильтры: `status`, `airline`, `aircraft_type` |
| Сотрудники | `/api/employees/` | `GET`, `POST`, `PUT`, `PATCH`, `DELETE` | Плюс actions `/fire/` и `/hire/` |
| Маршруты | `/api/routes/` | `GET`, `POST`, `PUT`, `PATCH`, `DELETE` | Поиск по коду и городам |
| Экипажи | `/api/crews/` | `GET`, `POST`, `PUT`, `PATCH`, `DELETE` | Фильтр по авиакомпании |
| Члены экипажей | `/api/crew-members/` | `GET`, `POST`, `PUT`, `PATCH`, `DELETE` | Назначение ролей в экипаже |
| Рейсы | `/api/flights/` | `GET`, `POST`, `PUT`, `PATCH`, `DELETE` | Валидация вместимости и дат |
| Транзитные посадки | `/api/transit-stops/` | `GET`, `POST`, `PUT`, `PATCH`, `DELETE` | Связь `1:N` с рейсом |
| Допуски к рейсам | `/api/crew-admissions/` | `GET`, `POST`, `PUT`, `PATCH`, `DELETE` | Связь `M2M` рейс $\leftrightarrow$ сотрудник |

### 5.2 Вложенные GET-запросы (1:N и M2M)

| Тип связи | Метод и URL | Что возвращает |
|---|---|---|
| **1:N** | `GET /api/airlines/nested/` | Авиакомпании с вложенными списками самолётов (`aircrafts`) и сотрудников (`employees`) |
| **1:N + M2M** | `GET /api/flights/nested/` | Рейсы со вложенными `transit_stops` (1:N), маршрутом, бортом, экипажем и допусками (`crew_admissions`) |
| **1:N + M2M** | `GET /api/flights/<id>/nested/` | Полная детализация конкретного рейса по ID |
| **M2M** | `GET /api/routes/nested/` | Маршруты со вложенным списком допустимых типов самолётов (`allowed_aircraft_types`) |
| **M2M** | `GET /api/crews/nested/` | Экипажи со вложенным составом участников и их должностями (`crew_memberships`) |

### 5.3 Аналитические запросы и отчёт (Вариант 14)

| № | Назначение | Эндпоинт |
|---|---|---|
| 1 | Самая частая марка самолёта на маршруте | `GET /api/analytics/most-frequent-aircraft-type/?route_id=<id>` |
| 2 | Маршруты с рейсами, заполненными менее чем на XX % | `GET /api/analytics/underfilled-routes/?percent=50` |
| 3 | Наличие свободных мест на заданный рейс | `GET /api/analytics/flight-seats/<flight_id>/` (или `/api/flights/<id>/available-seats/`) |
| 4 | Количество самолётов в ремонте | `GET /api/analytics/aircrafts-in-repair/` |
| 5 | Количество работников компании-авиаперевозчика | `GET /api/analytics/airline-employees-count/?airline_id=<id>` |
| 6 | Отчёт о бортах компании-владельца по маркам | `GET /api/analytics/owner-fleet-report/` |

### 5.4 Автодокументация OpenAPI
- **Swagger UI:** `/api/docs/`
- **ReDoc:** `/api/redoc/`
- **JSON/YAML Schema:** `/api/schema/`

---

## 6. Примеры ответов API (проверено на тестовой БД)

### Запрос 1: Самая частая марка самолёта на маршруте (`GET /api/analytics/most-frequent-aircraft-type/?route_id=1`)
```json
{
  "route": {
    "id": 1,
    "code": "LED-SVO",
    "departure_city": "Санкт-Петербург",
    "destination_city": "Москва"
  },
  "most_frequent_aircraft_type": {
    "aircraft_type_id": 1,
    "aircraft_type_name": "Boeing 737-800",
    "manufacturer": "Boeing",
    "flights_count": 2
  },
  "breakdown": [
    {
      "aircraft_type_id": 1,
      "aircraft_type_name": "Boeing 737-800",
      "manufacturer": "Boeing",
      "flights_count": 2
    },
    {
      "aircraft_type_id": 2,
      "aircraft_type_name": "Airbus A320neo",
      "manufacturer": "Airbus",
      "flights_count": 1
    }
  ]
}
```

### Запрос 2: Маршруты с заполняемостью менее 50% (`GET /api/analytics/underfilled-routes/?percent=50`)
```json
{
  "threshold_percent": 50.0,
  "routes_count": 2,
  "routes": [
    {
      "route_id": 2,
      "code": "LED-AER",
      "departure_city": "Санкт-Петербург",
      "destination_city": "Сочи",
      "distance_km": 1950,
      "underfilled_flights": [
        {
          "flight_id": 3,
          "flight_number": "NW-205",
          "tickets_sold": 60,
          "total_seats": 180,
          "occupancy_percent": 33.33
        }
      ]
    },
    {
      "route_id": 4,
      "code": "LED-KZN",
      "departure_city": "Санкт-Петербург",
      "destination_city": "Казань",
      "distance_km": 1200,
      "underfilled_flights": [
        {
          "flight_id": 5,
          "flight_number": "NW-310",
          "tickets_sold": 35,
          "total_seats": 98,
          "occupancy_percent": 35.71
        }
      ]
    }
  ]
}
```

### Запрос 3: Свободные места на рейс (`GET /api/analytics/flight-seats/1/`)
```json
{
  "flight_id": 1,
  "flight_number": "NW-101",
  "route": "Санкт-Петербург -> Москва",
  "total_seats": 189,
  "tickets_sold": 170,
  "available_seats": 19,
  "has_available_seats": true,
  "occupancy_percent": 89.95
}
```

### Запрос 4: Самолёты в ремонте (`GET /api/analytics/aircrafts-in-repair/`)
```json
{
  "in_repair_count": 2,
  "aircrafts": [
    {
      "id": 2,
      "tail_number": "RA-73002",
      "aircraft_type": 1,
      "aircraft_type_name": "Boeing 737-800",
      "airline": 1,
      "airline_name": "Северные Крылья (Владелец аэропорта)",
      "seats_count": 189,
      "flight_speed_kmh": 842,
      "status": "repair",
      "status_display": "В ремонте"
    },
    {
      "id": 6,
      "tail_number": "RA-89100",
      "aircraft_type": 3,
      "aircraft_type_name": "Sukhoi Superjet 100",
      "airline": 2,
      "airline_name": "Аэрофлот",
      "seats_count": 98,
      "flight_speed_kmh": 828,
      "status": "repair",
      "status_display": "В ремонте"
    }
  ]
}
```

### Запрос 5: Работники авиакомпаний (`GET /api/analytics/airline-employees-count/`)
```json
{
  "airlines": [
    {
      "airline_id": 1,
      "name": "Северные Крылья (Владелец аэропорта)",
      "iata_code": "NW",
      "is_owner": true,
      "active_employees_count": 4,
      "fired_employees_count": 1,
      "total_employees_count": 5
    },
    {
      "airline_id": 3,
      "name": "S7 Airlines",
      "iata_code": "S7",
      "is_owner": false,
      "active_employees_count": 1,
      "fired_employees_count": 0,
      "total_employees_count": 1
    },
    {
      "airline_id": 2,
      "name": "Аэрофлот",
      "iata_code": "SU",
      "is_owner": false,
      "active_employees_count": 2,
      "fired_employees_count": 0,
      "total_employees_count": 2
    }
  ]
}
```

### Отчёт: Борта компании-владельца по маркам (`GET /api/analytics/owner-fleet-report/`)
```json
{
  "owner_airline": {
    "id": 1,
    "name": "Северные Крылья (Владелец аэропорта)",
    "iata_code": "NW",
    "is_owner": true,
    "country": "Россия"
  },
  "total_aircrafts": 4,
  "total_in_service": 3,
  "total_in_repair": 1,
  "fleet_by_type": [
    {
      "aircraft_type_id": 2,
      "brand_name": "Airbus A320neo",
      "manufacturer": "Airbus",
      "seats_count": 180,
      "cruise_speed_kmh": 840,
      "max_range_km": 6300,
      "aircraft_count": 1,
      "in_service_count": 1,
      "in_repair_count": 0,
      "aircrafts": [
        {"id": 4, "tail_number": "RA-73110", "status": "in_service"}
      ]
    },
    {
      "aircraft_type_id": 1,
      "brand_name": "Boeing 737-800",
      "manufacturer": "Boeing",
      "seats_count": 189,
      "cruise_speed_kmh": 842,
      "max_range_km": 5436,
      "aircraft_count": 2,
      "in_service_count": 1,
      "in_repair_count": 1,
      "aircrafts": [
        {"id": 1, "tail_number": "RA-73001", "status": "in_service"},
        {"id": 2, "tail_number": "RA-73002", "status": "repair"}
      ]
    },
    {
      "aircraft_type_id": 3,
      "brand_name": "Sukhoi Superjet 100",
      "manufacturer": "Иркут / Сухой",
      "seats_count": 98,
      "cruise_speed_kmh": 828,
      "max_range_km": 3048,
      "aircraft_count": 1,
      "in_service_count": 1,
      "in_repair_count": 0,
      "aircrafts": [
        {"id": 3, "tail_number": "RA-89015", "status": "in_service"}
      ]
    }
  ]
}
```

---

## 7. Запуск проекта и тестирование

### Локальный запуск через `uv`
```bash
cd students/K3341/laboratory_works/Tyunyaev_Nikita/laboratory_work_3/airport_project
uv run python manage.py migrate
uv run python manage.py init_airport_data
uv run python manage.py runserver
```

После запуска:
- Swagger UI: `http://127.0.0.1:8000/api/docs/`
- Django Admin: `http://127.0.0.1:8000/admin/` (логин `admin`, пароль `admin123`)
- Демо-пользователь: логин `dispatcher`, пароль `password123`

### Запуск через Docker Compose (PostgreSQL 16 + Django)
```bash
cd students/K3341/laboratory_works/Tyunyaev_Nikita/laboratory_work_3/airport_project
docker compose up --build
```

### Автоматические тесты (`airport_app/tests.py`)
```bash
uv run python manage.py test airport_app
```
Покрывают: регистрацию/авторизацию/профиль/выход через Djoser, увольнение и приём сотрудников с проверкой прав доступа, вложенные GET-запросы для связей `1:N` и `M2M`, все 6 аналитических запросов и отчёт, валидацию вместимости рейса и генерацию OpenAPI-схемы.
```text
Found 5 test(s).
Creating test database for alias 'default'...
System check identified no issues (0 silenced).
.....
----------------------------------------------------------------------
Ran 5 tests in 0.929s

OK
```
