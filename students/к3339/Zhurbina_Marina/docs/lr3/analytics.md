# Информационные запросы и отчёт

Все эндпоинты реализованы как APIView, параметры передаются query-строкой,
ошибки валидации параметров возвращаются со статусом 400.

## Запрос 1. Клиенты номера за период

`GET /api/queries/room-guests/?room_id=&date_from=&date_to=`

Условие пересечения проживания с периодом: заселился до конца периода **и**
(ещё проживает **или** выехал не раньше начала периода):

```python
Q(settlement_date__lte=date_to)
& (Q(departure_date__isnull=True) | Q(departure_date__gte=date_from))
```

```json
{"room": {"room_number": "104", ...},
 "guests_count": 2,
 "guests": [{"client": {"last_name": "Сидоров", ...}, "settlement_date": "2026-11-25",
             "departure_date": null}]}
```

## Запрос 2. Число клиентов из города

`GET /api/queries/city-clients/?city=Казань` → `{"city": "Казань", "clients_count": 2}`
(поиск без учёта регистра: `filter(city__iexact=city)`).

## Запрос 3. Кто убирает номер клиента

`GET /api/queries/cleaner/?client_id=&weekday=`

Логика по схеме: активное проживание клиента → этаж номера → плановое
расписание этого этажа на заданный день недели:

```python
stay = Stay.objects.filter(client=client, departure_date__isnull=True).select_related("room").first()
schedules = CleaningSchedule.objects.filter(weekday=weekday, floor=stay.room.floor)
```

```json
{"client": {"last_name": "Иванов", ...}, "room": {"room_number": "101", ...},
 "weekday": 1, "floor": 1,
 "cleaners": [{"employee": {"last_name": "Иванова", "first_name": "Анна"}, "weekday": 1, "floor": 1}]}
```

## Запрос 4. Свободные номера

`GET /api/queries/free-rooms/`

Номера, id которых не входит в подзапрос номеров с активными проживаниями:

```python
busy = Stay.objects.filter(departure_date__isnull=True).values("room_id")
free_rooms = Room.objects.exclude(pk__in=busy)
```

```json
{"free_rooms_count": 7, "free_rooms": [{"room_number": "102", ...}, ...]}
```

Нюанс: `Room.objects.exclude(stays__departure_date__isnull=True)` здесь
неверно — exclude() по обратной связи разворачивается в EXISTS с LEFT JOIN,
и для номера без проживаний NULL-строка JOIN'а ложно трактуется как
«проживание с NULL-выездом». Поэтому используется явный подзапрос `pk__in`.

## Запрос 5. Клиенты, проживавшие в те же дни

`GET /api/queries/co-guests/?client_id=&date_from=&date_to=`

Проживания других клиентов, пересекающиеся с периодом (исключая заданного
клиента), сгруппированы по клиенту с городом прибытия:

```json
{"client": {"last_name": "Иванов", ...},
 "co_guests": [{"client": {"last_name": "Петрова", ...}, "city": "Москва",
                "stays": [{"room_number": "202", "settlement_date": "2026-11-23",
                           "departure_date": null}]}]}
```

## Отчёт о работе гостиницы за квартал

`GET /api/reports/quarterly/?year=2026&quarter=4` (по умолчанию — текущий
год и квартал). Состав отчёта:

1. **число клиентов в каждом номере** — `Count("stays__client", distinct=True,
   filter=<пересечение с кварталом>)`;
2. **количество номеров на каждом этаже** — `values("floor").annotate(Count("id"))`;
3. **доход по каждому номеру** — сумма ночей пересечения проживания с
   кварталом × цена номера; NULL-выезд засчитывается до конца квартала:

```python
overlap_start = Greatest("settlement_date", Value(p_start))
overlap_end   = Least(Coalesce("departure_date", Value(p_end)), Value(p_end))
nights        = ExpressionWrapper(F("overlap_end") - F("overlap_start"),
                                  output_field=DurationField())
```

4. **суммарный доход** — сумма по всем номерам.

```json
{"year": 2026, "quarter": 4, "period": {"from": "2026-10-01", "to": "2026-12-31"},
 "clients_per_room": [{"room_number": "104", "floor": 1, "clients_count": 2}, ...],
 "rooms_per_floor": [{"floor": 1, "rooms_count": 4}, {"floor": 2, "rooms_count": 4},
                     {"floor": 3, "rooms_count": 3}],
 "income_per_room": [{"room_number": "101", "price_per_night": 2500.0, "nights": 42,
                      "income": 105000.0}, ...],
 "total_income": 880700.0}
```

Значения сверены вручную (например: номер 101 — активное проживание с
2026-11-19, до конца квартала 42 ночи × 2500 = 105 000 ₽).
