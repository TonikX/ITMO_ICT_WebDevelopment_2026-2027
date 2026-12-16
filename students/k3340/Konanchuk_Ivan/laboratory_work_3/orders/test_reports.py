from datetime import datetime, timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.utils import timezone
from rest_framework.test import APITestCase

from .models import Material, PartModel, Printer, PrintJob, PrintOrder
from .permissions import OPERATORS_GROUP_NAME


class ReportTests(APITestCase):
    reports = ("orders-by-status", "orders-by-material", "printed-items", "avg-completion-time")

    @classmethod
    def setUpTestData(cls):
        cls.operator = get_user_model().objects.create_user("operator")
        cls.operator.groups.add(Group.objects.get(name=OPERATORS_GROUP_NAME))
        cls.pla, cls.petg, cls.abs = Material.objects.bulk_create([Material(name=n) for n in ("PLA", "PETG", "ABS")])
        cls.printer = Printer.objects.create(name="MK4", width_mm=250, depth_mm=210, height_mm=220, max_speed_mm_s=200)
        cls.start = timezone.make_aware(datetime(2026, 11, 1))
        cls.end = timezone.make_aware(datetime(2026, 12, 1))

    def setUp(self):
        self.client.force_authenticate(self.operator)

    def make_model(self, name):
        return PartModel.objects.create(
            owner=self.operator, name=name, file_format="STL", file_url=f"models/{name}.stl",
            width_mm=50, depth_mm=50, height_mm=30, layer_height_mm=Decimal("0.20"), infill_percent=20,
        )

    def completed(self, created, completed, parts):
        order = PrintOrder.objects.create(client=self.operator, operator=self.operator, status="completed",
                                          created_at=created, completed_at=completed)
        for name, material, quantity in parts:
            item = order.items.create(part_model=self.make_model(name), material=material, quantity=quantity)
            item.jobs.create(
                printer=self.printer,
                status=PrintJob.Status.COMPLETED,
                planned_qty=quantity,
                estimated_duration_min=60,
                started_at=created,
                finished_at=completed,
                printed_qty=quantity,
            )

    def check_reports(self, start, end, statuses, counts, quantities, completed_count, hours):
        bounds = {"start": start, "end": end}
        responses = []
        for name in self.reports:
            response = self.client.get(f"/api/reports/{name}/", bounds)
            self.assertEqual(response.status_code, 200, response.data)
            self.assertEqual(response.data["period"], {"start": self.start.isoformat(), "end": self.end.isoformat()})
            responses.append(response.data)
        self.assertEqual(responses[0]["statuses"], [dict(status=s, count=n) for s, n in zip(PrintOrder.Status.values, statuses)])
        self.assertEqual(responses[0]["total"], sum(statuses))
        for response, field, values in ((responses[1], "orders_count", counts), (responses[2], "printed_qty", quantities)):
            self.assertEqual(response["materials"], [
                {"id": material.id, "name": material.name, field: value}
                for material, value in zip((self.pla, self.petg, self.abs), values)
            ])
        self.assertEqual(responses[3]["completed_orders_count"], completed_count)
        self.assertEqual(responses[3]["avg_completion_hours"], hours)

    def test_example_and_empty_period(self):
        self.check_reports("2026-11-01", "2026-12-01", [0]*3, [0]*3, [0]*3, 0, None)
        self.completed(self.start, self.start + timedelta(seconds=5000), [
            ("Корпус", self.pla, 2), ("Крышка", self.pla, 3), ("Крепление", self.petg, 4),
        ])
        self.check_reports("2026-11-01", "2026-12-01", [0, 0, 1], [1, 1, 0], [5, 4, 0], 1, 1.3889)

    def test_moscow_boundaries_and_different_order_dates(self):
        self.completed(self.start - timedelta(hours=6), self.start, [("А", self.pla, 5)])
        self.completed(self.start, self.end, [("Б", self.petg, 9)])
        PrintOrder.objects.create(client=self.operator, created_at=self.end)
        active = PrintOrder.objects.create(client=self.operator, operator=self.operator, status="in_progress",
                                           created_at=self.start)
        item = active.items.create(part_model=self.make_model("В"), material=self.pla, quantity=2)
        item.jobs.create(
            printer=self.printer,
            status=PrintJob.Status.COMPLETED,
            planned_qty=1,
            estimated_duration_min=60,
            started_at=self.start,
            finished_at=self.start,
            printed_qty=1,
        )
        self.check_reports("2026-11-01T00:00:00", "2026-12-01T00:00:00+03:00",
                           [0, 1, 1], [1, 1, 0], [5, 0, 0], 1, 6)

    def test_invalid_periods(self):
        for report in self.reports:
            for params in ({}, {"start": "2026-11-01"}, {"end": "2026-12-01"},
                           {"start": "2026-02-30", "end": "2026-12-01"},
                           {"start": "2026-11-01", "end": "wrong"},
                           {"start": "2026-11-01", "end": "2026-10-31T21:00:00Z"},
                           {"start": "2026-12-01", "end": "2026-11-01"}):
                with self.subTest(report=report, params=params):
                    response = self.client.get(f"/api/reports/{report}/", params)
                    self.assertEqual(response.status_code, 400)
