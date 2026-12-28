from datetime import date
from io import StringIO

from django.core.management import call_command
from django.test import TestCase

from . import queries
from .data import create_data
from .models import Car, DriverLicense, Owner, Ownership


class Practice31Tests(TestCase):
    @classmethod
    def setUpTestData(cls):
        create_data()

    def test_command_is_repeatable(self):
        for _ in range(2):
            out = StringIO()
            call_command("practice_31", stdout=out)
            self.assertIn("<DriverLicense:", out.getvalue())
            self.assertIn("Toyota | 3", out.getvalue())
            self.assertIn("2000-09-10 | Смирнов Олег", out.getvalue())
        self.assertEqual(Owner.objects.count(), 6)
        self.assertEqual(DriverLicense.objects.count(), 6)
        self.assertEqual(Car.objects.count(), 6)
        self.assertEqual(Ownership.objects.count(), 10)

    def test_ownership_and_license_requirements(self):
        for owner in Owner.objects.all():
            self.assertEqual(owner.licenses.count(), 1)
            self.assertIn(owner.cars.distinct().count(), (1, 2, 3))
            self.assertEqual(self.client.get(owner.get_absolute_url()).status_code, 200)
        for period in Ownership.objects.all():
            period.full_clean()
        for car in Car.objects.all():
            self.assertEqual(car.ownerships.filter(end_date=None).count(), 1)

    def test_car_and_name_filters(self):
        self.assertEqual(list(queries.toyotas().values_list("registration_number", flat=True)),
                         ["В002ВВ178", "А001АА178", "Т006ТТ178"])
        self.assertEqual([o.last_name for o in queries.drivers_named_oleg()], ["Иванов", "Смирнов"])

    def test_random_license_is_a_model_instance(self):
        with self.assertNumQueries(2):
            owner_id, document = queries.random_license()
        self.assertIsInstance(document, DriverLicense)
        self.assertEqual(document.owner_id, owner_id)
        self.assertEqual(document, Owner.objects.get(pk=owner_id).licenses.get())

    def test_filter_by_related_objects_removes_duplicates(self):
        self.assertEqual([o.last_name for o in queries.red_car_owners()],
                         ["Иванов", "Кузнецова", "Орлова", "Петрова"])
        self.assertEqual([o.last_name for o in queries.owners_started_in_2010()],
                         ["Иванов", "Смирнов"])

    def test_dates(self):
        self.assertEqual(queries.oldest_license_date(), date(2000, 9, 10))
        self.assertEqual(queries.corolla_dates(), {
            "last_start": date(2024, 1, 1), "last_end": date(2023, 12, 31)
        })

    def test_vehicle_counts(self):
        self.assertEqual({o.last_name: o.car_count for o in queries.cars_per_driver()}, {
            "Иванов": 3, "Петрова": 2, "Смирнов": 2, "Кузнецова": 1, "Волков": 1, "Орлова": 1
        })
        self.assertEqual(list(queries.cars_per_brand()), [
            {"brand": "Kia", "car_count": 2},
            {"brand": "Skoda", "car_count": 1},
            {"brand": "Toyota", "car_count": 3},
        ])

    def test_order_by_first_license_without_duplicate_owners(self):
        owner = Owner.objects.get(last_name="Смирнов")
        DriverLicense.objects.create(
            owner=owner, number="7800000099", category="C", issue_date="2020-05-04"
        )
        self.assertEqual([o.last_name for o in queries.drivers_by_issue_date()],
                         ["Смирнов", "Иванов", "Петрова", "Кузнецова", "Волков", "Орлова"])
