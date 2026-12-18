from datetime import date
from secrets import token_urlsafe

from django.core.management.base import BaseCommand
from django.db import transaction

from project_first_app.models import Car, CarOwner, DrivingLicense, Ownership


class Command(BaseCommand):
    help = "Добавить вымышленных автовладельцев, автомобили и периоды владения."

    @transaction.atomic
    def handle(self, *args, **options):
        owners = []
        for index, (first_name, last_name) in enumerate((
            ("Илья", "Смирнов"), ("Вера", "Никитина"), ("Олег", "Петров"),
            ("Анна", "Иванова"), ("Роман", "Кузнецов"), ("Елена", "Лебедева"),
        ), start=1):
            owner, created = CarOwner.objects.get_or_create(
                username=f"practice_owner{index}",
                defaults={
                    "first_name": first_name, "last_name": last_name,
                    "birth_date": date(1990, 4, index),
                    "passport_number": f"DEMO-{index:04}",
                    "home_address": f"Учебная улица, {index}", "nationality": "русский" if index % 2 else "русская",
                },
            )
            if created:
                owner.set_password(token_urlsafe(15))
                owner.save(update_fields=["password"])
            owners.append(owner)
            DrivingLicense.objects.get_or_create(
                number=f"LICENSE-{index:04}",
                defaults={"owner": owner, "category": DrivingLicense.Category.B, "issued_on": date(2013, 5, index)},
            )

        cars = []
        for index, (brand, model, color) in enumerate((
            ("Toyota", "Corolla", "белый"), ("Kia", "Rio", "серый"),
            ("Lada", "Vesta", "синий"), ("Hyundai", "Solaris", "чёрный"),
            ("Skoda", "Rapid", "белый"), ("Renault", "Logan", "синий"),
            ("Volkswagen", "Polo", "красный"),
        ), start=1):
            car, _ = Car.objects.get_or_create(
                license_plate=f"У{index:03}АВ78",
                defaults={"brand": brand, "model": model, "color": color},
            )
            cars.append(car)

        periods = [
            (owners[0], cars[0:3], date(2019, 1, 1), date(2022, 1, 1)),
            (owners[1], cars[1:4], date(2022, 1, 1), None),
            (owners[2], [cars[4]], date(2023, 1, 1), None),
            (owners[3], [cars[5]], date(2023, 1, 1), None),
            (owners[4], [cars[6]], date(2023, 1, 1), None),
            (owners[5], [cars[0]], date(2024, 1, 1), None),
        ]
        for owner, vehicles, started, ended in periods:
            for car in vehicles:
                period = Ownership.objects.filter(owner=owner, car=car, started_on=started).first()
                if period is None:
                    period = Ownership(owner=owner, car=car, started_on=started, ended_on=ended)
                    period.full_clean()
                    period.save()

        self.stdout.write(self.style.SUCCESS("Демонстрационные данные реестра готовы."))
