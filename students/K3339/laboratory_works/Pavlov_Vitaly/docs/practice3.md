# Практические работы 3.1–3.2. Django ORM и DRF

**Студент:** Павлов Виталий, группа K3339

## Практика 3.1. Запросы Django ORM

Используется проект `simple_django_web_project` из практик 2.1–2.3. Во внешние ключи добавлен
`related_name`: `ownerships` для владений и `licenses` для удостоверений. Через эти имена можно обращаться
к связанным объектам (`owner.licenses.all()`) и строить фильтры (`licenses__issue_date`).

### Задание 1. Создание объектов

Созданы шесть владельцев с удостоверениями и шесть машин, у каждого владельца от одной до трёх машин.
Владение создаётся двумя способами: напрямую через `Ownership` и методом `add()`, где даты передаются
в `through_defaults`.

`orm_create.py`

```python
# Практика 3.1, задание 1. Запуск на пустой базе: py orm_create.py
import os
from datetime import date

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_project_pavlov.settings")
django.setup()

from project_first_app.models import Car, CarOwner, DriverLicense, Ownership

owners_data = [
    ("oleg", "Олег", "Иванов", date(1985, 3, 14)),
    ("anna", "Анна", "Петрова", date(1992, 7, 2)),
    ("ivan", "Иван", "Сидоров", date(1978, 11, 23)),
    ("maria", "Мария", "Козлова", date(1995, 1, 9)),
    ("oleg2", "Олег", "Смирнов", date(1988, 5, 30)),
    ("denis", "Денис", "Волков", date(1999, 9, 17)),
]
owners = []
for username, first_name, last_name, birth_date in owners_data:
    owner = CarOwner.objects.create_user(
        username=username, password="owner12345",
        first_name=first_name, last_name=last_name, birth_date=birth_date,
    )
    owners.append(owner)

cars_data = [
    ("А001АА78", "Toyota", "Camry", "красный"),
    ("В002ВВ78", "Toyota", "Corolla", "белый"),
    ("Е003ЕЕ78", "Lada", "Vesta", "красный"),
    ("К004КК78", "BMW", "X5", "чёрный"),
    ("М005ММ78", "Kia", "Rio", "синий"),
    ("Н006НН78", "Lada", "Granta", "белый"),
]
cars = []
for state_number, brand, model, color in cars_data:
    car = Car.objects.create(state_number=state_number, brand=brand, model=model, color=color)
    cars.append(car)

licenses_data = [
    ("7800000001", "B", date(2005, 4, 20)),
    ("7800000002", "B", date(2012, 8, 15)),
    ("7800000003", "C", date(1998, 2, 10)),
    ("7800000004", "B", date(2015, 6, 1)),
    ("7800000005", "A", date(2008, 10, 5)),
    ("7800000006", "B", date(2019, 3, 25)),
]
for owner, (number, license_type, issue_date) in zip(owners, licenses_data):
    DriverLicense.objects.create(owner=owner, number=number, type=license_type, issue_date=issue_date)

# владение можно создать напрямую через промежуточную модель
Ownership.objects.create(owner=owners[0], car=cars[0], start_date=date(2010, 5, 1), end_date=date(2016, 5, 1))
Ownership.objects.create(owner=owners[0], car=cars[3], start_date=date(2016, 6, 1))
Ownership.objects.create(owner=owners[1], car=cars[1], start_date=date(2013, 1, 20))
Ownership.objects.create(owner=owners[2], car=cars[2], start_date=date(2010, 9, 12), end_date=date(2020, 1, 1))
Ownership.objects.create(owner=owners[2], car=cars[4], start_date=date(2018, 3, 3))
Ownership.objects.create(owner=owners[2], car=cars[5], start_date=date(2021, 7, 7))

# или через add(): поля промежуточной модели передаются в through_defaults
owners[3].cars.add(cars[0], through_defaults={"start_date": date(2016, 5, 2)})
owners[4].cars.add(cars[2], through_defaults={"start_date": date(2020, 1, 2)})
owners[5].cars.add(cars[1], cars[5], through_defaults={"start_date": date(2022, 4, 4)})

for owner in CarOwner.objects.all():
    print(owner, "| удостоверение:", owner.licenses.first(), "| машины:", list(owner.cars.all()))
```

Результат:

```text
Иванов Олег | удостоверение: 7800000001 | машины: [<Car: Toyota Camry (А001АА78)>, <Car: BMW X5 (К004КК78)>]
Петрова Анна | удостоверение: 7800000002 | машины: [<Car: Toyota Corolla (В002ВВ78)>]
Сидоров Иван | удостоверение: 7800000003 | машины: [<Car: Lada Vesta (Е003ЕЕ78)>, <Car: Kia Rio (М005ММ78)>, <Car: Lada Granta (Н006НН78)>]
Козлова Мария | удостоверение: 7800000004 | машины: [<Car: Toyota Camry (А001АА78)>]
Смирнов Олег | удостоверение: 7800000005 | машины: [<Car: Lada Vesta (Е003ЕЕ78)>]
Волков Денис | удостоверение: 7800000006 | машины: [<Car: Toyota Corolla (В002ВВ78)>, <Car: Lada Granta (Н006НН78)>]
```

### Задания 2 и 3. Фильтрация, агрегация и аннотация

`filter` отбирает объекты, двойное подчёркивание переходит по связи. `aggregate` возвращает одно значение
по всей выборке, `annotate` добавляет вычисленное поле каждому объекту. `distinct` убирает повторы,
которые появляются из-за соединения таблиц.

`orm_queries.py`

```python
# Практика 3.1, задания 2 и 3. Запуск после orm_create.py: py orm_queries.py
import os

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_project_pavlov.settings")
django.setup()

from django.db.models import Count, Max, Min

from project_first_app.models import Car, CarOwner, DriverLicense, Ownership

print("Задание 2")

print("2.1. Машины марки Toyota:")
print(Car.objects.filter(brand="Toyota"))

print("2.2. Водители с именем Олег:")
print(CarOwner.objects.filter(first_name="Олег"))

print("2.3. Удостоверение случайного владельца:")
owner_id = CarOwner.objects.order_by("?").first().id
print(DriverLicense.objects.get(owner_id=owner_id))

print("2.4. Владельцы красных машин:")
print(CarOwner.objects.filter(cars__color="красный").distinct())

print("2.5. Владельцы, чьё владение машиной началось в 2010 году:")
print(CarOwner.objects.filter(ownerships__start_date__year=2010).distinct())

print("Задание 3")

print("3.1. Дата выдачи самого старого удостоверения:")
print(DriverLicense.objects.aggregate(oldest=Min("issue_date")))

print("3.2. Самая поздняя дата начала владения машиной Toyota Corolla:")
print(Ownership.objects.filter(car__brand="Toyota", car__model="Corolla").aggregate(latest=Max("start_date")))

print("3.3. Количество машин у каждого водителя:")
for owner in CarOwner.objects.annotate(cars_count=Count("cars")):
    print(owner, owner.cars_count)

print("3.4. Количество машин каждой марки:")
for row in Car.objects.values("brand").annotate(count=Count("id")):
    print(row["brand"], row["count"])

print("3.5. Владельцы по дате выдачи удостоверения:")
print(CarOwner.objects.order_by("licenses__issue_date").distinct())
```

Результат (в запросе 2.3 владелец каждый раз случайный):

```text
Задание 2
2.1. Машины марки Toyota:
<QuerySet [<Car: Toyota Camry (А001АА78)>, <Car: Toyota Corolla (В002ВВ78)>]>
2.2. Водители с именем Олег:
<QuerySet [<CarOwner: Иванов Олег>, <CarOwner: Смирнов Олег>]>
2.3. Удостоверение случайного владельца:
7800000006
2.4. Владельцы красных машин:
<QuerySet [<CarOwner: Иванов Олег>, <CarOwner: Сидоров Иван>, <CarOwner: Козлова Мария>, <CarOwner: Смирнов Олег>]>
2.5. Владельцы, чьё владение машиной началось в 2010 году:
<QuerySet [<CarOwner: Иванов Олег>, <CarOwner: Сидоров Иван>]>
Задание 3
3.1. Дата выдачи самого старого удостоверения:
{'oldest': datetime.date(1998, 2, 10)}
3.2. Самая поздняя дата начала владения машиной Toyota Corolla:
{'latest': datetime.date(2022, 4, 4)}
3.3. Количество машин у каждого водителя:
Петрова Анна 1
Волков Денис 2
Сидоров Иван 3
Козлова Мария 1
Иванов Олег 2
Смирнов Олег 1
3.4. Количество машин каждой марки:
BMW 1
Kia 1
Lada 2
Toyota 2
3.5. Владельцы по дате выдачи удостоверения:
<QuerySet [<CarOwner: Сидоров Иван>, <CarOwner: Иванов Олег>, <CarOwner: Смирнов Олег>, <CarOwner: Петрова Анна>, <CarOwner: Козлова Мария>, <CarOwner: Волков Денис>]>
```

## Практика 3.2. Django REST Framework

Проект `simple_drf_project`, приложение `warriors_app`. База данных SQLite.

`models.py`

```python
from django.db import models


class Profession(models.Model):
    title = models.CharField("Название", max_length=120)
    description = models.TextField("Описание")

    def __str__(self):
        return self.title


class Skill(models.Model):
    title = models.CharField("Наименование", max_length=120)

    def __str__(self):
        return self.title


class Warrior(models.Model):
    RACES = [("s", "student"), ("d", "developer"), ("t", "teamlead")]

    race = models.CharField("Раса", max_length=1, choices=RACES)
    name = models.CharField("Имя", max_length=120)
    level = models.IntegerField("Уровень", default=0)
    skill = models.ManyToManyField(Skill, through="SkillOfWarrior", related_name="warriors", verbose_name="Умения")
    profession = models.ForeignKey(
        Profession, on_delete=models.CASCADE, null=True, blank=True, verbose_name="Профессия"
    )

    def __str__(self):
        return self.name


class SkillOfWarrior(models.Model):
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE, verbose_name="Умение")
    warrior = models.ForeignKey(Warrior, on_delete=models.CASCADE, verbose_name="Воин")
    level = models.IntegerField("Уровень освоения умения")
```

`serializers.py`

```python
from rest_framework import serializers

from .models import Profession, Skill, Warrior


class ProfessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profession
        fields = "__all__"


class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = "__all__"


class WarriorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Warrior
        fields = ["id", "name", "race", "level", "profession"]


class WarriorProfessionSerializer(serializers.ModelSerializer):
    profession = ProfessionSerializer()

    class Meta:
        model = Warrior
        fields = ["id", "name", "race", "level", "profession"]


class WarriorSkillSerializer(serializers.ModelSerializer):
    skill = SkillSerializer(many=True)

    class Meta:
        model = Warrior
        fields = ["id", "name", "race", "level", "skill"]


class WarriorDetailSerializer(serializers.ModelSerializer):
    profession = ProfessionSerializer()
    skill = SkillSerializer(many=True)

    class Meta:
        model = Warrior
        fields = ["id", "name", "race", "level", "profession", "skill"]
```

Эндпоинты умений сделаны на `APIView`, воинов — на готовых классах из `generics`.

`views.py`

```python
from rest_framework import status
from rest_framework.generics import DestroyAPIView, ListAPIView, RetrieveAPIView, UpdateAPIView
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Skill, Warrior
from .serializers import (
    SkillSerializer, WarriorDetailSerializer, WarriorProfessionSerializer, WarriorSerializer,
    WarriorSkillSerializer,
)


class SkillView(APIView):
    def get(self, request):
        skills = Skill.objects.all()
        return Response(SkillSerializer(skills, many=True).data)

    def post(self, request):
        serializer = SkillSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class WarriorProfessionListView(ListAPIView):
    # select_related делает JOIN, поэтому запрос к базе один
    queryset = Warrior.objects.select_related("profession")
    serializer_class = WarriorProfessionSerializer


class WarriorSkillListView(ListAPIView):
    queryset = Warrior.objects.prefetch_related("skill")
    serializer_class = WarriorSkillSerializer


class WarriorDetailView(RetrieveAPIView):
    queryset = Warrior.objects.all()
    serializer_class = WarriorDetailSerializer


class WarriorDeleteView(DestroyAPIView):
    queryset = Warrior.objects.all()
    serializer_class = WarriorSerializer


class WarriorUpdateView(UpdateAPIView):
    queryset = Warrior.objects.all()
    serializer_class = WarriorSerializer
```

| Метод | URL | Назначение |
|---|---|---|
| GET, POST | `/war/skills/` | список умений и добавление умения |
| GET | `/war/warriors/professions/` | все воины с профессиями |
| GET | `/war/warriors/skills/` | все воины с умениями |
| GET | `/war/warriors/{id}/` | воин с профессией и умениями |
| PUT, PATCH | `/war/warriors/{id}/update/` | изменение воина |
| DELETE | `/war/warriors/{id}/delete/` | удаление воина |

Пример ответа:

```text
GET /war/warriors/1/

200 OK
{
  "id": 1, "name": "Виталий", "race": "s", "level": 3,
  "profession": {"id": 1, "title": "Бэкендер", "description": "Пишет API"},
  "skill": [{"id": 1, "title": "Go"}, {"id": 2, "title": "Python"}]
}
```

Запуск:

```text
python manage.py migrate
python manage.py loaddata warriors
python manage.py runserver
```

## Вывод

Изучены запросы Django ORM: фильтрация по связям, `related_name`, агрегация и аннотация. На Django REST
Framework реализованы сериализаторы, в том числе вложенные, и эндпоинты на `APIView` и `generics`.
