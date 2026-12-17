from datetime import date

from django.core.management.base import BaseCommand
from django.db.models import Count, Max, Min

from project_first_app.models import Car, CarOwner, DriverLicense, Ownership


class Command(BaseCommand):
    help = 'Данные и запросы практики 3.1'

    def handle(self, *args, **options):
        names = [
            ('Олег', 'Иванов'), ('Анна', 'Петрова'), ('Илья', 'Соколов'),
            ('Мария', 'Волкова'), ('Денис', 'Крылов'), ('Ольга', 'Миронова'),
            ('Павел', 'Фёдоров'),
        ]
        cars = [
            ('Toyota', 'Corolla', 'красный'), ('Lada', 'Vesta', 'белый'),
            ('Kia', 'Rio', 'синий'), ('Toyota', 'Camry', 'чёрный'),
            ('Skoda', 'Rapid', 'серый'), ('Lada', 'Granta', 'зелёный'),
        ]

        for number, (brand, model, color) in enumerate(cars, 1):
            Car.objects.get_or_create(
                plate=f'ПР3-{number:03}',
                defaults={'brand': brand, 'model': model, 'color': color},
            )

        for number, (first, last) in enumerate(names, 1):
            owner, created = CarOwner.objects.get_or_create(
                username=f'practice3_{number}',
                defaults={
                    'first_name': first, 'last_name': last,
                    'birth_date': date(1990 + number, 1, 1),
                    'passport_number': f'УЧЕБНЫЙ-{number:03}',
                },
            )
            if created:
                owner.set_unusable_password()
                owner.save(update_fields=['password'])
            DriverLicense.objects.get_or_create(
                number=f'PR3{number:07}',
                defaults={'owner': owner, 'category': 'B', 'issue_date': date(2010 + number, 2, 1)},
            )
            for index in ((number - 1) % 6, number % 6):
                car = Car.objects.get(plate=f'ПР3-{index + 1:03}')
                Ownership.objects.get_or_create(
                    owner=owner, car=car, start_date=date(2010 + number, 1, 1),
                    defaults={'end_date': date(2011 + number, 1, 1)},
                )

        demo_owners = CarOwner.objects.filter(username__startswith='practice3_')
        demo_cars = Car.objects.filter(plate__startswith='ПР3-')
        self.stdout.write(f'Создано владельцев: {demo_owners.count()}, автомобилей: {demo_cars.count()}.')

        self.stdout.write('Toyota: ' + ', '.join(demo_cars.filter(brand='Toyota').values_list('plate', flat=True)))
        self.stdout.write('Водители по имени Олег: ' + ', '.join(demo_owners.filter(first_name='Олег').values_list('username', flat=True)))
        owner = demo_owners.get(username='practice3_1')
        license_ = DriverLicense.objects.get(owner_id=owner.id)
        self.stdout.write(f'Удостоверение владельца {owner.id}: {license_.number}')
        self.stdout.write('Владельцы красных машин: ' + ', '.join(
            demo_owners.filter(cars__color='красный').distinct().values_list('username', flat=True)
        ))
        self.stdout.write('Владение с 2011 года: ' + ', '.join(
            demo_owners.filter(ownerships__start_date__year=2011).distinct().values_list('username', flat=True)
        ))

        oldest = DriverLicense.objects.filter(owner__in=demo_owners).aggregate(date=Min('issue_date'))['date']
        latest = Ownership.objects.filter(
            car__in=demo_cars, car__model='Corolla'
        ).aggregate(date=Max('end_date'))['date']
        self.stdout.write(f'Самое старое удостоверение: {oldest}')
        self.stdout.write(f'Последняя дата владения Corolla: {latest}')
        self.stdout.write('Количество автомобилей по владельцам:')
        for row in demo_owners.annotate(total=Count('cars', distinct=True)).values('username', 'total').order_by('username'):
            self.stdout.write(f"  {row['username']}: {row['total']}")
        self.stdout.write('Количество автомобилей по маркам:')
        for row in demo_cars.order_by('brand').values('brand').annotate(total=Count('id')):
            self.stdout.write(f"  {row['brand']}: {row['total']}")
        self.stdout.write('Владельцы по дате выдачи удостоверения: ' + ', '.join(
            demo_owners.order_by('licenses__issue_date', 'pk').distinct().values_list('username', flat=True)
        ))
