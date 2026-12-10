# Реальные HTTP-ответы ЛР3

Снято: 2026-12-11T00:14:50+03:00.

Вход выполнен учебным администратором; токен остаётся в памяти программы и в документ не попадает. Все сведения вымышлены.

## GET `/api/auth/users/me/`

HTTP **200**

```json
{
  "id": 1,
  "username": "admin",
  "email": "",
  "first_name": "Администратор",
  "last_name": "Демо",
  "is_staff": true
}
```

## GET `/api/practice/warriors/with-professions/`

HTTP **200**

```json
{
  "count": 3,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "name": "Алексей Учебный",
      "race": "s",
      "level": 10,
      "profession": {
        "id": 1,
        "title": "Разработчик",
        "description": "Разрабатывает приложения"
      }
    },
    {
      "id": 2,
      "name": "Мария Примерова",
      "race": "d",
      "level": 15,
      "profession": {
        "id": 2,
        "title": "Аналитик",
        "description": "Исследует данные"
      }
    },
    {
      "id": 3,
      "name": "Олег Макетов",
      "race": "t",
      "level": 20,
      "profession": {
        "id": 1,
        "title": "Разработчик",
        "description": "Разрабатывает приложения"
      }
    }
  ]
}
```

## GET `/api/practice/warriors/with-skills/`

HTTP **200**

```json
{
  "count": 3,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "name": "Алексей Учебный",
      "race": "s",
      "level": 10,
      "skills": [
        {
          "skill": {
            "id": 1,
            "title": "Python"
          },
          "level": 5
        }
      ]
    },
    {
      "id": 2,
      "name": "Мария Примерова",
      "race": "d",
      "level": 15,
      "skills": [
        {
          "skill": {
            "id": 1,
            "title": "Python"
          },
          "level": 8
        },
        {
          "skill": {
            "id": 2,
            "title": "SQL"
          },
          "level": 8
        }
      ]
    },
    {
      "id": 3,
      "name": "Олег Макетов",
      "race": "t",
      "level": 20,
      "skills": [
        {
          "skill": {
            "id": 1,
            "title": "Python"
          },
          "level": 11
        },
        {
          "skill": {
            "id": 2,
            "title": "SQL"
          },
          "level": 11
        },
        {
          "skill": {
            "id": 3,
            "title": "Командная работа"
          },
          "level": 11
        }
      ]
    }
  ]
}
```

## GET `/api/hotel/floors/`

HTTP **200**

```json
{
  "count": 2,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "number": 1,
      "description": "",
      "rooms": [
        {
          "id": 1,
          "number": "101",
          "phone": "+7-000-000-101",
          "floor": 1,
          "floor_number": 1,
          "room_type": {
            "id": 1,
            "title": "Одноместный",
            "capacity": 1,
            "daily_rate": "3150.00"
          }
        },
        {
          "id": 2,
          "number": "102",
          "phone": "+7-000-000-102",
          "floor": 1,
          "floor_number": 1,
          "room_type": {
            "id": 2,
            "title": "Двухместный",
            "capacity": 2,
            "daily_rate": "2200.00"
          }
        },
        {
          "id": 3,
          "number": "103",
          "phone": "+7-000-000-103",
          "floor": 1,
          "floor_number": 1,
          "room_type": {
            "id": 3,
            "title": "Трёхместный",
            "capacity": 3,
            "daily_rate": "1800.00"
          }
        },
        {
          "id": 7,
          "number": "Т7288096",
          "phone": "555-0001",
          "floor": 1,
          "floor_number": 1,
          "room_type": {
            "id": 1,
            "title": "Одноместный",
            "capacity": 1,
            "daily_rate": "3150.00"
          }
        }
      ]
    },
    {
      "id": 2,
      "number": 2,
      "description": "",
      "rooms": [
        {
          "id": 4,
          "number": "201",
          "phone": "+7-000-000-201",
          "floor": 2,
          "floor_number": 2,
          "room_type": {
            "id": 1,
            "title": "Одноместный",
            "capacity": 1,
            "daily_rate": "3150.00"
          }
        },
        {
          "id": 5,
          "number": "202",
          "phone": "+7-000-000-202",
          "floor": 2,
          "floor_number": 2,
          "room_type": {
            "id": 2,
            "title": "Двухместный",
            "capacity": 2,
            "daily_rate": "2200.00"
          }
        },
        {
          "id": 6,
          "number": "203",
          "phone": "+7-000-000-203",
          "floor": 2,
          "floor_number": 2,
          "room_type": {
            "id": 3,
            "title": "Трёхместный",
            "capacity": 3,
            "daily_rate": "1800.00"
          }
        }
      ]
    }
  ]
}
```

## GET `/api/hotel/clients/1/`

HTTP **200**

```json
{
  "id": 1,
  "passport_number": "DEMO-LR3-001",
  "last_name": "Примеров",
  "first_name": "Олег",
  "patronymic": "",
  "city": "Москва",
  "home_address": "Учебная улица, дом 1",
  "stays": [
    {
      "id": 1,
      "client": 1,
      "client_name": "Примеров Олег",
      "room": 1,
      "room_number": "101",
      "check_in": "2026-12-08T14:00:00+03:00",
      "check_out": null,
      "daily_rate": "3000.00"
    }
  ],
  "rooms": [
    {
      "id": 1,
      "number": "101"
    }
  ]
}
```

## GET `/api/hotel/analytics/room-clients/?start=2026-11-01&end=2026-12-11&room=1`

HTTP **200**

```json
{
  "room": "101",
  "start": "2026-11-01",
  "end": "2026-12-11",
  "clients_count": 1,
  "stays": [
    {
      "id": 1,
      "client": 1,
      "client_name": "Примеров Олег",
      "room": 1,
      "room_number": "101",
      "check_in": "2026-12-08T14:00:00+03:00",
      "check_out": null,
      "daily_rate": "3000.00"
    }
  ]
}
```

## GET `/api/hotel/analytics/city-count/?city=%D0%9C%D0%BE%D1%81%D0%BA%D0%B2%D0%B0`

HTTP **200**

```json
{
  "city": "Москва",
  "clients_count": 2
}
```

## GET `/api/hotel/analytics/cleaners/?client=1&weekday=4&on_date=2026-12-11`

HTTP **200**

```json
{
  "client": 1,
  "on_date": "2026-12-11",
  "weekday": 4,
  "results": [
    {
      "room": "101",
      "stay": 1,
      "schedules": [
        {
          "id": 5,
          "employee": 1,
          "employee_name": "Чистова Демо",
          "floor": 1,
          "floor_number": 1,
          "weekday": 4,
          "weekday_name": "Пятница",
          "effective_from": "2026-09-12",
          "effective_to": null
        }
      ]
    }
  ]
}
```

## GET `/api/hotel/analytics/free-rooms/`

HTTP **200**

```json
{
  "as_of": "2026-12-10T21:14:50.532722Z",
  "free_rooms_count": 5,
  "free_beds_count": 10,
  "rooms": [
    {
      "id": 1,
      "number": "101",
      "occupied": 1,
      "capacity": 1,
      "free_beds": 0
    },
    {
      "id": 2,
      "number": "102",
      "occupied": 0,
      "capacity": 2,
      "free_beds": 2
    },
    {
      "id": 3,
      "number": "103",
      "occupied": 0,
      "capacity": 3,
      "free_beds": 3
    },
    {
      "id": 4,
      "number": "201",
      "occupied": 0,
      "capacity": 1,
      "free_beds": 1
    },
    {
      "id": 5,
      "number": "202",
      "occupied": 2,
      "capacity": 2,
      "free_beds": 0
    },
    {
      "id": 6,
      "number": "203",
      "occupied": 0,
      "capacity": 3,
      "free_beds": 3
    },
    {
      "id": 7,
      "number": "Т7288096",
      "occupied": 0,
      "capacity": 1,
      "free_beds": 1
    }
  ]
}
```

## GET `/api/hotel/analytics/co-residents/?start=2026-11-01&end=2026-12-11&client=1`

HTTP **200**

```json
{
  "client": 1,
  "start": "2026-11-01",
  "end": "2026-12-11",
  "count": 2,
  "results": [
    {
      "id": 3,
      "name": "Макетов Иван",
      "city": "Москва",
      "home_address": "Учебная улица, дом 3"
    },
    {
      "id": 2,
      "name": "Учебная Анна",
      "city": "Казань",
      "home_address": "Учебная улица, дом 2"
    }
  ]
}
```

## GET `/api/hotel/analytics/quarterly/?quarter=4`

HTTP **200**

```json
{
  "year": 2026,
  "quarter": 4,
  "start": "2026-10-01",
  "end": "2026-12-31",
  "as_of": "2026-12-11",
  "currency": "RUB",
  "billing": "Тариф за гостя/ночь; начисленный доход, без учёта платежей",
  "rooms": [
    {
      "room": 1,
      "number": "101",
      "floor": 1,
      "stays_count": 1,
      "billed_guest_days": 4,
      "revenue": "12000.00",
      "clients_count": 1
    },
    {
      "room": 2,
      "number": "102",
      "floor": 1,
      "stays_count": 0,
      "billed_guest_days": 0,
      "revenue": "0.00",
      "clients_count": 0
    },
    {
      "room": 3,
      "number": "103",
      "floor": 1,
      "stays_count": 1,
      "billed_guest_days": 3,
      "revenue": "5400.00",
      "clients_count": 1
    },
    {
      "room": 4,
      "number": "201",
      "floor": 2,
      "stays_count": 1,
      "billed_guest_days": 3,
      "revenue": "9000.00",
      "clients_count": 1
    },
    {
      "room": 5,
      "number": "202",
      "floor": 2,
      "stays_count": 2,
      "billed_guest_days": 5,
      "revenue": "11000.00",
      "clients_count": 2
    },
    {
      "room": 6,
      "number": "203",
      "floor": 2,
      "stays_count": 0,
      "billed_guest_days": 0,
      "revenue": "0.00",
      "clients_count": 0
    },
    {
      "room": 7,
      "number": "Т7288096",
      "floor": 1,
      "stays_count": 0,
      "billed_guest_days": 0,
      "revenue": "0.00",
      "clients_count": 0
    }
  ],
  "floors": [
    {
      "id": 2,
      "number": 2,
      "rooms_count": 3
    },
    {
      "id": 1,
      "number": 1,
      "rooms_count": 4
    }
  ],
  "total_revenue": "37400.00"
}
```
