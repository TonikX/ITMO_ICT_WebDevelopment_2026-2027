"""Print the inserts' resulting objects and ORM query results."""

import json

from django.core.management.base import BaseCommand

from project_first_app.exercises import query_results, seed_owners
from project_first_app.models import Car, DriverLicense, Ownership, User


class Command(BaseCommand):
    """Provide a repeatable alternative to a handwritten shell transcript."""

    help = "Создать учебные данные практики 3.1 и вывести результаты запросов."

    def handle(self, *args, **options) -> None:
        seed_owners()
        data = {
            "objects": {
                "owners": list(
                    User.objects.filter(username__startswith="owner_").values(
                        "id", "username", "first_name", "last_name"
                    )
                ),
                "cars": list(Car.objects.values()),
                "licenses": list(DriverLicense.objects.values()),
                "ownerships": list(Ownership.objects.values()),
            },
            "queries": query_results(),
        }
        self.stdout.write(json.dumps(data, ensure_ascii=False, indent=2, default=str))
