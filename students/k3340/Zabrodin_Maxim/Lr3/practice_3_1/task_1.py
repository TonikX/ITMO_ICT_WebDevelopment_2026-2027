from django.contrib.auth.hashers import make_password
from django.utils import timezone

from project_first_app.models import Car, CarOwner, DriverLicense, Ownership

cars_data = [
    ("А731АА178", "Toyota", "Camry", "белый"),
    ("В732ВВ178", "Kia", "Rio", "красный"),
    ("Е733ЕЕ178", "Hyundai", "Solaris", "синий"),
    ("К734КК178", "Nissan", "Qashqai", "чёрный"),
    ("М735ММ178", "Lada", "Vesta", "красный"),
]

owners_data = [
    ("ivan", "Иван", "Петров", [0]),
    ("anna", "Анна", "Соколова", [0, 1]),
    ("oleg", "Олег", "Морозов", [2]),
    ("maria", "Мария", "Волкова", [1, 3]),
    ("pavel", "Павел", "Кузнецов", [0, 2, 4]),
    ("elena", "Елена", "Орлова", [4]),
]

cars = []
for number, brand, model, color in cars_data:
    car, _ = Car.objects.get_or_create(
        registration_number=number,
        defaults={"brand": brand, "model": model, "color": color},
    )
    cars.append(car)

now = timezone.now()

for index, (login, first_name, last_name, car_indexes) in enumerate(
    owners_data, start=1
):
    owner, _ = CarOwner.objects.get_or_create(
        username=f"practice31_{login}",
        defaults={
            "first_name": first_name,
            "last_name": last_name,
            "password": make_password(None),
        },
    )
    driver_license, _ = DriverLicense.objects.get_or_create(
        owner=owner,
        number=f"31{index:08d}",
        defaults={"license_type": "B", "issue_date": now},
    )

    for car_index in car_indexes:
        Ownership.objects.get_or_create(
            owner=owner,
            car=cars[car_index],
            defaults={"start_date": now},
        )

    print(owner, driver_license.number, list(owner.car_set.all()))

print("Владельцев в наборе:", len(owners_data))
print("Машин в наборе:", len(cars))
