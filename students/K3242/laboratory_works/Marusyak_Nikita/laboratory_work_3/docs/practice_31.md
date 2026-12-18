# Практика 3.1 — Django ORM

Для этой практики в проект включено отдельное приложение `practice_31`, содержащее модели `CarOwner`, `Car`, `DriverLicense`, `Ownership`. Поскольку исходный проект практики 2.1 не был приложен к заданию, воспроизведена самостоятельная модель той же предметной области. Поля и обратные связи используются в запросах ниже. Приложение не влияет на данные страхования.

Запуск после `migrate`:

```bash
python manage.py practice_31
```

Команда (`practice_31/management/commands/practice_31.py`) выполняет задания по порядку и печатает результаты. Повторный запуск не создаёт повторно учебные записи.

## Задание 1

Создаются 6 автовладельцев, 5 автомобилей, 6 водительских удостоверений, 10 записей владения. Каждый владелец имеет от 1 до 3 автомобилей. Связь CarOwner–Car — M:N через Ownership, где хранится дата начала владения и необязательная дата его окончания. DriverLicense связан с CarOwner как 1:1.

## Задание 2

```python
Car.objects.filter(brand='Toyota')
CarOwner.objects.filter(first_name='Олег')
owner_id = CarOwner.objects.get(first_name='Александр').pk
DriverLicense.objects.get(owner_id=owner_id)
CarOwner.objects.filter(cars__color='красный').distinct()
CarOwner.objects.filter(ownerships__start_date__year=2010).distinct()
```

`ownerships` — обратное имя `related_name` для связи Ownership–CarOwner; через него производится выборка по году начала владения. `distinct()` убирает повторы владельцев.

## Задание 3

```python
from django.db.models import Count, Min, Max
DriverLicense.objects.aggregate(oldest_date=Min('issue_date'))
Ownership.objects.filter(car__model='Camry').aggregate(latest_date=Max('start_date'))
CarOwner.objects.annotate(car_count=Count('cars', distinct=True))
Car.objects.values('brand').annotate(car_count=Count('id')).order_by('brand')
CarOwner.objects.order_by('license__issue_date').distinct()
```

На чистых учебных данных ожидается: старейшее удостоверение 15.05.2008, последняя дата начала владения Camry 15.08.2016, по владельцам количество машин 2, 1, 2, 1, 3, 1. Toyota — 2 машины; BMW, Hyundai и Kia — по 1. Водителей с именем Олег — 2, владельцев красных машин — 3, владельцев с началом владения в 2010 — 2.

[Задание практики 3.1](https://rendex85.github.io/ITMO_ICT_WebDevelopment_Docs/lab3/practice1/).
