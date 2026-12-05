from datetime import date
from django.db.models import Min, Max, Count
from project_first_app.models import CarOwner, Car, Ownership, DrivingLicense

cars = []
for i in range(6):
    car, created = Car.objects.get_or_create(
        registration=f"A{i:03d}AA",
        defaults={
            "brand": "Toyota" if i % 2 == 0 else "Lada",
            "model": f"Model{i}",
            "color": "red" if i % 2 == 0 else "blue",
        },
    )
    cars.append(car)

for i in range(7):
    owner, created = CarOwner.objects.get_or_create(
        username=f"owner{i + 1}",
        defaults={
            "first_name": "Олег" if i % 2 == 0 else "Иван",
            "last_name": f"Иванов{i + 1}",
            "birthday": date(1980 + i, 1, 1),
            "passport": f"123456{i:04d}",
            "home_address": "Санкт-Петербург",
            "nationality": "Русский",
        },
    )
    if created:
        owner.set_password("Study2026pass")
        owner.save()
    DrivingLicense.objects.get_or_create(
        owner=owner,
        defaults={
            "number": f"AB{i:06d}",
            "type": "B",
            "issued_on": date(2000 + i, 1, 1),
        },
    )
    for j in range(3 if i < 2 else 2):
        Ownership.objects.get_or_create(
            owner=owner,
            car=cars[(i + j) % 6],
            starts_on=date(2010 + 2 * i, 1, 1),
            defaults={"ends_on": date(2011 + 2 * i, 1, 1)},
        )

print("Автомобили Toyota:", list(Car.objects.filter(brand="Toyota")))
print("Владельцы с именем Олег:", list(CarOwner.objects.filter(first_name="Олег")))
owner = CarOwner.objects.get(username="owner1")
print("Удостоверение:", DrivingLicense.objects.get(owner_id=owner.id))
print(
    "Владельцы красных машин:",
    list(CarOwner.objects.filter(cars__color="red").distinct()),
)
print(
    "Владельцы с началом владения в 2010 году:",
    list(CarOwner.objects.filter(ownerships__starts_on__year=2010).distinct()),
)
print(
    "Самая ранняя дата выдачи:",
    DrivingLicense.objects.aggregate(oldest=Min("issued_on")),
)
print(
    "Самая поздняя дата начала владения Toyota:",
    Ownership.objects.filter(car__brand="Toyota").aggregate(latest=Max("starts_on")),
)
print(
    "Количество машин у владельцев:",
    list(
        CarOwner.objects.annotate(count=Count("cars", distinct=True)).values(
            "username", "count"
        )
    ),
)
print(
    "Количество машин каждой марки:",
    list(Car.objects.values("brand").annotate(count=Count("id"))),
)
print(
    "Владельцы по дате выдачи:",
    list(CarOwner.objects.order_by("license__issued_on").distinct()),
)
