from io import StringIO

from django.core.management import call_command
from django.db.models import Count
from django.test import TestCase

from .models import Car, CarOwner, DrivingLicense, Ownership
from .queries import practice_queries


class Practice31Tests(TestCase):
    def test_seed_and_all_queries(self):
        output = StringIO()
        call_command("practice31", stdout=output)
        self.assertEqual(CarOwner.objects.count(), 7)
        self.assertEqual(Car.objects.count(), 6)
        self.assertEqual(DrivingLicense.objects.count(), 7)
        self.assertEqual(Ownership.objects.count(), 13)
        self.assertTrue(
            all(1 <= n <= 3 for n in CarOwner.objects.annotate(n=Count("cars")).values_list("n", flat=True))
        )
        results = practice_queries()
        self.assertEqual(len(results), 10)
        self.assertEqual(len(results["2.1 Машины Toyota"]), 2)
        self.assertEqual(results["3.1 Самая ранняя выдача удостоверения"]["oldest"].year, 2000)
        self.assertEqual(len(results["2.5 Начало владения в 2010"]), 1)
        self.assertTrue(results["3.2 Самая поздняя дата владения Camry"]["latest"])
        for car in Car.objects.all():
            previous = None
            for ownership in car.ownerships.order_by("started_on"):
                if previous:
                    self.assertLessEqual(previous.ended_on, ownership.started_on)
                previous = ownership
        call_command("practice31", stdout=StringIO())
        self.assertEqual(Ownership.objects.count(), 13)
