from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from threading import Barrier

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.db import connections
from django.db.models import Sum
from django.test import TransactionTestCase
from django.utils import timezone
from rest_framework.test import APIClient

from .models import Material, PartModel, Printer, PrintJob, PrintOrder
from .permissions import OPERATORS_GROUP_NAME


class ConcurrentOrderTests(TransactionTestCase):
    def setUp(self):
        self.first, self.second = [get_user_model().objects.create_user(name) for name in ("first", "second")]
        group, _ = Group.objects.get_or_create(name=OPERATORS_GROUP_NAME)
        group.user_set.add(self.first, self.second)
        self.material = Material.objects.create(name="PLA")
        self.part_model = PartModel.objects.create(
            owner=self.first, name="Крышка", file_format="STL", file_url="models/lid.stl",
            width_mm=80, depth_mm=60, height_mm=15, layer_height_mm=Decimal("0.20"), infill_percent=20,
        )
        self.order = PrintOrder.objects.create(client=self.first)
        self.item = self.order.items.create(part_model=self.part_model, material=self.material, quantity=2)
        self.printer = Printer.objects.create(name="MK4", width_mm=250, depth_mm=210, height_mm=220, max_speed_mm_s=200)
        self.second_printer = Printer.objects.create(name="P1S", width_mm=256, depth_mm=256, height_mm=256, max_speed_mm_s=500)
        self.job = dict(item_id=self.item.id, printer_id=self.printer.id, planned_qty=1, estimated_duration_min=120)

    def race(self, *requests):
        barrier = Barrier(len(requests), timeout=10)

        def send(request):
            user, path, data = request
            connections.close_all()
            try:
                client = APIClient()
                client.force_authenticate(user)
                barrier.wait()
                return client.post(path, data, format="json").status_code
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=len(requests)) as pool:
            return list(pool.map(send, requests))

    def activate(self):
        self.order.operator = self.first
        self.order.status = "in_progress"
        self.order.save(update_fields=["operator", "status"])

    def test_two_operators_take_one_order(self):
        url = f"/api/orders/{self.order.pk}/take/"
        codes = self.race((self.first, url, {}), (self.second, url, {}))
        self.assertCountEqual(codes, [200, 409])
        self.order.refresh_from_db()
        self.assertEqual(self.order.operator_id, (self.first, self.second)[codes.index(200)].id)
        self.assertEqual(self.order.status, "in_progress")

    def test_two_operators_start_on_same_printer(self):
        self.activate()
        second_order = PrintOrder.objects.create(client=self.second, operator=self.second, status="in_progress")
        second_item = second_order.items.create(part_model=self.part_model, material=self.material, quantity=2)
        codes = self.race(
            (self.first, f"/api/orders/{self.order.pk}/jobs/", self.job),
            (self.second, f"/api/orders/{second_order.pk}/jobs/", {
                "item_id": second_item.id, "printer_id": self.printer.id, "planned_qty": 1, "estimated_duration_min": 60,
            }),
        )
        self.assertCountEqual(codes, [201, 409])
        self.assertEqual(PrintJob.objects.filter(printer=self.printer, status=PrintJob.Status.PRINTING).count(), 1)

    def test_two_printers_cannot_exceed_item_quantity(self):
        self.activate()
        now = timezone.now()
        self.item.jobs.create(
            printer=self.printer, status=PrintJob.Status.COMPLETED,
            planned_qty=1, estimated_duration_min=60, started_at=now, finished_at=now, printed_qty=1,
        )
        url = f"/api/orders/{self.order.pk}/jobs/"
        codes = self.race(
            (self.first, url, self.job),
            (self.first, url, {**self.job, "printer_id": self.second_printer.id}),
        )
        self.assertCountEqual(codes, [201, 409])
        self.assertEqual(
            self.item.jobs.filter(status=PrintJob.Status.PRINTING).aggregate(total=Sum("planned_qty"))["total"], 1,
        )

    def test_job_and_completion_of_incomplete_order(self):
        self.activate()
        codes = self.race(
            (self.first, f"/api/orders/{self.order.pk}/jobs/", self.job),
            (self.first, f"/api/orders/{self.order.pk}/complete/", {}),
        )
        self.assertEqual(codes, [201, 409])
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, "in_progress")
        self.assertIsNone(self.order.completed_at)

    def test_concurrent_part_model_delete_and_order_create(self):
        unused_model = PartModel.objects.create(
            owner=self.first, name="Кронштейн", file_format="3MF", file_url="models/bracket.3mf",
            width_mm=40, depth_mm=40, height_mm=20, layer_height_mm=Decimal("0.20"), infill_percent=25,
        )
        barrier = Barrier(2, timeout=10)

        def create_order():
            connections.close_all()
            try:
                client = APIClient()
                client.force_authenticate(self.first)
                barrier.wait()
                return client.post(
                    "/api/orders/",
                    {"items": [{"part_model_id": unused_model.pk, "material_id": self.material.pk, "quantity": 1}]},
                    format="json",
                ).status_code
            finally:
                connections.close_all()

        def delete_model():
            connections.close_all()
            try:
                client = APIClient()
                client.force_authenticate(self.first)
                barrier.wait()
                return client.delete(f"/api/part-models/{unused_model.pk}/").status_code
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as pool:
            f_create = pool.submit(create_order)
            f_delete = pool.submit(delete_model)
            create_code, delete_code = f_create.result(), f_delete.result()

        self.assertIn((create_code, delete_code), {(201, 409), (400, 204)})
