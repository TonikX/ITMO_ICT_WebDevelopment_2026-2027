# Практическая работа 3.1. Запросы Django ORM

Работа выполнена на проекте `simple_django_web_project` (приложение `project_first_app`, модели `CarOwner`, `Car`, `Ownership`, `DriverLicense` с параметрами `related_name="cars"`, `related_name="ownerships"`, `related_name="licenses"`).

Полный воспроизводимый скрипт находится в файле `students/K3341/Murashov_Nikita/practical_works/simple_django_web_project/practice_3_1.py`.

---

## Задание 1. Создание объектов

Создано 6 автовладельцев, 6 автомобилей, 6 водительских удостоверений и 11 записей в промежуточной таблице `Ownership` (по 1–3 автомобиля на каждого владельца).

```python
owner = CarOwner(username="oleg_ivanov", first_name="Олег", last_name="Иванов", birth_date=date(1988, 3, 14))
owner.set_password("practice123")
owner.save()

car = Car.objects.create(state_number="А101АА78", brand="Toyota", model="Camry", color="Красный")
DriverLicense.objects.create(owner=owner, license_number="7801001", type="B", issue_date=date(2008, 6, 15))
Ownership.objects.create(owner=owner, car=car, start_date=date(2010, 5, 1), end_date=date(2015, 5, 1))
```

Результат выполнения:
```text
Создано владельцев: 6
Создано автомобилей: 6
Создано удостоверений: 6
Создано записей о владении: 11
Владельцы: [('Иванов', 'Олег'), ('Смирнов', 'Олег'), ('Петрова', 'Анна'), ('Волков', 'Дмитрий'), ('Соколова', 'Елена'), ('Морозов', 'Сергей')]
Автомобили: ['Toyota Camry (А101АА78)', 'Toyota Corolla (В202ВВ78)', 'BMW X5 (Е303ЕЕ77)', 'Kia Rio (К404КК78)', 'Audi A4 (М505ММ16)', 'Toyota RAV4 (Н606НН77)']
```

---

## Задание 2. Фильтрация и `related_name`

```python
# 1. Все машины марки Toyota
Car.objects.filter(brand="Toyota")

# 2. Все водители с именем Олег
CarOwner.objects.filter(first_name="Олег")

# 3. Удостоверение случайного владельца по его id
owner_id = owners[0].id
DriverLicense.objects.get(owner_id=owner_id)

# 4. Владельцы красных машин (через related_name="cars" связи M2M)
CarOwner.objects.filter(cars__color="Красный").distinct()

# 5. Владельцы с началом владения в 2010 году (через related_name="ownerships")
CarOwner.objects.filter(ownerships__start_date__year=2010).distinct()
```

Результат выполнения:
```text
1) Все машины марки Toyota: [<Car: Toyota Camry (А101АА78)>, <Car: Toyota Corolla (В202ВВ78)>, <Car: Toyota RAV4 (Н606НН77)>]
2) Водители с именем Олег: [<CarOwner: Олег Иванов>, <CarOwner: Олег Смирнов>]
3) Удостоверение владельца id=1 (Олег Иванов): 7801001 (B)
4) Владельцы красных машин: [<CarOwner: Олег Иванов>, <CarOwner: Анна Петрова>, <CarOwner: Сергей Морозов>]
5) Владельцы с началом владения в 2010 году: [<CarOwner: Олег Иванов>, <CarOwner: Дмитрий Волков>]
```

---

## Задание 3. Агрегация, аннотация и сортировка

```python
# 1. Дата выдачи самого старшего удостоверения
DriverLicense.objects.aggregate(oldest_issue_date=Min("issue_date"))

# 2. Самая поздняя дата начала владения моделью Camry
Ownership.objects.filter(car__model="Camry").aggregate(latest_start_date=Max("start_date"))

# 3. Количество машин для каждого водителя
CarOwner.objects.filter(is_superuser=False).annotate(cars_count=Count("cars", distinct=True))

# 4. Количество машин каждой марки
Car.objects.values("brand").annotate(total=Count("id")).order_by("-total", "brand")

# 5. Автовладельцы, отсортированные по дате выдачи удостоверения
CarOwner.objects.filter(licenses__isnull=False).order_by("licenses__issue_date").distinct()
```

Результат выполнения:
```text
1) Дата выдачи самого старшего удостоверения: {'oldest_issue_date': datetime.date(2005, 3, 20)}
2) Самая поздняя дата начала владения моделью Camry: {'latest_start_date': datetime.date(2019, 4, 20)}
3) Количество машин для каждого водителя: [('Иванов', 'Олег', 2), ('Смирнов', 'Олег', 1), ('Петрова', 'Анна', 2), ('Волков', 'Дмитрий', 3), ('Соколова', 'Елена', 1), ('Морозов', 'Сергей', 2)]
4) Количество машин каждой марки: [{'brand': 'Toyota', 'total': 3}, {'brand': 'Audi', 'total': 1}, {'brand': 'BMW', 'total': 1}, {'brand': 'Kia', 'total': 1}]
5) Автовладельцы, отсортированные по дате выдачи удостоверения: [('Дмитрий Волков', '2005-03-20'), ('Олег Иванов', '2008-06-15'), ('Сергей Морозов', '2009-08-05'), ('Елена Соколова', '2011-11-12'), ('Олег Смирнов', '2012-04-10'), ('Анна Петрова', '2016-09-01')]
```
