from datetime import datetime
from typing import Any

from django.core.management.base import BaseCommand
from django.db.models import QuerySet
from django.utils.timezone import localtime

from project_first_app.models import Car, CarOwner, DrivingLicense, Ownership
from project_first_app.queries import answers, fill_owners


class Command(BaseCommand):
    def handle(self, *args: Any, **options: Any) -> None:
        fill_owners()
        for model in [CarOwner, DrivingLicense, Car, Ownership]:
            self.stdout.write(f"{model.__name__} ({model.objects.count()})")
            for item in model.objects.all():
                line = f"{item.pk}. {item}"
                if isinstance(item, Ownership):
                    end = (
                        localtime(item.end_date).year
                        if item.end_date
                        else "по настоящее время"
                    )
                    line += (
                        f" с {localtime(item.start_date).year} до {end}"
                        if item.end_date
                        else f" с {localtime(item.start_date).year} {end}"
                    )
                self.stdout.write(line)
        for label, value in answers().items():
            if isinstance(value, QuerySet):
                value = ", ".join(str(entry) for entry in value)
            if isinstance(value, datetime):
                value = localtime(value).strftime("%d.%m.%Y")
            self.stdout.write(f"{label} → {value}")
