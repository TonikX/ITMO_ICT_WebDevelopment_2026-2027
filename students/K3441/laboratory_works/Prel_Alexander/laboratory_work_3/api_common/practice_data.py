from datetime import date, datetime
from django.db import transaction
from django.utils import timezone
from project_first_app.models import User, Car, DriverLicense, Ownership


@transaction.atomic
def seed_practice():
    owners, cars = [], []
    for i, (first, last) in enumerate(
        [
            ("Олег", "Примеров"),
            ("Анна", "Учебная"),
            ("Иван", "Макетов"),
            ("Мария", "Тестовая"),
            ("Павел", "Условный"),
            ("Вера", "Образцова"),
            ("Сергей", "Демонстрационный"),
        ]
    ):
        owner, created = User.objects.get_or_create(
            username="orm_owner_{}".format(i + 1),
            defaults={
                "first_name": first,
                "last_name": last,
                "birth_date": date(1985 + i, 5, 15),
                "is_car_owner": True,
                "passport_number": "ORM-DEMO-{}".format(i + 1),
                "home_address": "Учебный город, дом {}".format(i + 1),
                "nationality": "Учебные данные",
            },
        )
        if created:
            owner.set_unusable_password()
            owner.save()
        owners.append(owner)
        DriverLicense.objects.get_or_create(
            number="ORM{:07}".format(i + 1),
            defaults={
                "owner": owner,
                "category": "B",
                "issued_at": timezone.make_aware(datetime(2005 + i, 3, 10, 12)),
            },
        )
    for i, (brand, model, color) in enumerate(
        [
            ("Toyota", "Corolla", "Красный"),
            ("Lada", "Vesta", "Белый"),
            ("Toyota", "Camry", "Красный"),
            ("Skoda", "Octavia", "Синий"),
            ("Volvo", "S60", "Серый"),
            ("Kia", "Rio", "Красный"),
        ]
    ):
        cars.append(
            Car.objects.get_or_create(
                license_plate="ORM{:03}".format(i + 1),
                defaults={"brand": brand, "model_name": model, "color": color},
            )[0]
        )
    for i, owner in enumerate(owners):
        for car in [cars[i % 6], cars[(i + 1) % 6]]:
            Ownership.objects.get_or_create(
                owner=owner,
                car=car,
                defaults={
                    "start_date": timezone.make_aware(datetime(2010 + i, 1, 1, 12)),
                    "end_date": timezone.make_aware(datetime(2011 + i, 1, 1, 12)),
                },
            )
    return owners, cars
