from io import StringIO

from django.core.management import call_command
from django.test import TestCase

from .models import Car, CarOwner, DrivingLicense, Ownership


class QueryTests(TestCase):
    def test_repeat(self):
        for _ in range(2):
            output = StringIO()
            call_command("practice31", stdout=output)
            self.assertEqual([m.objects.count() for m in (
                CarOwner, Car, DrivingLicense, Ownership)], [6, 6, 6, 8])
            for value in ["Анна Котова: 3", "2004-05-01", "2015, 1, 1",
                          "'Toyota', 'total': 3", "С 2010 года: Олег Миронов"]:
                self.assertIn(value, output.getvalue())
