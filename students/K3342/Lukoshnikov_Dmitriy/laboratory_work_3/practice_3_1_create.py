from datetime import date, datetime
from django.db import transaction
from django.utils import timezone
from django.conf import settings
from project_first_app.models import (
    CarOwner, Car, Ownership, DriverLicense
)

# Данные автовладельцев
owners_data = [
    ('Олег', 'Иванов', date(1985, 5, 12)),
    ('Александр', 'Петров', date(1990, 3, 21)),
    ('Дмитрий', 'Смирнов', date(1995, 8, 15)),
    ('Олег', 'Кузнецов', date(1988, 11, 4)),
    ('Анна', 'Попова', date(1997, 2, 17)),
    ('Максим', 'Соколов', date(1992, 7, 10)),
    ('Иван', 'Волков', date(1987, 12, 8)),
]

# Данные автомобилей
cars_data = [
    ('A101AA178', 'Toyota', 'Camry', 'Красный'),
    ('A102AA178', 'BMW', 'X5', 'Чёрный'),
    ('A103AA178', 'Toyota', 'RAV4', 'Белый'),
    ('A104AA178', 'Kia', 'Rio', 'Красный'),
    ('A105AA178', 'Hyundai', 'Solaris', 'Синий'),
    ('A106AA178', 'Volkswagen', 'Polo', 'Серый'),
]

# Номера автомобилей для каждого владельца
ownership_data = [
    (0, 0, 2010),
    (0, 1, 2020),
    (1, 2, 2015),
    (2, 0, 2018),
    (2, 3, 2019),
    (2, 4, 2021),
    (3, 3, 2010),
    (4, 4, 2020),
    (4, 5, 2022),
    (5, 1, 2017),
    (6, 2, 2012),
    (6, 5, 2023),
]

owners = []
cars = []

with transaction.atomic():

    # Проверка повторного запуска
    if Car.objects.filter(
        state_number__in=[item[0] for item in cars_data]
    ).exists():
        raise ValueError('Тестовые автомобили уже существуют')

    # Создание владельцев
    for first_name, last_name, birth_date in owners_data:
        owner = CarOwner.objects.create(
            first_name=first_name,
            last_name=last_name,
            birth_date=birth_date
        )
        owners.append(owner)

    # Создание автомобилей
    for number, brand, model_name, color in cars_data:
        car = Car.objects.create(
            state_number=number,
            brand=brand,
            model_name=model_name,
            color=color
        )
        cars.append(car)

    # Создание водительских удостоверений
    for i, owner in enumerate(owners):
        DriverLicense.objects.create(
            owner=owner,
            number=str(7810000000 + i),
            type='B',
            issue_date=date(2008 + i, 5, 10)
        )

    # Создание записей о владении
    for owner_index, car_index, year in ownership_data:
        start_date = datetime(year, 6, 1)

        if settings.USE_TZ:
            start_date = timezone.make_aware(start_date)

        Ownership.objects.create(
            owner=owners[owner_index],
            car=cars[car_index],
            start_date=start_date
        )

# Вывод результатов
print('\nСозданные автовладельцы:')

for owner in owners:
    print(owner, '| Удостоверение:', owner.licenses.first())
    print('Автомобили:', list(owner.cars.all()))

print('\nСозданные автомобили:')

for car in cars:
    print(car, '| Цвет:', car.color)

print('\nВсего записей в базе:')
print('Автовладельцы:', CarOwner.objects.count())
print('Автомобили:', Car.objects.count())
print('Удостоверения:', DriverLicense.objects.count())
print('Записи о владении:', Ownership.objects.count())
