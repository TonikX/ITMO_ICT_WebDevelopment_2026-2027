"""Практическая работа 3.1: запросы Django ORM.

Запуск:
    python manage.py practice31

Команда создаёт демонстрационные данные (6 владельцев, 6 автомобилей,
удостоверения и владения) и выполняет запросы из практических заданий
1-3. Повторный запуск не создаёт дубликаты.
"""

from datetime import date

from django.core.management.base import BaseCommand
from django.db.models import Count, Max, Min

from project_first_app.models import (
    Car,
    CarOwner,
    DriverLicense,
    Ownership,
)


class Command(BaseCommand):
    help = 'Практика 3.1: создать данные и выполнить ORM-запросы'

    def handle(self, *args, **options):
        self.stdout.write('=== Практическое задание 1: создание объектов ===')
        owners = self._seed_owners()
        cars = self._seed_cars()
        self._seed_licenses(owners)
        self._seed_ownerships(owners, cars)

        self.stdout.write(
            f'Владельцев: {CarOwner.objects.count()}, '
            f'автомобилей: {Car.objects.count()}, '
            f'удостоверений: {DriverLicense.objects.count()}, '
            f'владений: {Ownership.objects.count()}'
        )

        self.stdout.write('\n=== Практическое задание 2: фильтрация ===')

        toyota = Car.objects.filter(brand='toyota')
        self.stdout.write('Автомобили Toyota:')
        for car in toyota:
            self.stdout.write(f'  {car}')

        olegs = CarOwner.objects.filter(first_name='Олег')
        self.stdout.write('Владельцы с именем Олег:')
        for owner in olegs:
            self.stdout.write(f'  {owner} (id={owner.id})')

        if olegs.exists():
            owner_id = olegs.first().id
            owner = CarOwner.objects.get(id=owner_id)
            license_obj = owner.license
            self.stdout.write(
                f'Удостоверение владельца id={owner_id}: {license_obj}'
            )

        red_owners = CarOwner.objects.filter(cars__color='red').distinct()
        self.stdout.write('Владельцы красных автомобилей:')
        for owner in red_owners:
            self.stdout.write(f'  {owner}')

        owners_2010 = CarOwner.objects.filter(
            ownerships__start_date__year=2010,
        ).distinct()
        self.stdout.write('Владельцы, чьё владение началось в 2010 году:')
        for owner in owners_2010:
            self.stdout.write(f'  {owner}')

        self.stdout.write('\n=== Практическое задание 3: агрегация ===')

        earliest = DriverLicense.objects.aggregate(
            earliest_issue=Min('issue_date'),
        )['earliest_issue']
        self.stdout.write(f'Самая ранняя дата выдачи удостоверения: {earliest}')

        latest_camry = Ownership.objects.filter(
            car__model_name='Camry',
        ).aggregate(latest_start=Max('start_date'))['latest_start']
        self.stdout.write(
            f'Самая поздняя дата владения Toyota Camry: {latest_camry}'
        )

        self.stdout.write('Количество автомобилей у каждого владельца:')
        per_owner = CarOwner.objects.annotate(
            cars_count=Count('cars', distinct=True),
        ).order_by('last_name')
        for owner in per_owner:
            self.stdout.write(f'  {owner}: {owner.cars_count}')

        self.stdout.write('Количество автомобилей каждой марки:')
        per_brand = Car.objects.values('brand').annotate(
            cars_count=Count('id'),
        ).order_by('-cars_count')
        for row in per_brand:
            self.stdout.write(f"  {row['brand']}: {row['cars_count']}")

        self.stdout.write('Владельцы, отсортированные по дате удостоверения:')
        by_license = CarOwner.objects.filter(
            license__isnull=False,
        ).order_by('license__issue_date').distinct()
        for owner in by_license:
            self.stdout.write(
                f'  {owner}: {owner.license.issue_date}'
            )

        self.stdout.write(self.style.SUCCESS('\nПрактика 3.1 выполнена.'))

    def _seed_owners(self):
        data = [
            ('Олег', 'Иванов', '4500 100001', 'Москва', 'RU'),
            ('Анна', 'Смирнова', '4500 100002', 'Санкт-Петербург', 'RU'),
            ('Пётр', 'Кузнецов', '4500 100003', 'Казань', 'RU'),
            ('Мария', 'Волкова', '4500 100004', 'Новосибирск', 'RU'),
            ('Сергей', 'Соколов', '4500 100005', 'Екатеринбург', 'RU'),
            ('Елена', 'Морозова', '4500 100006', 'Москва', 'RU'),
        ]
        owners = []
        for first_name, last_name, passport, city, nationality in data:
            owner, _ = CarOwner.objects.get_or_create(
                passport_number=passport,
                defaults={
                    'first_name': first_name,
                    'last_name': last_name,
                    'home_address': city,
                    'nationality': nationality,
                },
            )
            owners.append(owner)
        return owners

    def _seed_cars(self):
        data = [
            ('toyota', 'Camry', 'А001АА77', 2015, 'red'),
            ('toyota', 'Corolla', 'А002АА77', 2018, 'white'),
            ('bmw', 'X5', 'А003АА77', 2010, 'black'),
            ('lada', 'Vesta', 'А004АА77', 2020, 'blue'),
            ('kia', 'Rio', 'А005АА77', 2012, 'grey'),
            ('ford', 'Focus', 'А006АА77', 2016, 'red'),
        ]
        cars = []
        for brand, model_name, state_number, year, color in data:
            car, _ = Car.objects.get_or_create(
                state_number=state_number,
                defaults={
                    'brand': brand,
                    'model_name': model_name,
                    'year': year,
                    'color': color,
                },
            )
            cars.append(car)
        return cars

    def _seed_licenses(self, owners):
        issue_dates = [
            date(2005, 3, 1), date(2010, 6, 15), date(2012, 9, 10),
            date(2015, 1, 20), date(2018, 4, 5), date(2022, 11, 30),
        ]
        for owner, issue_date in zip(owners, issue_dates):
            DriverLicense.objects.get_or_create(
                owner=owner,
                defaults={
                    'number': f'LIC-{owner.id:04d}',
                    'category': 'B',
                    'issue_date': issue_date,
                },
            )

    def _seed_ownerships(self, owners, cars):
        data = [
            (owners[0], cars[0], date(2010, 5, 1), None),
            (owners[0], cars[1], date(2021, 2, 1), None),
            (owners[1], cars[2], date(2015, 8, 20), date(2022, 1, 10)),
            (owners[2], cars[3], date(2020, 3, 15), None),
            (owners[3], cars[4], date(2012, 7, 1), None),
            (owners[4], cars[5], date(2016, 9, 12), None),
            (owners[5], cars[0], date(2019, 4, 1), None),
        ]
        for owner, car, start_date, end_date in data:
            Ownership.objects.get_or_create(
                owner=owner,
                car=car,
                start_date=start_date,
                defaults={'end_date': end_date},
            )
