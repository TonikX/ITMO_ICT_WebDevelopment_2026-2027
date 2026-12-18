from datetime import date
from django.core.management.base import BaseCommand
from django.db import transaction
from django.db.models import Count, Min, Max
from practice_31.models import CarOwner, Car, DriverLicense, Ownership


class Command(BaseCommand):
    help = 'Практика 3.1: создание объектов, фильтрация и агрегация.'

    @transaction.atomic
    def handle(self, *args, **options):
        self.stdout.write('Задание 1. Создание объектов')
        people = [('Олег', 'Иванов'), ('Александр', 'Петров'), ('Дмитрий', 'Сидоров'),
                  ('Олег', 'Смирнов'), ('Максим', 'Волков'), ('Андрей', 'Соколов')]
        cars_data = [('Toyota', 'Camry', 'красный'), ('Toyota', 'Corolla', 'белый'),
                     ('BMW', 'X3', 'чёрный'), ('Hyundai', 'Solaris', 'красный'), ('Kia', 'Rio', 'синий')]
        cars = [Car.objects.get_or_create(registration_number=f'PR31-{i+1}', defaults={'brand': brand, 'model': model, 'color': color})[0]
                for i, (brand, model, color) in enumerate(cars_data)]
        owners = []
        for i, (first, last) in enumerate(people):
            license = DriverLicense.objects.filter(number=f'PR31-L{i+1}').first()
            if license:
                owner = license.owner
            else:
                owner = CarOwner(first_name=first, last_name=last, birth_date=date(1985+i, 3, 10))
                owner.save()
                DriverLicense.objects.create(owner=owner, number=f'PR31-L{i+1}', issue_date=date(2008+i, 5, 15))
            owners.append(owner)
        associations = [(0, 0, 2010), (0, 1, 2014), (1, 2, 2011), (2, 0, 2016), (2, 3, 2010),
                        (3, 4, 2013), (4, 1, 2015), (4, 2, 2017), (4, 4, 2018), (5, 3, 2012)]
        for owner_idx, car_idx, year in associations:
            Ownership.objects.get_or_create(owner=owners[owner_idx], car=cars[car_idx], start_date=date(year, 8, 15))
        self.stdout.write(str(list(Car.objects.all())))
        for owner in CarOwner.objects.all():
            self.stdout.write(f'{owner}: {owner.license}; {list(owner.cars.all())}')

        self.stdout.write('\nЗадание 2. Фильтрация')
        self.stdout.write(f'1. Toyota: {list(Car.objects.filter(brand="Toyota"))}')
        self.stdout.write(f'2. Олег: {list(CarOwner.objects.filter(first_name="Олег"))}')
        owner_id = owners[0].pk
        self.stdout.write(f'3. Удостоверение владельца {owner_id}: {DriverLicense.objects.get(owner_id=owner_id)}')
        self.stdout.write(f'4. Владельцы красных авто: {list(CarOwner.objects.filter(cars__color="красный").distinct())}')
        self.stdout.write(f'5. Владельцы с началом владения в 2010: {list(CarOwner.objects.filter(ownerships__start_date__year=2010).distinct())}')

        self.stdout.write('\nЗадание 3. Агрегация')
        self.stdout.write(f'1. Старейшее удостоверение: {DriverLicense.objects.aggregate(oldest_date=Min("issue_date"))}')
        self.stdout.write(f'2. Последнее начало владения Camry: {Ownership.objects.filter(car__model="Camry").aggregate(latest_date=Max("start_date"))}')
        for owner in CarOwner.objects.annotate(car_count=Count('cars', distinct=True)).order_by('id'):
            self.stdout.write(f'3. {owner}: {owner.car_count}')
        self.stdout.write(f'4. Машины по маркам: {list(Car.objects.values("brand").annotate(car_count=Count("id")).order_by("brand"))}')
        for owner in CarOwner.objects.order_by('license__issue_date').distinct():
            self.stdout.write(f'5. {owner}: {owner.license.issue_date}')
