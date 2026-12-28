from django.db import transaction

from .models import Car, DriverLicense, Owner, Ownership

# Фамилия, имя, дата рождения, номер удостоверения и дата выдачи.
DRIVERS = [
    ("Иванов", "Олег", "1984-03-12", "7800000001", "2003-04-15"),
    ("Петрова", "Анна", "1989-05-04", "7800000002", "2009-06-22"),
    ("Смирнов", "Олег", "1980-07-18", "7800000003", "2000-09-10"),
    ("Кузнецова", "Мария", "1992-01-21", "7800000004", "2012-02-14"),
    ("Волков", "Илья", "1995-02-28", "7800000005", "2015-05-30"),
    ("Орлова", "Софья", "1999-06-10", "7800000006", "2019-08-03"),
]

CARS = [
    ("А001АА178", "Toyota", "Corolla", "красный"),
    ("В002ВВ178", "Toyota", "Camry", "чёрный"),
    ("К003КК178", "Kia", "Rio", "красный"),
    ("М004ММ178", "Kia", "Sportage", "белый"),
    ("О005ОО178", "Skoda", "Octavia", "серый"),
    ("Т006ТТ178", "Toyota", "Corolla", "синий"),
]

# Номер удостоверения, госномер, начало и окончание владения.
PERIODS = [
    ("7800000001", "А001АА178", "2010-03-01", "2015-06-30"),
    ("7800000002", "А001АА178", "2015-07-01", "2022-05-31"),
    ("7800000006", "А001АА178", "2022-06-01", None),
    ("7800000003", "В002ВВ178", "2010-10-12", None),
    ("7800000001", "К003КК178", "2016-04-01", "2021-08-31"),
    ("7800000004", "К003КК178", "2021-09-01", None),
    ("7800000005", "М004ММ178", "2020-07-20", None),
    ("7800000002", "О005ОО178", "2018-03-15", None),
    ("7800000003", "Т006ТТ178", "2014-06-01", "2023-12-31"),
    ("7800000001", "Т006ТТ178", "2024-01-01", None),
]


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
