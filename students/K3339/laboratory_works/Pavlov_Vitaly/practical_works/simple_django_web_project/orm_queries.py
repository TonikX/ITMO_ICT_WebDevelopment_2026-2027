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
