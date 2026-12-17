"""Verify dataset cardinalities and the required ORM query results."""

from datetime import date
from io import StringIO

from django.core.management import call_command
from django.db.models import Count
from django.test import TestCase

from project_first_app.exercises import query_results, seed_owners
from project_first_app.models import Car, DriverLicense, Ownership, User


class ORMExercisesTests(TestCase):
    """The command must reproduce all three tasks from a clean database."""

    @classmethod
    def setUpTestData(cls) -> None:
        seed_owners()

    def test_dataset_has_six_licensed_owners_with_one_to_three_cars_each(self) -> None:
        self.assertEqual(User.objects.count(), 6)
        self.assertEqual(Car.objects.count(), 6)
        self.assertEqual(DriverLicense.objects.count(), 6)
        self.assertEqual(Ownership.objects.count(), 8)
        for owner in User.objects.annotate(car_count=Count("cars", distinct=True)):
            with self.subTest(owner=owner.username):
                self.assertTrue(1 <= owner.car_count <= 3)
                self.assertEqual(owner.driverlicense_set.count(), 1)
                self.assertFalse(owner.has_usable_password())
        for record in Ownership.objects.all():
            record.full_clean()

    def test_five_filters_return_expected_objects(self) -> None:
        results = query_results()
        self.assertEqual(len(results["toyota"]), 2)
        self.assertEqual(results["oleg"], ["owner_1", "owner_3"])
        self.assertEqual(results["license_for_owner"], "7800000001")
        self.assertEqual(results["red_car_owners"], ["owner_1", "owner_3"])
        self.assertEqual(results["owners_since_2010"], ["owner_1"])

    def test_aggregations_counts_and_ordering_are_correct(self) -> None:
        results = query_results()
        self.assertEqual(results["oldest_license"], date(2008, 6, 1))
        self.assertEqual(
            results["latest_camry_ownership"],
            {"latest_start": date(2012, 1, 1), "latest_end": date(2024, 1, 1)},
        )
        self.assertEqual(
            [row["car_count"] for row in results["cars_per_owner"]], [3, 1, 1, 1, 1, 1]
        )
        self.assertEqual(
            {row["brand"]: row["car_count"] for row in results["cars_per_brand"]}["Toyota"], 2
        )
        self.assertEqual(
            [row["username"] for row in results["owners_by_license"]],
            [f"owner_{number}" for number in range(1, 7)],
        )

    def test_command_is_repeatable_and_prints_created_objects(self) -> None:
        output = StringIO()
        call_command("run_orm_exercises", stdout=output)
        self.assertIn('"ownerships"', output.getvalue())
        self.assertIn('"oldest_license": "2008-06-01"', output.getvalue())
        self.assertEqual(Ownership.objects.count(), 8)
