from io import StringIO

from django.core.management import call_command
from django.test import TestCase

from .models import Car, CarOwner, DrivingLicense, Ownership
from .queries import answers, fill_owners, january


class OwnerTests(TestCase):
    def setUp(self) -> None:
        fill_owners()

    def test_seed_twice(self) -> None:
        output = StringIO()
        call_command("cars", stdout=output)
        self.assertIn("Начало владения в 2010 году", output.getvalue())
        self.assertEqual(Car.objects.count(), 6)
        self.assertEqual(CarOwner.objects.count(), 6)
        self.assertEqual(Ownership.objects.count(), 9)
        for driver in CarOwner.objects.all():
            self.assertEqual(driver.driving_licenses.count(), 1)
            self.assertIn(driver.cars.count(), (1, 2, 3))

    def test_filters(self) -> None:
        rows = list(answers().values())
        self.assertCountEqual(
            [c.model_name for c in rows[0]], ["Camry", "Camry", "Corolla"]
        )
        self.assertCountEqual([o.last_name for o in rows[1]], ["Соколов", "Смирнов"])
        self.assertEqual(rows[2].number, "3100000002")
        self.assertCountEqual(
            [o.last_name for o in rows[3]],
            ["Соколов", "Морозова", "Лебедев", "Смирнов"],
        )
        self.assertCountEqual([o.last_name for o in rows[4]], ["Соколов", "Морозова"])

    def test_aggregates(self) -> None:
        rows = list(answers().values())
        self.assertEqual(rows[5:8], [january(2007), january(2024), january(2024)])
        self.assertEqual(
            dict(rows[8]),
            {
                "Соколов": 2,
                "Морозова": 2,
                "Лебедев": 1,
                "Смирнов": 1,
                "Орлова": 2,
                "Волков": 1,
            },
        )
        self.assertEqual(
            {row["brand"]: row["total"] for row in rows[9]},
            {"Kia": 2, "Lada": 1, "Toyota": 3},
        )

    def test_two_licenses_do_not_duplicate_a_person(self) -> None:
        DrivingLicense.objects.create(
            owner=CarOwner.objects.get(username="driver1"),
            number="3100000007",
            license_type="C",
            issued_at=january(2020),
        )
        result = answers()["Порядок выдачи удостоверений"]
        self.assertEqual(
            [o.username for o in result], [f"driver{i}" for i in range(1, 7)]
        )
