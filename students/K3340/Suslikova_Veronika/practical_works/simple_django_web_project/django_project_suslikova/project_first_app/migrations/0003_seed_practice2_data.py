import datetime

from django.db import migrations


def seed_practice2_data(apps, schema_editor):
    Owner = apps.get_model("project_first_app", "Owner")
    Car = apps.get_model("project_first_app", "Car")
    Ownership = apps.get_model("project_first_app", "Ownership")
    database = schema_editor.connection.alias

    owners = [
        ("Смирнова", "Мария", datetime.datetime(1985, 3, 14, tzinfo=datetime.timezone.utc)),
        ("Иванов", "Павел", datetime.datetime(1990, 7, 22, tzinfo=datetime.timezone.utc)),
        ("Орлова", "Анна", datetime.datetime(1995, 11, 5, tzinfo=datetime.timezone.utc)),
    ]
    cars = [
        ("LAB2-001", "Toyota", "Corolla", "Белый"),
        ("LAB2-002", "Kia", "Rio", "Синий"),
        ("LAB2-003", "Skoda", "Octavia", "Серый"),
    ]

    owner_objects = []
    for surname, first_name, birth_date in owners:
        owner, _ = Owner.objects.using(database).get_or_create(
            surname=surname,
            first_name=first_name,
            defaults={"birth_date": birth_date},
        )
        owner_objects.append(owner)

    car_objects = []
    for registration_number, make, model, color in cars:
        car, _ = Car.objects.using(database).get_or_create(
            registration_number=registration_number,
            defaults={"make": make, "model": model, "color": color},
        )
        car_objects.append(car)

    start_date = datetime.datetime(2020, 1, 1, tzinfo=datetime.timezone.utc)
    for owner, car in zip(owner_objects, car_objects):
        Ownership.objects.using(database).get_or_create(
            owner_id=owner.pk,
            car_id=car.pk,
            start_date=start_date,
            defaults={"end_date": None},
        )


class Migration(migrations.Migration):
    dependencies = [
        ("project_first_app", "0002_car_owners"),
    ]

    operations = [
        migrations.RunPython(seed_practice2_data, migrations.RunPython.noop),
    ]
