from datetime import datetime

from django.contrib.auth import get_user_model
from django.db import transaction
from django.utils import timezone

from project_first_app.models import Car, DriverLicense, Owner, Ownership


User = get_user_model()

usernames = [
    'orm_practice_01', 'orm_practice_02', 'orm_practice_03',
    'orm_practice_04', 'orm_practice_05', 'orm_practice_06', 'orm_practice_07',
]
passport_numbers = [
    'ORM-PASSPORT-01', 'ORM-PASSPORT-02', 'ORM-PASSPORT-03',
    'ORM-PASSPORT-04', 'ORM-PASSPORT-05', 'ORM-PASSPORT-06', 'ORM-PASSPORT-07',
]
plate_numbers = [
    'У101ОР178', 'У102ОР178', 'У103ОР178',
    'У104ОР178', 'У105ОР178', 'У106ОР178',
]
license_numbers = [
    'ORM0000001', 'ORM0000002', 'ORM0000003', 'ORM0000004',
    'ORM0000005', 'ORM0000006', 'ORM0000007',
]

print('Количество записей до выполнения:')
for model in (User, Owner, Car, DriverLicense, Ownership):
    print(model.__name__, model.objects.count())

with transaction.atomic():
    data_exists = False
    if User.objects.filter(username__in=usernames).exists():
        data_exists = True
    if Owner.objects.filter(passport_number__in=passport_numbers).exists():
        data_exists = True
    if Car.objects.filter(plate_number__in=plate_numbers).exists():
        data_exists = True
    if DriverLicense.objects.filter(license_number__in=license_numbers).exists():
        data_exists = True

    if data_exists:
        print('Набор уже добавлен или найден конфликт логинов и номеров.')
        print('Новые записи не созданы. Существующие данные не изменены.')
    else:
        user1 = User.objects.create_user(
            username='orm_practice_01', password=None,
            last_name='Иванов', first_name='Сергей',
        )
        user2 = User.objects.create_user(
            username='orm_practice_02', password=None,
            last_name='Иванов', first_name='Николай',
        )
        user3 = User.objects.create_user(
            username='orm_practice_03', password=None,
            last_name='Сафин', first_name='Тимур',
        )
        user4 = User.objects.create_user(
            username='orm_practice_04', password=None,
            last_name='Петрова', first_name='Анна',
        )
        user5 = User.objects.create_user(
            username='orm_practice_05', password=None,
            last_name='Саркисян', first_name='Армен',
        )
        user6 = User.objects.create_user(
            username='orm_practice_06', password=None,
            last_name='Нурланов', first_name='Данияр',
        )
        user7 = User.objects.create_user(
            username='orm_practice_07', password=None,
            last_name='Ковалев', first_name='Павел',
        )

        owner1 = Owner.objects.create(
            user=user1,
            birth_date=timezone.make_aware(datetime(1985, 2, 10)),
            passport_number='ORM-PASSPORT-01',
            address='Учебный город, ул. Примерная, д. 1',
            nationality='русская',
        )
        owner2 = Owner.objects.create(
            user=user2,
            birth_date=timezone.make_aware(datetime(1988, 7, 22)),
            passport_number='ORM-PASSPORT-02',
            address='Учебный город, ул. Примерная, д. 2',
            nationality='русская',
        )
        owner3 = Owner.objects.create(
            user=user3,
            birth_date=timezone.make_aware(datetime(1990, 11, 5)),
            passport_number='ORM-PASSPORT-03',
            address='Учебный город, ул. Примерная, д. 3',
            nationality='татарская',
        )
        owner4 = Owner.objects.create(
            user=user4,
            birth_date=timezone.make_aware(datetime(1992, 4, 18)),
            passport_number='ORM-PASSPORT-04',
            address='Учебный город, ул. Примерная, д. 4',
            nationality='русская',
        )
        owner5 = Owner.objects.create(
            user=user5,
            birth_date=timezone.make_aware(datetime(1987, 9, 30)),
            passport_number='ORM-PASSPORT-05',
            address='Учебный город, ул. Примерная, д. 5',
            nationality='армянская',
        )
        owner6 = Owner.objects.create(
            user=user6,
            birth_date=timezone.make_aware(datetime(1994, 1, 12)),
            passport_number='ORM-PASSPORT-06',
            address='Учебный город, ул. Примерная, д. 67',
            nationality='казахская',
        )
        owner7 = Owner.objects.create(
            user=user7,
            birth_date=timezone.make_aware(datetime(1989, 6, 25)),
            passport_number='ORM-PASSPORT-07',
            address='Учебный город, ул. Примерная, д. 7',
            nationality='белорусская',
        )

        car1 = Car.objects.create(
            plate_number='У101ОР178', brand='Toyota', model='Corolla', color='Red',
        )
        car2 = Car.objects.create(
            plate_number='У102ОР178', brand='Toyota', model='RAV4', color='Black',
        )
        car3 = Car.objects.create(
            plate_number='У103ОР178', brand='Ford', model='Focus', color='White',
        )
        car4 = Car.objects.create(
            plate_number='У104ОР178', brand='Kia', model='Sportage', color='Red',
        )
        car5 = Car.objects.create(
            plate_number='У105ОР178', brand='Renault', model='Logan', color='Blue',
        )
        car6 = Car.objects.create(
            plate_number='У106ОР178', brand='Hyundai', model='Tucson', color='White',
        )

        license1 = DriverLicense.objects.create(
            owner=owner1, license_number='ORM0000001', license_type='B',
            issue_date=timezone.make_aware(datetime(2005, 6, 15)),
        )
        license2 = DriverLicense.objects.create(
            owner=owner2, license_number='ORM0000002', license_type='C',
            issue_date=timezone.make_aware(datetime(2008, 8, 15)),
        )
        license3 = DriverLicense.objects.create(
            owner=owner3, license_number='ORM0000003', license_type='B',
            issue_date=timezone.make_aware(datetime(2009, 12, 10)),
        )
        license4 = DriverLicense.objects.create(
            owner=owner4, license_number='ORM0000004', license_type='B',
            issue_date=timezone.make_aware(datetime(2011, 7, 4)),
        )
        license5 = DriverLicense.objects.create(
            owner=owner5, license_number='ORM0000005', license_type='BC',
            issue_date=timezone.make_aware(datetime(2008, 12, 1)),
        )
        license6 = DriverLicense.objects.create(
            owner=owner6, license_number='ORM0000006', license_type='C',
            issue_date=timezone.make_aware(datetime(2013, 6, 25)),
        )
        license7 = DriverLicense.objects.create(
            owner=owner7, license_number='ORM0000007', license_type='BC',
            issue_date=timezone.make_aware(datetime(2010, 8, 19)),
        )

        ownership1 = Ownership.objects.create(
            owner=owner1, car=car1,
            start_date=timezone.make_aware(datetime(2010, 1, 1)),
            end_date=timezone.make_aware(datetime(2010, 12, 31)),
        )
        ownership2 = Ownership.objects.create(
            owner=owner1, car=car2,
            start_date=timezone.make_aware(datetime(2011, 1, 1)),
            end_date=timezone.make_aware(datetime(2011, 12, 31)),
        )
        ownership3 = Ownership.objects.create(
            owner=owner1, car=car3,
            start_date=timezone.make_aware(datetime(2012, 1, 1)),
            end_date=timezone.make_aware(datetime(2012, 12, 31)),
        )

        ownership4 = Ownership.objects.create(
            owner=owner2, car=car1,
            start_date=timezone.make_aware(datetime(2011, 2, 1)),
            end_date=timezone.make_aware(datetime(2013, 1, 31)),
        )
        ownership5 = Ownership.objects.create(
            owner=owner2, car=car4,
            start_date=timezone.make_aware(datetime(2013, 2, 1)),
            end_date=timezone.make_aware(datetime(2014, 12, 31)),
        )

        ownership6 = Ownership.objects.create(
            owner=owner3, car=car2,
            start_date=timezone.make_aware(datetime(2012, 2, 1)),
            end_date=timezone.make_aware(datetime(2014, 1, 31)),
        )

        ownership7 = Ownership.objects.create(
            owner=owner4, car=car3,
            start_date=timezone.make_aware(datetime(2013, 3, 1)),
            end_date=timezone.make_aware(datetime(2015, 2, 28)),
        )
        ownership8 = Ownership.objects.create(
            owner=owner4, car=car4,
            start_date=timezone.make_aware(datetime(2015, 3, 1)),
            end_date=timezone.make_aware(datetime(2017, 2, 28)),
        )
        ownership9 = Ownership.objects.create(
            owner=owner4, car=car5,
            start_date=timezone.make_aware(datetime(2017, 3, 1)),
            end_date=timezone.make_aware(datetime(2019, 2, 28)),
        )

        ownership10 = Ownership.objects.create(
            owner=owner5, car=car1,
            start_date=timezone.make_aware(datetime(2016, 4, 1)),
            end_date=timezone.make_aware(datetime(2018, 3, 31)),
        )
        ownership11 = Ownership.objects.create(
            owner=owner5, car=car6,
            start_date=timezone.make_aware(datetime(2018, 4, 1)),
            end_date=None,
        )

        ownership12 = Ownership.objects.create(
            owner=owner6, car=car2,
            start_date=timezone.make_aware(datetime(2020, 5, 1)),
            end_date=None,
        )

        ownership13 = Ownership.objects.create(
            owner=owner7, car=car5,
            start_date=timezone.make_aware(datetime(2021, 6, 1)),
            end_date=timezone.make_aware(datetime(2023, 5, 31)),
        )
        ownership14 = Ownership.objects.create(
            owner=owner7, car=car3,
            start_date=timezone.make_aware(datetime(2023, 6, 1)),
            end_date=None,
        )

        new_users = User.objects.filter(username__in=usernames)
        new_owners = Owner.objects.filter(user__username__in=usernames).order_by('id')
        new_cars = Car.objects.filter(plate_number__in=plate_numbers).order_by('id')
        new_licenses = DriverLicense.objects.filter(license_number__in=license_numbers).order_by('id')
        new_ownerships = Ownership.objects.filter(owner__in=new_owners).order_by('id')

        print('\n Новые автовладельцы:')
        for owner in new_owners:
            print(
                f'ID: {owner.id}; логин: {owner.user.username}; '
                f'фамилия: {owner.user.last_name}; имя: {owner.user.first_name}; '
                f'дата рождения: {owner.birth_date.date()}'
            )

        print('\n Новые автомобили:')
        for car in new_cars:
            print(
                f'ID: {car.id}; номер: {car.plate_number}; '
                f'марка: {car.brand}; модель: {car.model}; цвет: {car.color}'
            )

        print('\n Новые водительские удостоверения:')
        for license in new_licenses:
            print(
                f'Владелец: {license.owner}; номер: {license.license_number}; '
                f'тип: {license.license_type}; дата выдачи: {license.issue_date.date()}'
            )

        print('\n Новые записи о владении: ')
        for ownership in new_ownerships:
            if ownership.end_date is None:
                end_date_text = 'продолжается'
            else:
                end_date_text = ownership.end_date.date()
            print(
                f'Владелец: {ownership.owner}; автомобиль: {ownership.car}; '
                f'начало: {ownership.start_date.date()}; окончание: {end_date_text}'
            )

        print('\n Автомобили каждого нового владельца: ')
        for owner in new_owners:
            print(f'{owner.user.username}: {owner}')
            for car in owner.cars.all():
                print(f'  {car.plate_number}: {car.brand} {car.model}')

        print('\n Количество созданных объектов:')
        print('User:', new_users.count())
        print('Owner:', new_owners.count())
        print('Car:', new_cars.count())
        print('DriverLicense:', new_licenses.count())
        print('Ownership:', new_ownerships.count())
