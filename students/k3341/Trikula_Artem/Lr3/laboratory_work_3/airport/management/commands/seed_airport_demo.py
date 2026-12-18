"""Подготовка воспроизводимых данных для примеров Swagger"""

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import IntegrityError, connection, transaction
from django.db.models import AutoField, BigAutoField

from airport.demo_data import (
    DELETE_ID,
    DELETE_KEYS,
    DEMO_DB,
    DEMO_ID,
    DEMO_LOGIN,
    DEMO_START,
    DEMO_USER_ID,
    RECORDS,
    SECOND_ID,
    THIRD_ID,
)
from airport.urls import RESOURCES

EXTRA_RECORDS = {
    "companies": [
        (
            SECOND_ID,
            {"name": "Запасная компания", "short_name": "Запас", "inn": "9001000002"},
        )
    ],
    "airports": [
        (SECOND_ID, {"name": "Шереметьево", "city": "Москва"}),
        (THIRD_ID, {"name": "Стригино", "city": "Нижний Новгород"}),
        (DELETE_ID, {"name": "Запасной аэродром", "city": "Псков"}),
    ],
    "aircraft": [(None, DELETE_KEYS["aircraft"])],
    "booking-orders": [(DELETE_ID, {})],
    "aircraft-models": [(SECOND_ID, {"model": "Демо-200"})],
    "employees": [
        (SECOND_ID, {"full_name": "Борис Демонстрационный"}),
        (THIRD_ID, {"full_name": "Вера Демонстрационная"}),
    ],
    "crew-members": [(None, {"employee": THIRD_ID, "crew_role": "copilot"})],
    "crews": [(DELETE_ID, {"name": "Запасной экипаж"})],
    "flights": [(None, {"flight_number": "DEMO-102"})],
    "flight-seats": [
        (SECOND_ID, {"label": "1B", "status": "occupied"}),
        (THIRD_ID, {"label": "1C"}),
    ],
    "job-positions": [(DELETE_ID, {"name": "Запасная должность"})],
    "passengers": [(DELETE_ID, {"full_name": "Запасной пассажир"})],
    "passenger-passports": [(DELETE_ID, {"number": "900105"})],
    "routes": [(DELETE_ID, {"departure_time": "12:00:00", "arrival_time": "14:00:00"})],
    "ticket-offices": [(None, DELETE_KEYS["ticket-offices"])],
    "tickets": [(SECOND_ID, {"seat": SECOND_ID}), (DELETE_ID, {})],
    "services": [(SECOND_ID, {"name": "Выбор питания"})],
}

SEED_OVERRIDES = {
    "employees": {"company": DEMO_ID},
    "flights": {"actual_departure": DEMO_START, "status": "departed"},
}

RESOURCE_MODELS = {resource: model for resource, model, _, _, _ in RESOURCES}


def ensure_record(model, number, payload):
    """Создаёт учебную запись или проверяет соответствие существующей"""
    fields = {
        model._meta.get_field(name).attname: value for name, value in payload.items()
    }
    key = model._meta.pk
    if isinstance(key, (AutoField, BigAutoField)):
        lookup = {key.attname: number}
    elif hasattr(key, "fields"):
        lookup = {field.attname: fields.pop(field.attname) for field in key.fields}
    else:
        lookup = {key.attname: fields.pop(key.attname)}
    instance, created = model.objects.get_or_create(defaults=fields, **lookup)
    if created:
        return
    for field in model._meta.concrete_fields:
        if field.attname in fields:
            converter = field.target_field if field.is_relation else field
            if getattr(instance, field.attname) != converter.to_python(
                fields[field.attname]
            ):
                raise CommandError(f"Конфликт учебной записи {model.__name__} {lookup}")


class Command(BaseCommand):
    """Заполняет выделенную базу учебными примерами аэропорта"""

    help = "Подготовить данные для Swagger UI в базе lr3_airport_demo"

    def handle(self, *args, **options):
        if (
            connection.vendor != "postgresql"
            or connection.settings_dict["NAME"] != DEMO_DB
        ):
            raise CommandError(f"Выберите выделенную PostgreSQL-базу {DEMO_DB}")
        try:
            with transaction.atomic():
                self.seed()
        except IntegrityError as error:
            raise CommandError("Данные конфликтуют с учебными записями") from error
        self.stdout.write(self.style.SUCCESS("Учебные данные аэропорта готовы"))

    def seed(self):
        """Создаёт записи в порядке зависимостей и синхронизирует последовательности"""
        with connection.cursor() as cursor:
            cursor.execute("SELECT pg_advisory_xact_lock(%s)", [315_9001])

        for resource, payload in RECORDS.items():
            model = RESOURCE_MODELS[resource]
            ensure_record(model, DEMO_ID, payload | SEED_OVERRIDES.get(resource, {}))
            for number, overrides in EXTRA_RECORDS.get(resource, []):
                ensure_record(model, number, payload | overrides)

        users = get_user_model().objects
        user, created = users.get_or_create(
            pk=DEMO_USER_ID,
            defaults={
                "username": DEMO_LOGIN["username"],
                "email": "airport-demo@example.test",
            },
        )
        if created:
            user.set_password(DEMO_LOGIN["password"])
            user.save(update_fields=["password"])
        elif (
            user.username != DEMO_LOGIN["username"]
            or not user.check_password(DEMO_LOGIN["password"])
            or not user.is_active
        ):
            raise CommandError("Учётная запись airport_demo занята")

        # Сдвигать последовательности только вперёд после всех проверок
        with connection.cursor() as cursor:
            for model in (*RESOURCE_MODELS.values(), get_user_model()):
                key = model._meta.pk
                if not isinstance(key, (AutoField, BigAutoField)):
                    continue
                cursor.execute(
                    "SELECT pg_get_serial_sequence(%s, %s)",
                    [model._meta.db_table, key.column],
                )
                sequence = cursor.fetchone()[0]
                last_pk = (
                    model.objects.order_by("-pk").values_list("pk", flat=True).first()
                )
                cursor.execute(
                    "SELECT setval(%s, GREATEST(%s, pg_sequence_last_value(%s)))",
                    [sequence, last_pk, sequence],
                )
