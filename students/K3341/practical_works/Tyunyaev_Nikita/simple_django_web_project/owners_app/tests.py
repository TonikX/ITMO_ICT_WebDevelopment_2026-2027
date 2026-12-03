from datetime import date

from django.test import TestCase

from owners_app.management.commands.run_queries_3_1 import (
    execute_all_queries,
    seed_practice_3_1,
)
from owners_app.models import Car, CarOwner


class Practice31QueriesTestCase(TestCase):
    def setUp(self):
        seed_practice_3_1()

    def test_counts_created(self):
        self.assertEqual(CarOwner.objects.count(), 7)
        self.assertEqual(Car.objects.count(), 6)

    def test_queries_3_1(self):
        res = execute_all_queries()
        self.assertEqual(res["toyota_cars"].count(), 3)
        self.assertEqual(res["oleg_drivers"].count(), 2)
        self.assertIsNotNone(res["owner_license"])
        self.assertGreaterEqual(res["red_car_owners"].count(), 3)
        self.assertGreaterEqual(res["owners_since_2010"].count(), 6)
        self.assertEqual(res["oldest_license_date"]["oldest_date"], date(2004, 11, 2))
        self.assertEqual(res["latest_camry_ownership"]["latest_date"], date(2012, 5, 1))
        self.assertTrue(len(list(res["cars_per_brand"])) >= 4)
        self.assertEqual(res["owners_sorted_by_license"].count(), 7)
