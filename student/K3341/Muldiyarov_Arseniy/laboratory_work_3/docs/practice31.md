# Практическая работа 3.1

Запросы выполнены на моделях из ЛР2: CarOwner, Car, Ownership, DriverLicense.
Скрипт находится в practice_3_1/orm_queries.py.

## Создание данных

Созданы 7 водителей, 6 машин, 7 удостоверений и 12 записей владения.
У каждого водителя от одной до трёх машин. Ownership хранит период владения,
а Car.owners определяет связь многие ко многим через эту таблицу.

![Созданные автовладельцы, автомобили и результаты фильтрации](images/p31_owners.png)

*Созданные автовладельцы, автомобили и результаты фильтрации.*

## Фильтрация

| Задача | ORM-запрос |
|---|---|
| Toyota | `Car.objects.filter(brand='Toyota')` |
| Водители Олег | `CarOwner.objects.filter(first_name='Олег')` |
| Удостоверение | `DriverLicense.objects.get(owner_id=owner_id, number='PR310001')` |
| Владельцы красных машин | `CarOwner.objects.filter(cars__color='красный').distinct()` |
| Владение с 2010 года | `CarOwner.objects.filter(ownership__start_date__year=2010).distinct()` |

cars — related_name связи Car.owners, licenses — related_name поля DriverLicense.owner.
Для Ownership используется обратное имя запроса по умолчанию ownership.
distinct() убирает повторяющихся автовладельцев после JOIN.

## Агрегация

- Min('issue_date') — самая ранняя дата выдачи удостоверения: 12.04.2008.
- Max('end_date') для Camry — последняя дата окончания владения: 31.12.2021.
- Count('cars', distinct=True) — число разных машин каждого водителя.
- values('brand').annotate(car_count=Count('id')) — количество машин по маркам.
- Min('licenses__issue_date') с order_by и distinct — сортировка по первой дате выдачи без повторов.

![Результаты агрегации и группировки](images/p31_aggregates.png)

*Результаты агрегации и группировки.*

Результаты фактического запуска: [вывод терминала](practice31-results.txt).
