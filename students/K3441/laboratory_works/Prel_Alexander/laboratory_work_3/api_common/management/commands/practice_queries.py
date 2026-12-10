import json
from django.conf import settings
from django.core.management.base import BaseCommand
from django.core.serializers.json import DjangoJSONEncoder
from django.db.models import Min, Max, Count
from project_first_app.models import User, Car, DriverLicense, Ownership
from api_common.practice_data import seed_practice


class Command(BaseCommand):
    help = "Практика 3.1: выполнить запросы ORM, вывести объекты и сохранить протокол MkDocs"

    def handle(self, *args, **options):
        seed_practice()
        owners = User.objects.filter(username__startswith="orm_owner_")
        cars = Car.objects.filter(license_plate__startswith="ORM")
        licenses = DriverLicense.objects.filter(owner__in=owners)
        random_owner = owners.order_by("?").first()
        owner_id = random_owner.pk
        license_object = DriverLicense.objects.get(owner_id=owner_id)
        items = [
            (
                "Созданные владельцы",
                "User.objects.filter(username__startswith='orm_owner_')",
                list(owners.values("id", "first_name", "last_name")),
            ),
            (
                "Созданные автомобили",
                "Car.objects.filter(license_plate__startswith='ORM')",
                list(cars.values("id", "brand", "model_name", "color")),
            ),
            (
                "Удостоверения",
                "DriverLicense.objects.filter(owner__in=owners)",
                list(licenses.values("owner_id", "number", "issued_at")),
            ),
            (
                "Ассоциативная сущность",
                "Ownership.objects.filter(owner__in=owners)",
                list(
                    Ownership.objects.filter(owner__in=owners).values(
                        "owner_id", "car_id", "start_date", "end_date"
                    )
                ),
            ),
            (
                "Машины Toyota",
                "cars.filter(brand='Toyota')",
                list(cars.filter(brand="Toyota").values("license_plate", "model_name")),
            ),
            (
                "Водители Олег",
                "owners.filter(first_name='Олег')",
                list(owners.filter(first_name="Олег").values("id", "first_name", "last_name")),
            ),
            (
                "Удостоверение случайного владельца",
                "owner_id = owners.order_by('?').first().pk\nlicense_object = DriverLicense.objects.get(owner_id=owner_id)",
                {
                    "owner_id": owner_id,
                    "object_class": type(license_object).__name__,
                    "object": str(license_object),
                    "issued_at": license_object.issued_at,
                },
            ),
            (
                "Владельцы красных машин",
                "owners.filter(cars__color='Красный').distinct()",
                list(owners.filter(cars__color="Красный").distinct().values("id", "first_name")),
            ),
            (
                "Начало владения в 2010",
                "owners.filter(ownerships__start_date__year=2010).distinct()",
                list(
                    owners.filter(ownerships__start_date__year=2010)
                    .distinct()
                    .values("id", "first_name")
                ),
            ),
            (
                "Самое старое удостоверение",
                "licenses.aggregate(oldest=Min('issued_at'))",
                licenses.aggregate(oldest=Min("issued_at")),
            ),
            (
                "Самая поздняя дата владения Corolla",
                "Ownership.objects.filter(car__model_name='Corolla', owner__in=owners).aggregate(latest_start=Max('start_date'), latest_end=Max('end_date'))",
                Ownership.objects.filter(car__model_name="Corolla", owner__in=owners).aggregate(
                    latest_start=Max("start_date"), latest_end=Max("end_date")
                ),
            ),
            (
                "Количество машин у владельца",
                "owners.annotate(car_count=Count('cars', distinct=True))",
                list(
                    owners.annotate(car_count=Count("cars", distinct=True)).values(
                        "id", "first_name", "car_count"
                    )
                ),
            ),
            (
                "Количество машин каждой марки",
                "cars.order_by().values('brand').annotate(car_count=Count('id')).order_by('brand')",
                list(
                    cars.order_by()
                    .values("brand")
                    .annotate(car_count=Count("id"))
                    .order_by("brand")
                ),
            ),
            (
                "Владельцы по выдаче удостоверения без повторов",
                "owners.annotate(first_license=Min('driver_licenses__issued_at')).order_by('first_license', 'pk').distinct()",
                list(
                    owners.annotate(first_license=Min("driver_licenses__issued_at"))
                    .order_by("first_license", "pk")
                    .distinct()
                    .values("id", "first_name", "first_license")
                ),
            ),
        ]
        parts = [
            "# Практика 3.1: фактические результаты ORM\n\nПрель Александр · К3441. "
            "Использованы модели `project_first_app` из ЛР2 и отдельная база ЛР3. Данные ЛР2 не изменяются. "
            "Команда: `python3 tools/lr3.py practice`.\n\n"
        ]
        for title, query, result in items:
            serialized = json.dumps(result, cls=DjangoJSONEncoder, ensure_ascii=False, indent=2)
            self.stdout.write(title + "\n" + query + "\n" + serialized + "\n")
            parts.append(
                "## {}\n\n```python\n{}\n```\n\n```json\n{}\n```\n\n".format(
                    title, query, serialized
                )
            )
        target = settings.BASE_DIR / "docs/practice_queries.md"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("".join(parts), encoding="utf-8")
        self.stdout.write(self.style.SUCCESS("Протокол сохранён: " + str(target)))
