from datetime import timedelta
from itertools import product

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.db import IntegrityError, connection, transaction
from django.db.models.deletion import ProtectedError
from django.test import TestCase
from django.utils import timezone

from .models import Material, Printer, PrintJob, PrintOrder, PrintOrderItem


class PostgreSQLSchemaTests(TestCase):
    def test_column_types_and_lengths(self):
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT table_name, column_name, udt_name, character_maximum_length
                FROM information_schema.columns
                WHERE table_schema = current_schema()
                  AND (table_name IN ('orders_material', 'orders_printer', 'orders_printorder',
                                      'orders_printorderitem', 'orders_printjob')
                       OR (table_name = 'auth_user' AND column_name IN ('id', 'username')))
                ORDER BY table_name, ordinal_position
            """)
            columns = {}
            for table, column, pg_type, length in cursor.fetchall():
                columns.setdefault(table, {})[column] = f"{pg_type}({length})" if length else pg_type

        self.assertEqual(columns, {
            "auth_user": {"id": "int4", "username": "varchar(150)"},
            "orders_material": {"id": "int8", "name": "varchar(80)"},
            "orders_printer": {
                "id": "int8", "name": "varchar(80)", "width_mm": "int4", "depth_mm": "int4",
                "height_mm": "int4", "max_speed_mm_s": "int4",
            },
            "orders_printorder": {
                "id": "int8", "client_id": "int4", "operator_id": "int4", "status": "varchar(16)",
                "created_at": "timestamptz", "completed_at": "timestamptz",
            },
            "orders_printorderitem": {
                "id": "int8", "order_id": "int8", "material_id": "int8",
                "part_name": "varchar(150)", "quantity": "int4",
            },
            "orders_printjob": {
                "id": "int8", "item_id": "int8", "printer_id": "int8",
                "printed_at": "timestamptz", "printed_qty": "int4",
            },
        })

    def test_operators_group_exists(self):
        self.assertTrue(Group.objects.filter(name="Операторы").exists())


class OrderModelTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.customer = get_user_model().objects.create_user(username="client")
        cls.operator = get_user_model().objects.create_user(username="operator")
        cls.material = Material.objects.create(name="PLA")
        cls.printer = Printer.objects.create(name="Принтер 1", width_mm=200, depth_mm=200,
                                             height_mm=250, max_speed_mm_s=100)
        cls.order = PrintOrder.objects.create(client=cls.customer)
        cls.item = cls.order.items.create(material=cls.material, part_name="Корпус", quantity=1)

    def create_job(self, quantity):
        return self.item.jobs.create(printer=self.printer, printed_at=timezone.now(), printed_qty=quantity)

    def assert_update_rejected(self, instance, **fields):
        with self.assertRaises(IntegrityError), transaction.atomic():
            type(instance).objects.filter(pk=instance.pk).update(**fields)

    def test_related_entities_and_defaults(self):
        job = self.create_job(1)
        self.order.refresh_from_db()
        self.assertEqual(self.customer.client_orders.get(), self.order)
        self.assertEqual(self.order.status, PrintOrder.Status.NEW)
        self.assertIsNone(self.order.operator)
        self.assertIsNone(self.order.completed_at)
        self.assertTrue(timezone.is_aware(self.order.created_at))
        self.assertEqual(self.order.materials.get(), self.material)
        self.assertEqual(self.material.order_items.get(), self.item)
        self.assertEqual(self.printer.jobs.get(), job)
        self.assertEqual(job.item, self.item)

    def test_same_material_in_two_items(self):
        second = self.order.items.create(material=self.material, part_name="Крышка", quantity=2)
        self.assertEqual(list(self.order.items.all()), [self.item, second])
        self.assertEqual(self.order.materials.distinct().get(), self.material)

    def test_blank_names(self):
        for instance, field in [(self.material, "name"), (self.printer, "name"), (self.item, "part_name")]:
            for value in ("", "   ", "\t\n"):
                with self.subTest(model=type(instance).__name__, value=value):
                    self.assert_update_rejected(instance, **{field: value})

    def test_unique_names(self):
        for instance in (self.material, self.printer):
            with self.subTest(model=type(instance).__name__), self.assertRaises(IntegrityError), transaction.atomic():
                instance.pk = None
                instance.save(force_insert=True)

    def test_positive_printer_dimensions_and_speed(self):
        for field in ("width_mm", "depth_mm", "height_mm", "max_speed_mm_s"):
            for value in (0, -1):
                with self.subTest(field=field, value=value):
                    self.assert_update_rejected(self.printer, **{field: value})

    def test_positive_item_quantity(self):
        for value in (0, -1):
            with self.subTest(value=value):
                self.assert_update_rejected(self.item, quantity=value)

    def test_printed_quantity(self):
        job = self.create_job(0)
        job.refresh_from_db()
        self.assertEqual(job.printed_qty, 0)
        self.assert_update_rejected(job, printed_qty=-1)

    def test_order_state_combinations(self):
        created = self.order.created_at
        valid = {("new", False, False), ("in_progress", True, False), ("completed", True, True)}
        statuses = ["new", "in_progress", "completed", "unknown"]
        for status, operator, completion in product(statuses, (None, self.operator), (None, created)):
            state = (status, operator is not None, completion is not None)
            fields = dict(status=status, operator=operator, completed_at=completion)
            with self.subTest(state=state):
                if state in valid:
                    self.assertEqual(PrintOrder.objects.filter(pk=self.order.pk).update(**fields), 1)
                else:
                    self.assert_update_rejected(self.order, **fields)

    def test_completion_time_boundary(self):
        for offset in (0, 1):
            PrintOrder.objects.filter(pk=self.order.pk).update(
                status="completed", operator=self.operator, completed_at=self.order.created_at + timedelta(seconds=offset),
            )
        self.assert_update_rejected(self.order, completed_at=self.order.created_at - timedelta(seconds=1))

    def test_protected_users(self):
        PrintOrder.objects.filter(pk=self.order.pk).update(status="in_progress", operator=self.operator)
        for user in (self.customer, self.operator):
            with self.subTest(username=user.username), self.assertRaises(ProtectedError):
                user.delete()

    def test_material_deletion(self):
        with self.assertRaises(ProtectedError):
            self.material.delete()
        Material.objects.create(name="PETG").delete()
        self.assertEqual(list(Material.objects.all()), [self.material])

    def test_unused_printer_deletion(self):
        self.printer.delete()
        self.assertFalse(Printer.objects.exists())

    def test_job_protects_printer_item_and_order(self):
        job = self.create_job(0)
        for quantity in (0, 1):
            PrintJob.objects.filter(pk=job.pk).update(printed_qty=quantity)
            for instance in (self.printer, self.item, self.order):
                with self.subTest(quantity=quantity, model=type(instance).__name__), self.assertRaises(ProtectedError):
                    instance.delete()

    def test_order_deletion_cascades_to_items(self):
        self.order.items.create(material=self.material, part_name="Крышка", quantity=2)
        self.order.delete()
        self.assertFalse(PrintOrder.objects.exists())
        self.assertFalse(PrintOrderItem.objects.exists())
        self.assertTrue(Material.objects.filter(pk=self.material.pk).exists())
