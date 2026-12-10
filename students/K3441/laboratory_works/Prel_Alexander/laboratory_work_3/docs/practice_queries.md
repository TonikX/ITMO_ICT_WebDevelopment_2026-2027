# Практика 3.1: фактические результаты ORM

Прель Александр · К3441. Использованы модели `project_first_app` из ЛР2 и отдельная база ЛР3. Данные ЛР2 не изменяются. Команда: `python3 tools/lr3.py practice`.

## Созданные владельцы

```python
User.objects.filter(username__startswith='orm_owner_')
```

```json
[
  {
    "id": 9,
    "first_name": "Сергей",
    "last_name": "Демонстрационный"
  },
  {
    "id": 5,
    "first_name": "Иван",
    "last_name": "Макетов"
  },
  {
    "id": 8,
    "first_name": "Вера",
    "last_name": "Образцова"
  },
  {
    "id": 3,
    "first_name": "Олег",
    "last_name": "Примеров"
  },
  {
    "id": 6,
    "first_name": "Мария",
    "last_name": "Тестовая"
  },
  {
    "id": 7,
    "first_name": "Павел",
    "last_name": "Условный"
  },
  {
    "id": 4,
    "first_name": "Анна",
    "last_name": "Учебная"
  }
]
```

## Созданные автомобили

```python
Car.objects.filter(license_plate__startswith='ORM')
```

```json
[
  {
    "id": 6,
    "brand": "Kia",
    "model_name": "Rio",
    "color": "Красный"
  },
  {
    "id": 2,
    "brand": "Lada",
    "model_name": "Vesta",
    "color": "Белый"
  },
  {
    "id": 4,
    "brand": "Skoda",
    "model_name": "Octavia",
    "color": "Синий"
  },
  {
    "id": 3,
    "brand": "Toyota",
    "model_name": "Camry",
    "color": "Красный"
  },
  {
    "id": 1,
    "brand": "Toyota",
    "model_name": "Corolla",
    "color": "Красный"
  },
  {
    "id": 5,
    "brand": "Volvo",
    "model_name": "S60",
    "color": "Серый"
  }
]
```

## Удостоверения

```python
DriverLicense.objects.filter(owner__in=owners)
```

```json
[
  {
    "owner_id": 3,
    "number": "ORM0000001",
    "issued_at": "2005-03-10T09:00:00Z"
  },
  {
    "owner_id": 4,
    "number": "ORM0000002",
    "issued_at": "2006-03-10T09:00:00Z"
  },
  {
    "owner_id": 5,
    "number": "ORM0000003",
    "issued_at": "2007-03-10T09:00:00Z"
  },
  {
    "owner_id": 6,
    "number": "ORM0000004",
    "issued_at": "2008-03-10T09:00:00Z"
  },
  {
    "owner_id": 7,
    "number": "ORM0000005",
    "issued_at": "2009-03-10T09:00:00Z"
  },
  {
    "owner_id": 8,
    "number": "ORM0000006",
    "issued_at": "2010-03-10T09:00:00Z"
  },
  {
    "owner_id": 9,
    "number": "ORM0000007",
    "issued_at": "2011-03-10T09:00:00Z"
  }
]
```

## Ассоциативная сущность

```python
Ownership.objects.filter(owner__in=owners)
```

```json
[
  {
    "owner_id": 7,
    "car_id": 6,
    "start_date": "2014-01-01T08:00:00Z",
    "end_date": "2015-01-01T09:00:00Z"
  },
  {
    "owner_id": 8,
    "car_id": 6,
    "start_date": "2015-01-01T09:00:00Z",
    "end_date": "2016-01-01T09:00:00Z"
  },
  {
    "owner_id": 3,
    "car_id": 2,
    "start_date": "2010-01-01T09:00:00Z",
    "end_date": "2011-01-01T09:00:00Z"
  },
  {
    "owner_id": 4,
    "car_id": 2,
    "start_date": "2011-01-01T09:00:00Z",
    "end_date": "2012-01-01T08:00:00Z"
  },
  {
    "owner_id": 9,
    "car_id": 2,
    "start_date": "2016-01-01T09:00:00Z",
    "end_date": "2017-01-01T09:00:00Z"
  },
  {
    "owner_id": 5,
    "car_id": 4,
    "start_date": "2012-01-01T08:00:00Z",
    "end_date": "2013-01-01T08:00:00Z"
  },
  {
    "owner_id": 6,
    "car_id": 4,
    "start_date": "2013-01-01T08:00:00Z",
    "end_date": "2014-01-01T08:00:00Z"
  },
  {
    "owner_id": 4,
    "car_id": 3,
    "start_date": "2011-01-01T09:00:00Z",
    "end_date": "2012-01-01T08:00:00Z"
  },
  {
    "owner_id": 5,
    "car_id": 3,
    "start_date": "2012-01-01T08:00:00Z",
    "end_date": "2013-01-01T08:00:00Z"
  },
  {
    "owner_id": 3,
    "car_id": 1,
    "start_date": "2010-01-01T09:00:00Z",
    "end_date": "2011-01-01T09:00:00Z"
  },
  {
    "owner_id": 8,
    "car_id": 1,
    "start_date": "2015-01-01T09:00:00Z",
    "end_date": "2016-01-01T09:00:00Z"
  },
  {
    "owner_id": 9,
    "car_id": 1,
    "start_date": "2016-01-01T09:00:00Z",
    "end_date": "2017-01-01T09:00:00Z"
  },
  {
    "owner_id": 6,
    "car_id": 5,
    "start_date": "2013-01-01T08:00:00Z",
    "end_date": "2014-01-01T08:00:00Z"
  },
  {
    "owner_id": 7,
    "car_id": 5,
    "start_date": "2014-01-01T08:00:00Z",
    "end_date": "2015-01-01T09:00:00Z"
  }
]
```

## Машины Toyota

```python
cars.filter(brand='Toyota')
```

```json
[
  {
    "license_plate": "ORM003",
    "model_name": "Camry"
  },
  {
    "license_plate": "ORM001",
    "model_name": "Corolla"
  }
]
```

## Водители Олег

```python
owners.filter(first_name='Олег')
```

```json
[
  {
    "id": 3,
    "first_name": "Олег",
    "last_name": "Примеров"
  }
]
```

## Удостоверение случайного владельца

```python
owner_id = owners.order_by('?').first().pk
license_object = DriverLicense.objects.get(owner_id=owner_id)
```

```json
{
  "owner_id": 8,
  "object_class": "DriverLicense",
  "object": "ORM0000006 · B",
  "issued_at": "2010-03-10T09:00:00Z"
}
```

## Владельцы красных машин

```python
owners.filter(cars__color='Красный').distinct()
```

```json
[
  {
    "id": 9,
    "first_name": "Сергей"
  },
  {
    "id": 5,
    "first_name": "Иван"
  },
  {
    "id": 8,
    "first_name": "Вера"
  },
  {
    "id": 3,
    "first_name": "Олег"
  },
  {
    "id": 7,
    "first_name": "Павел"
  },
  {
    "id": 4,
    "first_name": "Анна"
  }
]
```

## Начало владения в 2010

```python
owners.filter(ownerships__start_date__year=2010).distinct()
```

```json
[
  {
    "id": 3,
    "first_name": "Олег"
  }
]
```

## Самое старое удостоверение

```python
licenses.aggregate(oldest=Min('issued_at'))
```

```json
{
  "oldest": "2005-03-10T09:00:00Z"
}
```

## Самая поздняя дата владения Corolla

```python
Ownership.objects.filter(car__model_name='Corolla', owner__in=owners).aggregate(latest_start=Max('start_date'), latest_end=Max('end_date'))
```

```json
{
  "latest_start": "2016-01-01T09:00:00Z",
  "latest_end": "2017-01-01T09:00:00Z"
}
```

## Количество машин у владельца

```python
owners.annotate(car_count=Count('cars', distinct=True))
```

```json
[
  {
    "id": 3,
    "first_name": "Олег",
    "car_count": 2
  },
  {
    "id": 4,
    "first_name": "Анна",
    "car_count": 2
  },
  {
    "id": 5,
    "first_name": "Иван",
    "car_count": 2
  },
  {
    "id": 6,
    "first_name": "Мария",
    "car_count": 2
  },
  {
    "id": 7,
    "first_name": "Павел",
    "car_count": 2
  },
  {
    "id": 8,
    "first_name": "Вера",
    "car_count": 2
  },
  {
    "id": 9,
    "first_name": "Сергей",
    "car_count": 2
  }
]
```

## Количество машин каждой марки

```python
cars.order_by().values('brand').annotate(car_count=Count('id')).order_by('brand')
```

```json
[
  {
    "brand": "Kia",
    "car_count": 1
  },
  {
    "brand": "Lada",
    "car_count": 1
  },
  {
    "brand": "Skoda",
    "car_count": 1
  },
  {
    "brand": "Toyota",
    "car_count": 2
  },
  {
    "brand": "Volvo",
    "car_count": 1
  }
]
```

## Владельцы по выдаче удостоверения без повторов

```python
owners.annotate(first_license=Min('driver_licenses__issued_at')).order_by('first_license', 'pk').distinct()
```

```json
[
  {
    "id": 3,
    "first_name": "Олег",
    "first_license": "2005-03-10T09:00:00Z"
  },
  {
    "id": 4,
    "first_name": "Анна",
    "first_license": "2006-03-10T09:00:00Z"
  },
  {
    "id": 5,
    "first_name": "Иван",
    "first_license": "2007-03-10T09:00:00Z"
  },
  {
    "id": 6,
    "first_name": "Мария",
    "first_license": "2008-03-10T09:00:00Z"
  },
  {
    "id": 7,
    "first_name": "Павел",
    "first_license": "2009-03-10T09:00:00Z"
  },
  {
    "id": 8,
    "first_name": "Вера",
    "first_license": "2010-03-10T09:00:00Z"
  },
  {
    "id": 9,
    "first_name": "Сергей",
    "first_license": "2011-03-10T09:00:00Z"
  }
]
```

