from datetime import date

from django.db import transaction
from django.db.models import Count, Min, Max, F
from project_first_app.models import CarOwner, Car, Ownership, DriverLicense


@transaction.atomic
def fill_data():
    people = [
        ('Олег', 'Иванов'), ('Анна', 'Смирнова'), ('Илья', 'Соколов'),
        ('Олег', 'Петров'), ('Мария', 'Кузнецова'), ('Денис', 'Волков'),
        ('Алина', 'Орлова'),
    ]
    vehicles = [
        ('Toyota', 'Camry', 'красный'), ('Toyota', 'Corolla', 'белый'),
        ('BMW', 'X3', 'чёрный'), ('Kia', 'Rio', 'красный'),
        ('Hyundai', 'Solaris', 'серый'), ('Lada', 'Vesta', 'синий'),
    ]
    owners = []
    for i, (first, last) in enumerate(people):
        owner, created = CarOwner.objects.get_or_create(
            username=f'practice31_{i+1}', defaults={'first_name': first, 'last_name': last}
        )
        if created:
            owner.set_unusable_password()
            owner.save(update_fields=['password'])
        DriverLicense.objects.get_or_create(
            owner=owner, number=f'PR31{i+1:04}',
            defaults={'type': 'B', 'issue_date': date(2008+i, 4, 12)}
        )
        owners.append(owner)
    cars = []
    for i, (brand, model, color) in enumerate(vehicles):
        car, _ = Car.objects.get_or_create(
            number=f'PR31{i+1:03}', defaults={'brand': brand, 'model': model, 'color': color}
        )
        cars.append(car)
    # У нескольких машин были разные владельцы в разные годы.
    periods = [
        (0, 0, 2010, 2014), (0, 1, 2015, 2020),
        (1, 0, 2015, 2021), (1, 2, 2018, 2023),
        (2, 3, 2016, 2019), (3, 3, 2020, None),
        (3, 4, 2017, 2022), (4, 4, 2023, None),
        (5, 5, 2019, 2024), (6, 1, 2021, None),
        (6, 2, 2024, None), (6, 5, 2025, None),
    ]
    for o, c, start, end in periods:
        Ownership.objects.get_or_create(
            owner=owners[o], car=cars[c], start_date=date(start, 1, 1),
            defaults={'end_date': date(end, 12, 31) if end else None}
        )
    return owners[0].pk


def show(title, rows):
    print('\n' + title)
    for row in rows:
        print(row)


def run():
    owner_id = fill_data()
    show('Созданные владельцы и их автомобили:', [
        (str(o), list(o.cars.values_list('brand', 'model').distinct()))
        for o in CarOwner.objects.filter(username__startswith='practice31_')
    ])
    show('Toyota:', Car.objects.filter(brand='Toyota'))
    show('Водители по имени Олег:', CarOwner.objects.filter(first_name='Олег'))
    license_obj = DriverLicense.objects.get(owner_id=owner_id, number='PR310001')
    show(f'Удостоверение владельца {owner_id}:', [license_obj])
    show('Владельцы красных машин:', CarOwner.objects.filter(cars__color='красный').distinct())
    show('Владельцы с началом владения в 2010:', CarOwner.objects.filter(
        ownership__start_date__year=2010).distinct())
    print('\nСамое раннее удостоверение:', DriverLicense.objects.aggregate(oldest=Min('issue_date')))
    print('Последняя дата окончания владения Camry:', Ownership.objects.filter(
        car__model='Camry').aggregate(latest=Max('end_date')))
    show('Количество автомобилей по водителям:', CarOwner.objects.annotate(
        car_count=Count('cars', distinct=True)).values('username', 'car_count').order_by('username'))
    show('Количество автомобилей по маркам:', Car.objects.values('brand').annotate(
        car_count=Count('id')).order_by('brand'))
    show('Владельцы по дате выдачи удостоверения:', CarOwner.objects.annotate(
        first_license=Min('licenses__issue_date')).order_by(
        F('first_license').asc(nulls_last=True), 'id').values('username', 'first_license').distinct())


if __name__ == '__main__':
    run()
