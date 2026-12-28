from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import datetime
from project_first_app.models import Owner, Car, Ownership, License


class Command(BaseCommand):
    def handle(self, **options):
        def date(year):
            return timezone.make_aware(datetime(year, 1, 1))

        for i, (name, surname) in enumerate([("Анна", "Северова"), ("Иван", "Юдин")]):
            person, new = Owner.objects.get_or_create(
                username=f"owner{i}",
                defaults=dict(
                    first_name=name, last_name=surname, birth=f"199{i}-01-01"
                ),
            )
            if new:
                person.set_unusable_password()
                person.save()
            License.objects.get_or_create(
                owner=person,
                number=f"000011111{i}",
                defaults=dict(category="B", issued=date(2018)),
            )
            for n, brand in enumerate(["Kia", "BMW", "Lada", "Audi"]):
                car, _ = Car.objects.get_or_create(
                    plate=f"А00{n}АА78",
                    defaults=dict(
                        brand=brand,
                        model=["Rio", "X3", "Vesta", "A4"][n],
                        color="Синий",
                    ),
                )
                Ownership.objects.get_or_create(
                    owner=person,
                    car=car,
                    start=date(2020 + i * 2),
                    defaults=dict(end=date(2022) if i == 0 else None),
                )

        from project_first_app.forms import OwnerForm, CarForm
        from secrets import token_urlsafe

        for i, name in enumerate(["Дарья", "Роман", "Антон", "Ольга"]):
            username = f"demo{i}"
            if not Owner.objects.filter(username=username).exists():
                pwd = token_urlsafe(16)
                form = OwnerForm(
                    dict(
                        username=username,
                        first_name=name,
                        last_name=["Петрова", "Соколов", "Орлов", "Белова"][i],
                        birth="1995-02-01",
                        password1=pwd,
                        password2=pwd,
                    )
                )
                if not form.is_valid():
                    raise ValueError(form.errors)
                form.save()
        for i, (brand, model) in enumerate(
            [("Ford", "Focus"), ("Honda", "Civic"), ("Skoda", "Rapid")]
        ):
            plate = f"К00{i}КК78"
            if not Car.objects.filter(plate=plate).exists():
                form = CarForm(
                    dict(plate=plate, brand=brand, model=model, color="Белый")
                )
                if not form.is_valid():
                    raise ValueError(form.errors)
                form.save()
