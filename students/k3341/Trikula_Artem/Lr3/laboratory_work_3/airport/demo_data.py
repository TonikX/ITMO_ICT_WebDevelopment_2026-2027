"""Связанные учебные записи и значения для примеров OpenAPI"""

DEMO_DB = "lr3_airport_demo"
DEMO_USER_ID = 1
DEMO_ID = 9001
SECOND_ID = 9002
THIRD_ID = 9003
DELETE_ID = 9004
DEMO_FLIGHT = "DEMO-101"
DEMO_AIRCRAFT = "DEMO-RA-101"
DEMO_OFFICE = "DEMO-01"
DELETE_KEYS = {
    "aircraft": {"tail_number": "DEMO-RA-104"},
    "aircraft-models": {"model_id": SECOND_ID},
    "airports": {"airport_id": DELETE_ID},
    "booking-orders": {"order_id": DELETE_ID},
    "companies": {"company_id": SECOND_ID},
    "crew-members": {"employee_id": THIRD_ID},
    "crews": {"crew_id": DELETE_ID},
    "employees": {"employee_id": SECOND_ID},
    "flights": {"flight_number": "DEMO-102"},
    "job-positions": {"position_id": DELETE_ID},
    "passenger-passports": {"passport_id": DELETE_ID},
    "passengers": {"passenger_id": DELETE_ID},
    "routes": {"route_id": DELETE_ID},
    "services": {"service_id": SECOND_ID},
    "ticket-offices": {"office_number": "DEMO-04"},
    "tickets": {"ticket_id": DELETE_ID},
}
DEMO_DATE = "2024-01-15"
DEMO_START = f"{DEMO_DATE}T09:00:00+03:00"
DEMO_END = f"{DEMO_DATE}T11:00:00+03:00"
DEMO_LOGIN = {
    "username": "airport_demo",
    "password": "Airport-Swagger!2026",
}

# Порядок соответствует зависимостям внешних ключей
RECORDS = {
    "companies": {
        "name": "Учебный аэропорт",
        "short_name": "Демо",
        "inn": "9001000001",
    },
    "airports": {
        "company": DEMO_ID,
        "name": "Пулково",
        "city": "Санкт-Петербург",
        "country": "Россия",
        "timezone": "Europe/Moscow",
        "latitude": "59.800000",
        "longitude": "30.260000",
    },
    "aircraft-models": {
        "manufacturer": "Учебный завод",
        "model": "Демо-100",
        "aircraft_type": "реактивный",
        "nominal_capacity": 12,
        "cruise_speed": 650,
    },
    "aircraft": {
        "tail_number": DEMO_AIRCRAFT,
        "company": DEMO_ID,
        "model": DEMO_ID,
        "capacity": 10,
        "aircraft_type": "реактивный",
        "speed": 650,
    },
    "aircraft-repairs": {"aircraft": DEMO_AIRCRAFT, "started_at": DEMO_START},
    "employees": {
        "full_name": "Анна Демонстрационная",
        "age": 34,
        "education": "Высшее",
        "experience_months": 96,
    },
    "passengers": {"full_name": "Иван Демонстрационный", "age": 29},
    "employee-passports": {
        "employee": DEMO_ID,
        "series": "90",
        "number": "900101",
        "issued_on": DEMO_DATE,
        "issued_by": "Учебный отдел",
    },
    "employments": {"employee": DEMO_ID, "company": DEMO_ID, "hired_on": DEMO_DATE},
    "job-positions": {
        "name": "Пилот учебного рейса",
        "description": "Управление самолётом",
        "required_education": "Высшее",
        "base_rate": "75000.00",
    },
    "employee-positions": {
        "employee": DEMO_ID,
        "position": DEMO_ID,
        "started_on": DEMO_DATE,
    },
    "crews": {"name": "Учебный экипаж"},
    "crew-members": {"crew": DEMO_ID, "employee": DEMO_ID, "crew_role": "captain"},
    "routes": {
        "origin": DEMO_ID,
        "destination": SECOND_ID,
        "departure_time": "09:00:00",
        "arrival_time": "11:00:00",
        "valid_from": DEMO_DATE,
    },
    "route-aircraft-models": {"route": DEMO_ID, "model": DEMO_ID},
    "flights": {
        "flight_number": DEMO_FLIGHT,
        "route": DEMO_ID,
        "aircraft": DEMO_AIRCRAFT,
        "company": DEMO_ID,
        "crew": DEMO_ID,
        "planned_departure": DEMO_START,
        "planned_arrival": DEMO_END,
    },
    "flight-stops": {
        "flight": DEMO_FLIGHT,
        "stop_number": 1,
        "airport": THIRD_ID,
        "arrived_at": f"{DEMO_DATE}T09:40:00+03:00",
        "departed_at": f"{DEMO_DATE}T09:55:00+03:00",
    },
    "flight-seats": {
        "flight": DEMO_FLIGHT,
        "seat_class": "economy",
        "row": 1,
        "label": "1A",
        "base_price": "3200.00",
    },
    "flight-crew": {"flight": DEMO_FLIGHT, "employee": DEMO_ID, "crew": DEMO_ID},
    "passenger-passports": {
        "passenger": DEMO_ID,
        "series": "90",
        "number": "900102",
        "issued_on": DEMO_DATE,
        "issued_by": "Учебный отдел",
    },
    "ticket-offices": {"office_number": DEMO_OFFICE, "address": "Учебный терминал, 1"},
    "booking-orders": {
        "office": DEMO_OFFICE,
        "booked_at": DEMO_START,
        "paid_at": DEMO_START,
        "payment_status": "paid",
    },
    "tickets": {
        "order": DEMO_ID,
        "passenger_passport": DEMO_ID,
        "flight": DEMO_FLIGHT,
        "price": "3200.00",
    },
    "services": {
        "name": "Дополнительный багаж",
        "description": "Одна единица багажа",
        "max_quantity": 2,
        "conditions": "До 23 кг",
        "base_price": "600.00",
    },
    "ticket-services": {"ticket": DEMO_ID, "service": DEMO_ID, "quantity": 1},
}

CREATE_OVERRIDES = {
    "companies": {
        "name": "Новая учебная компания",
        "short_name": "НУК",
        "inn": "9001000003",
    },
    "airports": {"name": "Новый учебный аэропорт"},
    "aircraft-models": {"model": "Демо-300"},
    "aircraft": {"tail_number": "DEMO-RA-103"},
    "employee-passports": {"number": "900103"},
    "employments": {"employee": SECOND_ID},
    "employee-positions": {"employee": SECOND_ID},
    "crew-members": {"employee": SECOND_ID},
    "route-aircraft-models": {"model": SECOND_ID},
    "flights": {"flight_number": "DEMO-103"},
    "flight-stops": {"stop_number": 2},
    "flight-seats": {"label": "1D"},
    "flight-crew": {"flight": "DEMO-102", "employee": THIRD_ID},
    "passenger-passports": {"number": "900104"},
    "ticket-offices": {"office_number": "DEMO-03"},
    "ticket-services": {"service": SECOND_ID},
}

UPDATE_OVERRIDES = {
    "employments": {"dismissed_on": None},
    "employee-positions": {"ended_on": None},
    "airports": {"name": "Пулково, учебный терминал"},
    "tickets": {"price": "3300.00"},
    "ticket-services": {"quantity": 2},
}
