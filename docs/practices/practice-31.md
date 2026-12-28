# Практическая работа 3.1. Запросы в Django ORM

Бандурин Егор Сергеевич, K3339.

Проект на Django хранит сведения об автомобилях и владельцах в SQLite. Команда `python manage.py practice_31` создаёт данные из `project_first_app/data.py` и выполняет запросы из `project_first_app/queries.py`.

## Задание 1. Создание объектов

Модель `Ownership` связывает владельца и автомобиль. Пустая дата окончания означает, что владелец продолжает пользоваться машиной. Метод `get_or_create` исключает дубликаты при повторном запуске. Метод `full_clean` проверяет даты и пересечения периодов.

```python
from django.db import transaction

from .models import Car, DriverLicense, Owner, Ownership


@transaction.atomic
def create_data():
    owners = {}
    for last, first, birth, number, issued in DRIVERS:
        owner, _ = Owner.objects.get_or_create(
            last_name=last, first_name=first, birth_date=birth
        )
        DriverLicense.objects.get_or_create(
            owner=owner, number=number, category="B", issue_date=issued
        )
        owners[number] = owner

    cars = {}
    for plate, brand, model, color in CARS:
        car, _ = Car.objects.get_or_create(
            registration_number=plate, brand=brand, model=model, color=color
        )
        cars[plate] = car

    for number, plate, start, end in PERIODS:
        period, _ = Ownership.objects.get_or_create(
            owner=owners[number], car=cars[plate], start_date=start, end_date=end
        )
        period.full_clean()
```

### Владельцы и удостоверения

| ID | Владелец | Дата рождения | Номер удостоверения | Дата выдачи |
| --- | --- | --- | --- | --- |
| 1 | Иванов Олег | 1984-03-12 | 7800000001 | 2003-04-15 |
| 2 | Петрова Анна | 1989-05-04 | 7800000002 | 2009-06-22 |
| 3 | Смирнов Олег | 1980-07-18 | 7800000003 | 2000-09-10 |
| 4 | Кузнецова Мария | 1992-01-21 | 7800000004 | 2012-02-14 |
| 5 | Волков Илья | 1995-02-28 | 7800000005 | 2015-05-30 |
| 6 | Орлова Софья | 1999-06-10 | 7800000006 | 2019-08-03 |

### Автомобили

| Марка и модель | Госномер | Цвет |
| --- | --- | --- |
| Kia Rio | К003КК178 | красный |
| Kia Sportage | М004ММ178 | белый |
| Skoda Octavia | О005ОО178 | серый |
| Toyota Camry | В002ВВ178 | чёрный |
| Toyota Corolla | А001АА178 | красный |
| Toyota Corolla | Т006ТТ178 | синий |

### История владения

| Автомобиль | Владелец | Начало | Окончание |
| --- | --- | --- | --- |
| Toyota Corolla (А001АА178) | Иванов Олег | 2010-03-01 | 2015-06-30 |
| Toyota Corolla (А001АА178) | Петрова Анна | 2015-07-01 | 2022-05-31 |
| Toyota Corolla (А001АА178) | Орлова Софья | 2022-06-01 | по настоящее время |
| Toyota Camry (В002ВВ178) | Смирнов Олег | 2010-10-12 | по настоящее время |
| Kia Rio (К003КК178) | Иванов Олег | 2016-04-01 | 2021-08-31 |
| Kia Rio (К003КК178) | Кузнецова Мария | 2021-09-01 | по настоящее время |
| Kia Sportage (М004ММ178) | Волков Илья | 2020-07-20 | по настоящее время |
| Skoda Octavia (О005ОО178) | Петрова Анна | 2018-03-15 | по настоящее время |
| Toyota Corolla (Т006ТТ178) | Смирнов Олег | 2014-06-01 | 2023-12-31 |
| Toyota Corolla (Т006ТТ178) | Иванов Олег | 2024-01-01 | по настоящее время |

## Задание 2. Фильтрация

```python
from .models import Car, DriverLicense, Owner, Ownership
```

### 2.1. Автомобили марки Toyota

```python
def toyotas():
    return Car.objects.filter(brand="Toyota")
```

```text
Toyota Camry (В002ВВ178)
Toyota Corolla (А001АА178)
Toyota Corolla (Т006ТТ178)
```

### 2.2. Водители с именем Олег

```python
def drivers_named_oleg():
    return Owner.objects.filter(first_name="Олег")
```

```text
Иванов Олег
Смирнов Олег
```

### 2.3. Удостоверение случайного владельца по ID

Первый запрос выбирает случайный ID, второй возвращает объект `DriverLicense` для этого владельца.

```python
def random_license():
    owner_id = Owner.objects.order_by("?").values_list("pk", flat=True).first()
    return owner_id, DriverLicense.objects.get(owner_id=owner_id)
```

```text
2.3. Случайный владелец, ID 4
<DriverLicense: 7800000004, категория B>, выдано 2012-02-14
```

### 2.4. Владельцы красных автомобилей

```python
def red_car_owners():
    return Owner.objects.filter(cars__color="красный").distinct()
```

```text
Иванов Олег
Кузнецова Мария
Орлова Софья
Петрова Анна
```

Учитываются все периоды владения. У Олега Иванова были красные Toyota Corolla и Kia Rio. Метод `distinct()` оставляет в результате одну строку для Иванова.

### 2.5. Владельцы, у которых период владения начался в 2010 году

```python
def owners_started_in_2010():
    return Owner.objects.filter(ownerships__start_date__year=2010).distinct()
```

```text
Иванов Олег
Смирнов Олег
```

Имя обратной связи `ownerships` задано в поле `Ownership.owner` через `related_name`. Условие `start_date__year=2010` проверяет год начала конкретного периода.

## Задание 3. Агрегация, группировка и сортировка

```python
from django.db.models import Count, Max, Min
```

### 3.1. Самая ранняя дата выдачи удостоверения

```python
def oldest_license_date():
    return DriverLicense.objects.aggregate(oldest=Min("issue_date"))["oldest"]
```

```text
3.1. Самая ранняя дата выдачи удостоверения | 2000-09-10
```

### 3.2. Последняя дата владения Toyota Corolla

```python
def corolla_dates():
    return Ownership.objects.filter(car__model="Corolla").aggregate(
        last_start=Max("start_date"), last_end=Max("end_date")
    )
```

```text
3.2. Corolla. Последнее начало владения | 2024-01-01
Последнее завершение владения | 2023-12-31
```

При расчёте `Max("end_date")` учитываются только завершённые периоды.

### 3.3. Количество автомобилей у каждого водителя

```python
def cars_per_driver():
    return Owner.objects.annotate(car_count=Count("cars", distinct=True)).order_by("pk")
```

| Владелец | Разных автомобилей за всё время |
| --- | ---: |
| Иванов Олег | 3 |
| Петрова Анна | 2 |
| Смирнов Олег | 2 |
| Кузнецова Мария | 1 |
| Волков Илья | 1 |
| Орлова Софья | 1 |

Параметр `distinct=True` исключает повторный подсчёт одной машины у одного владельца, даже если он приобретал её несколько раз.

### 3.4. Количество автомобилей каждой марки

```python
def cars_per_brand():
    return Car.objects.values("brand").annotate(car_count=Count("pk")).order_by("brand")
```

| Марка | Количество |
| --- | ---: |
| Kia | 2 |
| Skoda | 1 |
| Toyota | 3 |

Смена владельца не влияет на количество автомобилей в группе.

### 3.5. Сортировка владельцев по дате выдачи удостоверения

```python
def drivers_by_issue_date():
    return (
        Owner.objects.annotate(issued=Min("licenses__issue_date"))
        .order_by("issued", "pk")
        .distinct()
    )
```

| Дата выдачи | Владелец |
| --- | --- |
| 2000-09-10 | Смирнов Олег |
| 2003-04-15 | Иванов Олег |
| 2009-06-22 | Петрова Анна |
| 2012-02-14 | Кузнецова Мария |
| 2015-05-30 | Волков Илья |
| 2019-08-03 | Орлова Софья |

Связь `licenses` ведёт от владельца к его удостоверениям. Если у человека их несколько, `Min` выбирает первую дату выдачи. При равных датах порядок определяется по ID.
