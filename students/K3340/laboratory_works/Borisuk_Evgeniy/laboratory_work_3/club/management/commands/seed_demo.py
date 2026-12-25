"""Create a repeatable demonstration catalog without public credentials."""

from datetime import time
from decimal import Decimal

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from accounts.models import User
from club.models import BilliardType, OpeningHours, Table, Tariff
from club.services import lock_catalog, save_catalog


class Command(BaseCommand):
    help = "Учебный каталог: 3 стола, 600 RUB/час, ежедневно 10:00–23:00."

    def add_arguments(self, parser):
        parser.add_argument("--admin-username", required=True)

    @transaction.atomic
    def handle(self, *args, **options):
        if not User.objects.filter(
            username=options["admin_username"], is_staff=True, is_active=True
        ).exists():
            raise CommandError("Сначала создайте администратора через createsuperuser.")
        lock_catalog()
        tariff, _ = Tariff.objects.get_or_create(
            code="DEMO_V1", defaults={"name": "Учебный", "hourly_price": Decimal("600.00")}
        )
        if not tariff.is_active or tariff.hourly_price != 600:
            raise CommandError("DEMO_V1 отличается от учебного тарифа.")
        for number, name in [(1, "Пул"), (2, "Пул"), (3, "Снукер")]:
            discipline, _ = BilliardType.objects.get_or_create(name=name)
            table, _ = Table.objects.get_or_create(
                number=number, defaults={"billiard_type": discipline, "tariff": tariff}
            )
            if table.billiard_type != discipline or table.tariff != tariff or not table.is_active:
                raise CommandError(f"Стол №{number} уже существует с другими настройками.")
        for hours in OpeningHours.objects.all():
            save_catalog(hours, {"is_closed": False, "opens_at": time(10), "closes_at": time(23)})
        self.stdout.write(self.help)
