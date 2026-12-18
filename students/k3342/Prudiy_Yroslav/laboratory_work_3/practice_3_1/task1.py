from datetime import date

from django.db import transaction
from project_first_app.models import Car, DriverLicense, Ownership, User


cars_data = [
    ("А101АА78", "Toyota", "Camry", "красный"),
    ("В202ВВ78", "Kia", "Rio", "белый"),
    ("Е303ЕЕ78", "Toyota", "Corolla", "чёрный"),
    ("К404КК78", "Ford", "Focus", "красный"),
    ("М505ММ78", "Kia", "Sportage", "синий"),
    ("Н606НН78", "Honda", "Civic", "серый"),
]

owners_data = [
    ("Олег", "Соколов", 2010, [0, 1, 2]),
    ("Анна", "Орлова", 2012, [1]),
    ("Илья", "Волков", 2014, [2, 3]),
    ("Мария", "Смирнова", 2010, [4]),
    ("Олег", "Петров", 2016, [3, 5]),
    ("Ирина", "Белова", 2018, [5]),
]

with transaction.atomic():
    cars = []
    for plate, brand, model, color in cars_data:
        car, _ = Car.objects.get_or_create(
            license_plate=plate, brand=brand, model=model, color=color
        )
        cars.append(car)

    for number, (first, last, year, indices) in enumerate(owners_data, start=1):
        owner, created = User.objects.get_or_create(
            username=f"practice31_{number}",
            passport_number=f"DEMO31-{number}",
            defaults={
                "first_name": first,
                "last_name": last,
                "birth_date": date(1980 + number, 4, 10),
                "home_address": f"Санкт-Петербург, ул. Учебная, д. {number}",
                "nationality": "Россия",
            },
        )
        if created:
            owner.set_unusable_password()
            owner.save(update_fields=["password"])

        license_obj, _ = DriverLicense.objects.get_or_create(
            owner=owner,
            license_number=f"VU31-{number}",
            license_type=DriverLicense.LicenseType.B,
            issue_date=date(2005 + number, 3, 1),
        )
        for index in indices:
            Ownership.objects.get_or_create(
                owner=owner, car=cars[index], start_date=date(year, 6, 1)
            )

        print(owner, license_obj, sep=" | ")
        for car in owner.cars.order_by("license_plate"):
            print("  ", car)
