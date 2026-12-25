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
