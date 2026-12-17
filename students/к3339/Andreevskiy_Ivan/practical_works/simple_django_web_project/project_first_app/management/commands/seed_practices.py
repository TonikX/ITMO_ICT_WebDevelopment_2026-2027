"""Учебные данные. Дополнительные записи создаются POST-запросами к формам."""
from datetime import date
import secrets
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.test import Client
from django.urls import reverse
from project_first_app.models import CarOwner, Car, Ownership, DrivingLicense


class Command(BaseCommand):
    help = 'Создать демонстрационные данные практик 2.1–2.3 (повторный запуск безопасен)'

    @transaction.atomic
    def handle(self, *args, **options):
        credentials = settings.BASE_DIR / 'demo_credentials.txt'
        admin = CarOwner.objects.filter(username='practice_admin').first()
        if admin is None:
            password = secrets.token_urlsafe(18)
            admin = CarOwner.objects.create_superuser('practice_admin', 'admin@example.test', password)
            credentials.touch(mode=0o600)
            credentials.write_text(f'Логин: practice_admin\nПароль: {password}\n')
        client = Client()
        client.force_login(admin)
        owners = []
        # Первые двое — исходные владельцы; ещё шестеро — через FBV-форму.
        for i in range(1, 9):
            username = f'practice_owner_{i}'
            data = dict(username=username, first_name=f'Имя{i}', last_name=f'Владелец{i}',
                        email=f'owner{i}@example.test', birth_date='1995-01-15',
                        passport_number=f'0000{i:06d}', home_address=f'Учебная улица, {i}',
                        nationality='Учебные данные')
            if not CarOwner.objects.filter(username=username).exists():
                password = secrets.token_urlsafe(18)
                if i <= 2:
                    CarOwner.objects.create_user(password=password, **data)
                else:
                    response = client.post(reverse('owner_create'), dict(data, password1=password, password2=password))
                    if response.status_code != 302:
                        raise CommandError(f'Форма владельца {i}: {response.context and response.context["form"].errors}')
            owners.append(CarOwner.objects.get(username=username))
        cars = []
        for i in range(1, 8):
            data = dict(registration_number=f'A{i:03d}AA78', brand='Lada', model_name=f'Учебная {i}', color='Синий')
            if not Car.objects.filter(registration_number=data['registration_number']).exists():
                if i <= 4:
                    Car.objects.create(**data)
                else:
                    response = client.post(reverse('car_create'), data)
                    if response.status_code != 302:
                        raise CommandError(f'Не удалось создать автомобиль {i} через форму')
            cars.append(Car.objects.get(registration_number=data['registration_number']))
        # Оба исходных владельца связаны с тремя автомобилями; периоды не пересекаются.
        for owner, selected, year in [(owners[0], cars[:3], 2020), (owners[1], cars[1:4], 2021)]:
            for car in selected:
                if not Ownership.objects.filter(owner=owner, car=car).exists():
                    item = Ownership(owner=owner, car=car, start_date=date(year, 1, 1), end_date=date(year+1, 1, 1))
                    item.full_clean()
                    item.save()
        for i, owner in enumerate(owners[:2], 1):
            DrivingLicense.objects.get_or_create(number=f'000000000{i}', defaults=dict(owner=owner, category='B', issued_on=date(2019, 1, 1)))
        self.stdout.write(self.style.SUCCESS('Готово: 8 владельцев, 7 автомобилей, 6 владений, 2 удостоверения.'))
        self.stdout.write(f'Данные входа администратора: {credentials}')
