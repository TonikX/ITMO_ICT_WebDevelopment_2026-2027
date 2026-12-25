# Практика 3.1 — Django ORM

Условие: [Практическое занятие №3.1](https://docs.google.com/document/d/1jB8EYOWk-bbjB6sLr1s7dOmLYRC9Z5jIV6xIpnigdvY/edit).
Исходный код запросов находится в `project_first_app/exercises.py`.

## Задание 1. Создание объектов

Команда воспроизводит создание данных и печатает все объекты и результаты:

```sh
.venv/bin/python manage.py run_orm_exercises
```

Созданы шесть автовладельцев, шесть удостоверений, шесть автомобилей и восемь
периодов владения. У первого владельца три разных автомобиля за разные периоды,
у остальных — по одному. Периоды владения одним автомобилем не пересекаются.
Автомобили связываются через явную модель `Ownership` с заполненными датами.

Пример конструкции вставки из реализованной функции:

```python
owner, created = User.objects.get_or_create(
    username="owner_1",
    defaults={
        "first_name": "Олег",
        "last_name": "Иванов",
        "birth_date": date(1981, 3, 10),
        "passport_number": "4000000001",
        "address": "Учебная улица, 1",
        "nationality": "Россия",
    },
)
car, _ = Car.objects.get_or_create(
    plate_number="А101АА78",
    defaults={"brand": "Toyota", "model_name": "Camry", "color": "Красный"},
)
DriverLicense.objects.get_or_create(
    number="7800000001",
    defaults={"owner": owner, "category": "B", "issue_date": date(2008, 6, 1)},
)
Ownership.objects.get_or_create(
    owner=owner,
    car=car,
    start_date=date(2012, 1, 1),
    defaults={"end_date": date(2024, 1, 1)},
)
```

Полный цикл в функции `seed_owners()` создаёт остальные записи. При первом
создании пароль пользователя делается непригодным для входа. Повторный запуск
на неизменённой учебной базе не дублирует данные.

[Полный реальный вывод объектов и запросов на чистой PostgreSQL](orm-results.json).
Числовые ID зависят от последовательностей конкретной базы.

## Задание 2. Фильтрация

```python
from project_first_app.models import Car, DriverLicense, Ownership, User

# Автомобили Toyota.
Car.objects.filter(brand="Toyota")

# Водители с именем Олег.
User.objects.filter(first_name="Олег")

# Выбранный владелец и его удостоверение по ID; результат — объект модели.
owner = User.objects.filter(username__startswith="owner_").order_by("pk").first()
license_for_owner = DriverLicense.objects.filter(owner_id=owner.pk).order_by("pk").first()

# Владельцы красных автомобилей без дублей.
User.objects.filter(cars__color="Красный").distinct()

# Владение началось в 2010 году.
User.objects.filter(ownership__start_date__year=2010).distinct()
```

| Запрос | Результат на учебных данных |
|---|---|
| Toyota | Camry, Corolla |
| Имя Олег | `owner_1`, `owner_3` |
| Удостоверение выбранного `owner_1` | Объект `DriverLicense`, номер `7800000001` |
| Красные автомобили | `owner_1`, `owner_3` |
| Начало владения в 2010 году | `owner_1` |

В выражениях `ownership` и `driverlicense` используется штатное обратное имя
запроса ForeignKey Django. Менеджеры экземпляра имеют имена `ownership_set`
и `driverlicense_set`. Обратное отношение автомобилей задано явно как `cars`.

## Задание 3. Агрегация и аннотация

```python
from django.db.models import Count, Max, Min

# Самая ранняя дата выдачи удостоверения.
DriverLicense.objects.aggregate(oldest=Min("issue_date"))

# Последние даты начала и окончания владения выбранной моделью.
Ownership.objects.filter(car__model_name="Camry").aggregate(
    latest_start=Max("start_date"), latest_end=Max("end_date")
)

# Количество различных автомобилей каждого водителя.
User.objects.filter(username__startswith="owner_").annotate(
    car_count=Count("cars", distinct=True)
).order_by("username")

# Количество автомобилей по маркам.
Car.objects.values("brand").annotate(car_count=Count("id")).order_by("brand")

# Владельцы по первой дате выдачи удостоверения, без повторов.
User.objects.filter(driverlicense__isnull=False).annotate(
    first_license=Min("driverlicense__issue_date")
).order_by("first_license", "pk").distinct()
```

Результаты: самое старое удостоверение выдано **01.06.2008**. Для Camry
последнее начало владения — **01.01.2012**, окончание — **01.01.2024**.
`Max` не учитывает NULL: продолжающееся владение не превращается в дату окончания.
Количество машин владельцев: **3, 1, 1, 1, 1, 1**. Toyota — две машины;
Audi, BMW, Ford и Lada — по одной. Порядок выдачи удостоверений:
`owner_1` … `owner_6`, годы 2008 … 2013.
