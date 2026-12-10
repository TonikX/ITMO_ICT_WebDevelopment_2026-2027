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

from .models import Material, PartModel, Printer, PrintOrder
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
        printer = Printer.objects.create(name="MK4", width_mm=250, depth_mm=210, height_mm=220, max_speed_mm_s=200)
        self.job = dict(item_id=self.item.id, printer_id=printer.id, printed_qty=1, printed_at=timezone.now().isoformat())

    def race(self, *requests):
        barrier = Barrier(len(requests), timeout=10)

        def send(request):
            user, action, data = request
            connections.close_all()
            try:
                client = APIClient()
                client.force_authenticate(user)
                barrier.wait()
                return client.post(f"/api/orders/{self.order.pk}/{action}/", data, format="json").status_code
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=len(requests)) as pool:
            return list(pool.map(send, requests))

    def activate(self):
        self.order.operator = self.first
        self.order.status = "in_progress"
        self.order.save(update_fields=["operator", "status"])

    def test_two_operators_take_one_order(self):
        codes = self.race((self.first, "take", {}), (self.second, "take", {}))
        self.assertCountEqual(codes, [200, 409])
        self.order.refresh_from_db()
        self.assertEqual(self.order.operator_id, (self.first, self.second)[codes.index(200)].id)
        self.assertEqual(self.order.status, "in_progress")

    def test_two_jobs_for_last_copy(self):
        self.activate()
        self.item.jobs.create(printer_id=self.job["printer_id"], printed_at=timezone.now(), printed_qty=1)
        request = (self.first, "jobs", self.job)
        self.assertCountEqual(self.race(request, request), [201, 409])
        self.assertEqual(self.item.jobs.aggregate(total=Sum("printed_qty"))["total"], self.item.quantity)

    def test_job_and_completion_of_incomplete_order(self):
        self.activate()
        self.assertEqual(self.race((self.first, "jobs", self.job), (self.first, "complete", {})), [201, 409])
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, "in_progress")
        self.assertIsNone(self.order.completed_at)
        self.assertEqual(self.item.jobs.aggregate(total=Sum("printed_qty"))["total"], 1)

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
