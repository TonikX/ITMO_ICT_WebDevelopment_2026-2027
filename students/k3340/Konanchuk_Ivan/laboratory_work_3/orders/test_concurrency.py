from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.db import connections
from django.db.models import Sum
from django.test import TransactionTestCase
from django.utils import timezone
from rest_framework.test import APIClient

from .models import Material, Printer, PrintOrder
from .permissions import OPERATORS_GROUP_NAME


class ConcurrentOrderTests(TransactionTestCase):
    def setUp(self):
        self.first, self.second = [get_user_model().objects.create_user(name) for name in ("first", "second")]
        group, _ = Group.objects.get_or_create(name=OPERATORS_GROUP_NAME)
        group.user_set.add(self.first, self.second)
        self.order = PrintOrder.objects.create(client=self.first)
        self.item = self.order.items.create(part_name="Крышка", material=Material.objects.create(name="PLA"), quantity=2)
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
