from datetime import datetime, time, timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from flights.models import Flight


class Command(BaseCommand):
    help = "Добавить 16 учебных рейсов для проверки табло и пагинации."

    def handle(self, *args, **options):
        airports = ["Казань (KZN)", "Сочи (AER)", "Екатеринбург (SVX)", "Москва (SVO)"]
        home = "Санкт-Петербург (LED)"
        date = timezone.localdate() + timedelta(days=1)
        start = timezone.make_aware(datetime.combine(date, time(7, 0)))
        created = 0
        for index in range(16):
            arrival = index % 2 == 1
            airport = airports[index // 2 % len(airports)]
            departure_at = start + timedelta(minutes=45 * index)
            _, new = Flight.objects.get_or_create(
                number=f"SL{301 + index}",
                defaults={
                    "airline": "Северная линия" if index < 12 else "Балтийские авиалинии",
                    "origin": airport if arrival else home,
                    "destination": home if arrival else airport,
                    "departure_at": departure_at,
                    "arrival_at": departure_at + timedelta(hours=2),
                    "direction": Flight.Direction.ARRIVAL if arrival else Flight.Direction.DEPARTURE,
                    "gate": f"{'B' if arrival else 'A'}{index % 6 + 1}",
                },
            )
            created += new
        self.stdout.write(self.style.SUCCESS(f"Добавлено рейсов: {created}."))
