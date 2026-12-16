from datetime import date

from django.test import TestCase

from practice_3_1 import results, seed, sorted_owners
from .models import Car, CarOwner, DriverLicense, Ownership


class PracticeQueriesTests(TestCase):
    def test_seed_and_queries(self):
        seed()
        seed()
        self.assertEqual([m.objects.count() for m in (CarOwner, Car, DriverLicense, Ownership)], [6, 6, 6, 10])
        rows = results()
        self.assertEqual(rows["Владельцы красных машин"], "Олег, Анна, Вера")
        self.assertEqual(rows["Начало владения с 2010"], "Иван, Анна, Лев, Вера")
        self.assertEqual(rows["Первое удостоверение"], date(2000, 6, 1))
        self.assertEqual(rows["Последнее начало владения Camry"], date(2013, 1, 1))
        self.assertIn("Toyota 2", rows["Машин по маркам"])
        self.assertIn("Олег 3", rows["Машин у владельцев"])
        owner = CarOwner.objects.get(first_name="Олег")
        DriverLicense.objects.create(owner=owner, issue_date=date(2015, 1, 1), number="2", type="C")
        self.assertEqual([o.first_name for o in sorted_owners()], ["Олег", "Ирина", "Иван", "Анна", "Лев", "Вера"])
