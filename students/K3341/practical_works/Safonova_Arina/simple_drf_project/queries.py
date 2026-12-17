from datetime import date

from django.db.models import Count, Max, Min

from project_first_app.models import Car, License, Owner, Ownership


cars = [
    ('А101АА78', 'Toyota', 'Camry', 'красный'),
    ('В202ВВ78', 'Toyota', 'Corolla', 'белый'),
    ('Е303ЕЕ78', 'Ford', 'Focus', 'синий'),
    ('К404КК78', 'Kia', 'Rio', 'красный'),
    ('М505ММ78', 'Ford', 'Fiesta', 'серый'),
    ('Н606НН78', 'Skoda', 'Octavia', 'чёрный'),
]
drivers = [
    ('Олег', 'Иванов', 2007, [(0, 2011), (1, 2012)]),
    ('Анна', 'Петрова', 2008, [(2, None)]),
    ('Иван', 'Смирнов', 2009, [(3, 2012), (4, None), (5, 2013)]),
    ('Елена', 'Волкова', 2010, [(0, None)]),
    ('Олег', 'Орлов', 2011, [(1, None), (3, None)]),
    ('Мария', 'Белова', 2012, [(5, None)]),
]


def create_data():
    vehicles = []
    for plate, brand, model, color in cars:
        car, _ = Car.objects.get_or_create(plate=plate, brand=brand, model=model, color=color)
        vehicles.append(car)
        print(car)

    for i, (first, last, year, periods) in enumerate(drivers, start=1):
        owner, _ = Owner.objects.get_or_create(
            username=f'driver{i}',
            first_name=first,
            last_name=last,
            passport=f'4000{i:06}',
            address=f'ул. Мира, {i}',
            nationality='РФ',
        )
        license_obj, _ = License.objects.get_or_create(
            owner=owner,
            number=f'7800{i:06}',
            license_type='B',
            issued_at=date(year, 5, 1),
        )
        for index, end_year in periods:
            Ownership.objects.update_or_create(
                owner=owner,
                car=vehicles[index],
                start_date=date(year + 2, 6, 1),
                defaults={'end_date': date(end_year, 5, 31) if end_year else None},
            )
        print(owner, license_obj, list(owner.cars.all()))


def filters():
    print('Toyota', list(Car.objects.filter(brand='Toyota')))
    print('Олег', list(Owner.objects.filter(first_name='Олег')))
    owner_id = Owner.objects.order_by('?').first().id
    license_obj = License.objects.get(owner_id=owner_id)
    print('Владелец и удостоверение', owner_id, license_obj)
    print('Красные машины', list(Owner.objects.filter(cars__color='красный').distinct()))
    print('Владение с 2010 года', list(Owner.objects.filter(ownerships__start_date__year=2010).distinct()))


def aggregates():
    print('Первое удостоверение', License.objects.aggregate(oldest=Min('issued_at')))
    camry = Ownership.objects.filter(car__model='Camry')
    print('Владение Camry', camry.aggregate(latest_start=Max('start_date'), latest_end=Max('end_date')))
    for driver in Owner.objects.annotate(total=Count('cars', distinct=True)).order_by('id'):
        print(driver, driver.total)
    for row in Car.objects.values('brand').annotate(total=Count('id')).order_by('brand'):
        print(row['brand'], row['total'])
    owners = Owner.objects.annotate(issued=Min('licenses__issued_at')).order_by('issued').distinct()
    for owner in owners:
        print(owner, owner.issued)


create_data()
filters()
aggregates()
