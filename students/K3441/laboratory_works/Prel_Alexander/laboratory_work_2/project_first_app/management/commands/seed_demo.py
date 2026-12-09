"""Повторяемая локальная демонстрация: начальные записи проходят формы admin/сайта."""

from datetime import datetime
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.test import Client
from django.utils import timezone
from project_first_app.models import User, Car, Ownership, DriverLicense


class Command(BaseCommand):
    help = "Создать вымышленные данные через формы практик; существующие записи не менять"

    @transaction.atomic
    def handle(self, *args, **options):
        admin, created = User.objects.get_or_create(
            username="admin",
            defaults={
                "first_name": "Администратор",
                "last_name": "Демо",
                "is_staff": True,
                "is_superuser": True,
            },
        )
        if created:
            admin.set_password("DemoAdmin!2026")
            admin.save()
        if not admin.is_superuser:
            raise CommandError("Имя admin уже занято обычным пользователем; данные не изменены.")
        student, created = User.objects.get_or_create(
            username="student", defaults={"first_name": "Студент", "last_name": "Демо"}
        )
        if created:
            student.set_password("DemoStudent!2026")
            student.save()
        client = Client()
        client.force_login(admin)

        def submit(path, data):
            response = client.post(path, data)
            if response.status_code != 302:
                context = getattr(response, "context_data", {}) or {}
                form = context.get("form") or getattr(context.get("adminform"), "form", None)
                raise CommandError(
                    "Форма {} не принята ({}): {}".format(
                        path, response.status_code, form.errors if form else ""
                    )
                )

        owners = []
        names = [
            ("Иван", "Примеров"),
            ("Мария", "Учебная"),
            ("Павел", "Макетов"),
            ("Анна", "Тестовая"),
            ("Олег", "Условный"),
            ("Вера", "Демонстрационная"),
        ]
        # Номера стабильны для уже созданных записей. Три исходных владельца, затем три через FBV.
        for number in (1, 2, 6, 3, 4, 5):
            first, last = names[number - 1]
            username = "owner_demo_{}".format(number)
            if not User.objects.filter(username=username).exists():
                data = {
                    "username": username,
                    "password1": "MapleGarden!2026",
                    "password2": "MapleGarden!2026",
                    "first_name": first,
                    "last_name": last,
                    "birth_date": "1995-05-15",
                    "passport_number": "DEMO-{:04}".format(number),
                    "home_address": "Учебный город, дом {}".format(number),
                    "nationality": "Учебные данные",
                    "is_car_owner": "on",
                    "_save": "Сохранить",
                }
                path = (
                    "/admin/project_first_app/user/add/"
                    if number in (1, 2, 6)
                    else "/practice/owners/create/"
                )
                submit(path, data)
            owners.append(User.objects.get(username=username))
        cars = []
        for number, (brand, model, color) in enumerate(
            [
                ("Lada", "Vesta", "Белый"),
                ("Toyota", "Corolla", "Синий"),
                ("Kia", "Rio", "Серый"),
                ("Skoda", "Octavia", "Белый"),
                ("Renault", "Logan", "Красный"),
                ("Hyundai", "Solaris", "Серый"),
                ("Volkswagen", "Polo", "Синий"),
            ],
            1,
        ):
            plate = "ДЕМО{:03}".format(number)
            if not Car.objects.filter(license_plate=plate).exists():
                path = (
                    "/admin/project_first_app/car/add/" if number <= 4 else "/practice/cars/create/"
                )
                submit(
                    path,
                    {
                        "license_plate": plate,
                        "brand": brand,
                        "model_name": model,
                        "color": color,
                        "_save": "Сохранить",
                    },
                )
            cars.append(Car.objects.get(license_plate=plate))
        # Два владельца имеют по три автомобиля. Общие машины переданы последовательно.
        for owner, indexes, start, end in [
            (owners[0], [0, 1, 2], "2020-01-01", "2022-01-01"),
            (owners[1], [1, 2, 3], "2022-01-01", "2024-01-01"),
        ]:
            for index in indexes:
                if not Ownership.objects.filter(owner=owner, car=cars[index]).exists():
                    submit(
                        "/admin/project_first_app/ownership/add/",
                        {
                            "owner": owner.pk,
                            "car": cars[index].pk,
                            "start_date_0": start,
                            "start_date_1": "12:00:00",
                            "end_date_0": end,
                            "end_date_1": "12:00:00",
                            "_save": "Сохранить",
                        },
                    )
        for owner in owners:
            number = int(owner.username.rsplit("_", 1)[1])
            DriverLicense.objects.get_or_create(
                number="DEMO{:06}".format(number),
                defaults={
                    "owner": owner,
                    "category": "B",
                    "issued_at": timezone.make_aware(datetime(2015, 6, 1, 12)),
                },
            )
        self.stdout.write(
            self.style.SUCCESS(
                "Практики: 3 владельца + 4 машины через Django Admin; ещё 3 + 3 через формы сайта."
            )
        )
        self.stdout.write(
            "Локальные демо-аккаунты: admin / DemoAdmin!2026; student / DemoStudent!2026"
        )
