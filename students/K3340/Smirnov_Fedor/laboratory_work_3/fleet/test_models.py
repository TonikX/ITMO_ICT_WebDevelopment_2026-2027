from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase

from .models import Bus, Driver, Route, ServiceAbsence, WorkSchedule, years_between
from .reports import drivers_per_class, fleet_report


class FleetDataTests(TestCase):
    fixtures = ["fleet_demo"]

    def test_route_shared_between_types_counted_once(self):
        day = date(2026, 12, 7)
        WorkSchedule.objects.create(date=day, shift_number=2, route_id=1, planned_driver_id=1, planned_bus_id=1,
                                    result="operated", actual_driver_id=1, actual_bus_id=1)
        report = fleet_report(day)
        self.assertEqual(report["total_duration_minutes"], 75)
        large, small = report["bus_types"]
        self.assertEqual([r["route_number"] for r in large["routes"]], ["12", "25"])
        self.assertEqual([r["route_number"] for r in small["routes"]], ["12"])
        for group, bus, driver in [(large, 1, 1), (small, 3, 2)]:
            route = group["routes"][0]
            self.assertEqual([b["bus_id"] for b in route["buses"]], [bus])
            self.assertEqual([d["employee_number"] for d in route["drivers"]], [driver])
        self.assertEqual(report["driver_count"], 3)
        self.assertEqual(report["average_age"], 35)
        self.assertEqual(report["average_experience"], 10.67)

    def test_report_uses_actual_substitutes(self):
        WorkSchedule.objects.filter(pk=4).update(actual_driver_id=3)
        report = fleet_report(date(2026, 12, 8))
        route = report["bus_types"][0]["routes"][0]
        self.assertEqual(route["route_number"], "25")
        self.assertEqual(route["buses"], [{"bus_id": 2, "plate": "А102ВС78"}])
        self.assertEqual([d["employee_number"] for d in route["drivers"]], [3])
        self.assertEqual([g["bus_count"] for g in report["bus_types"]], [2, 1])

    def test_report_without_operated_shifts(self):
        report = fleet_report(date(2026, 12, 9))
        self.assertEqual([g["routes"] for g in report["bus_types"]], [[], []])
        self.assertEqual(report["total_duration_minutes"], 0)
        self.assertEqual(report["driver_count"], 3)
        day = date(2000, 1, 1)
        self.assertIsNone(fleet_report(day)["average_age"])
        self.assertEqual([c["drivers"] for c in drivers_per_class(day)], [0, 0, 0])

    def test_pay_rate_and_full_years(self):
        self.assertEqual(Driver.objects.get(pk=1).salary, Decimal("85000.00"))
        self.assertEqual(years_between(date(2000, 12, 9), date(2026, 12, 8)), 25)

    def test_unique_planned_and_actual_assignments(self):
        for field in ("planned_bus_id", "planned_driver_id", "actual_bus_id", "actual_driver_id"):
            with self.subTest(field=field), self.assertRaises(IntegrityError), transaction.atomic():
                # Смены 1 и 3 приходятся на одну дату и одну смену дня.
                WorkSchedule.objects.filter(pk=3).update(**{field: 1})

    def test_database_enforces_shift_and_absence_rules(self):
        for changes in ({"result": "operated"}, {"actual_driver_id": 1}, {"result": "cancelled", "actual_bus_id": 1}):
            with self.subTest(changes=changes), self.assertRaises(IntegrityError), transaction.atomic():
                WorkSchedule.objects.filter(pk=6).update(**changes)
        with self.assertRaises(IntegrityError), transaction.atomic():
            ServiceAbsence.objects.filter(pk=2).update(driver_id=None)
        with self.assertRaises(IntegrityError), transaction.atomic():
            ServiceAbsence.objects.create(schedule_id=4, reason="breakdown")
        ServiceAbsence.objects.create(schedule_id=6, reason="breakdown")

    def test_driver_account_is_optional_and_unique(self):
        account = get_user_model().objects.create_user("test_driver")
        Driver.objects.filter(pk=1).update(user=account)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Driver.objects.filter(pk=2).update(user=account)
        account.delete()
        self.assertIsNone(Driver.objects.get(pk=1).user_id)

    def test_retirement_keeps_history(self):
        bus = Bus.objects.get(pk=1)
        bus.retired_on = date(2026, 12, 8)
        with self.assertRaises(ValidationError):
            bus.full_clean()
        bus.retired_on = date(2026, 12, 10)
        bus.full_clean()
        bus.save()
        self.assertEqual(fleet_report(date(2026, 12, 10))["bus_types"][0]["bus_count"], 1)
        self.assertEqual(fleet_report(date(2026, 12, 7))["bus_types"][0]["bus_count"], 2)

    def test_nested_relations(self):
        route = Route.objects.get(pk=1)
        self.assertEqual(set(route.scheduled_buses.values_list("pk", flat=True)), {1, 2, 3})
        self.assertEqual(route.shifts.count(), 5)
