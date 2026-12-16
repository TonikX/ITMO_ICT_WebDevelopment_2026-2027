from datetime import timedelta
from decimal import Decimal
from itertools import product

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.db import IntegrityError, connection, transaction
from django.db.models.deletion import ProtectedError
from django.test import TestCase
from django.utils import timezone

from .models import Material, PartModel, Printer, PrintJob, PrintOrder, PrintOrderItem, UserProfile


class PostgreSQLSchemaTests(TestCase):
    def test_column_types_and_lengths(self):
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT table_name, column_name, udt_name, character_maximum_length,
                       numeric_precision, numeric_scale
                FROM information_schema.columns
                WHERE table_schema = current_schema()
                  AND (table_name IN ('orders_userprofile', 'orders_material', 'orders_partmodel', 'orders_printer',
                                      'orders_printorder', 'orders_printorderitem', 'orders_printjob')
                       OR (table_name = 'auth_user' AND column_name IN ('id', 'username')))
                ORDER BY table_name, ordinal_position
            """)
            columns = {}
            for table, column, pg_type, length, precision, scale in cursor.fetchall():
                if length:
                    col_type = f"{pg_type}({length})"
                elif pg_type == "numeric":
                    col_type = f"numeric({precision},{scale})"
                else:
                    col_type = pg_type
                columns.setdefault(table, {})[column] = col_type

        self.assertEqual(columns, {
            "auth_user": {"id": "int4", "username": "varchar(150)"},
            "orders_userprofile": {
                "id": "int8", "user_id": "int4", "phone": "varchar(32)",
                "telegram": "varchar(64)", "bio": "text", "avatar_url": "varchar(300)",
            },
            "orders_material": {"id": "int8", "name": "varchar(80)"},
            "orders_partmodel": {
                "id": "int8", "owner_id": "int4", "name": "varchar(150)",
                "file_format": "varchar(16)", "file_url": "varchar(300)",
                "width_mm": "int4", "depth_mm": "int4", "height_mm": "int4",
                "layer_height_mm": "numeric(4,2)", "infill_percent": "int4",
            },
            "orders_printer": {
                "id": "int8", "name": "varchar(80)", "width_mm": "int4", "depth_mm": "int4",
                "height_mm": "int4", "max_speed_mm_s": "int4",
            },
            "orders_printorder": {
                "id": "int8", "client_id": "int4", "operator_id": "int4", "status": "varchar(16)",
                "created_at": "timestamptz", "completed_at": "timestamptz",
            },
            "orders_printorderitem": {
                "id": "int8", "order_id": "int8", "part_model_id": "int8",
                "material_id": "int8", "quantity": "int4",
            },
            "orders_printjob": {
                "id": "int8", "item_id": "int8", "printer_id": "int8",
                "status": "varchar(16)", "planned_qty": "int4",
                "estimated_duration_min": "int4", "started_at": "timestamptz",
                "finished_at": "timestamptz", "printed_qty": "int4",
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
        cls.part_model = PartModel.objects.create(
            owner=cls.customer,
            name="Корпус",
            file_format=PartModel.FileFormat.STL,
            file_url="models/case.stl",
            width_mm=80,
            depth_mm=60,
            height_mm=40,
            layer_height_mm=Decimal("0.20"),
            infill_percent=20,
        )
        cls.second_model = PartModel.objects.create(
            owner=cls.customer,
            name="Крышка",
            file_format=PartModel.FileFormat.THREE_MF,
            file_url="models/lid.3mf",
            width_mm=80,
            depth_mm=60,
            height_mm=15,
            layer_height_mm=Decimal("0.16"),
            infill_percent=30,
        )
        cls.printer = Printer.objects.create(name="Принтер 1", width_mm=200, depth_mm=200,
                                             height_mm=250, max_speed_mm_s=100)
        cls.order = PrintOrder.objects.create(client=cls.customer)
        cls.item = cls.order.items.create(part_model=cls.part_model, material=cls.material, quantity=1)

    def create_job(self, quantity, status=PrintJob.Status.COMPLETED):
        now = timezone.now()
        return self.item.jobs.create(
            printer=self.printer,
            status=status,
            planned_qty=max(quantity, 1),
            estimated_duration_min=120,
            started_at=now - timedelta(hours=1),
            finished_at=None if status == PrintJob.Status.PRINTING else now,
            printed_qty=0 if status == PrintJob.Status.PRINTING else quantity,
        )

    def assert_update_rejected(self, instance, **fields):
        with self.assertRaises(IntegrityError), transaction.atomic():
            type(instance).objects.filter(pk=instance.pk).update(**fields)

    def test_related_entities_and_defaults(self):
        job = self.create_job(1)
        self.order.refresh_from_db()
        self.assertEqual(self.customer.client_orders.get(), self.order)
        self.assertEqual(list(self.customer.part_models.all()), [self.part_model, self.second_model])
        self.assertEqual(self.order.status, PrintOrder.Status.NEW)
        self.assertIsNone(self.order.operator)
        self.assertIsNone(self.order.completed_at)
        self.assertTrue(timezone.is_aware(self.order.created_at))
        self.assertEqual(self.order.materials.get(), self.material)
        self.assertEqual(self.material.order_items.get(), self.item)
        self.assertEqual(self.part_model.order_items.get(), self.item)
        self.assertEqual(self.printer.jobs.get(), job)
        self.assertEqual(job.item, self.item)

    def test_user_profile_one_to_one(self):
        profile = UserProfile.objects.create(user=self.customer, phone="+79990001122", telegram="@client")
        self.assertEqual(self.customer.profile, profile)
        with self.assertRaises(IntegrityError), transaction.atomic():
            UserProfile.objects.create(user=self.customer, phone="duplicate")

    def test_same_material_and_same_model_in_two_items(self):
        second = self.order.items.create(part_model=self.second_model, material=self.material, quantity=2)
        petg = Material.objects.create(name="PETG")
        third = self.order.items.create(part_model=self.part_model, material=petg, quantity=3)
        self.assertEqual(list(self.order.items.all()), [self.item, second, third])
        self.assertEqual(list(self.order.materials.distinct().order_by("id")), [self.material, petg])

    def test_blank_names_and_urls(self):
        targets = [
            (self.material, "name"),
            (self.printer, "name"),
            (self.part_model, "name"),
            (self.part_model, "file_url"),
        ]
        for instance, field in targets:
            for value in ("", "   ", "\t\n"):
                with self.subTest(model=type(instance).__name__, field=field, value=value):
                    self.assert_update_rejected(instance, **{field: value})

    def test_unique_names(self):
        for instance in (self.material, self.printer):
            with self.subTest(model=type(instance).__name__), self.assertRaises(IntegrityError), transaction.atomic():
                instance.pk = None
                instance.save(force_insert=True)

    def test_part_model_constraints(self):
        for fmt in ("STL", "OBJ", "3MF"):
            self.assertEqual(PartModel.objects.filter(pk=self.part_model.pk).update(file_format=fmt), 1)
        for bad_fmt in ("", "STEP", "stl"):
            with self.subTest(file_format=bad_fmt):
                self.assert_update_rejected(self.part_model, file_format=bad_fmt)
        for field in ("width_mm", "depth_mm", "height_mm"):
            for value in (0, -1):
                with self.subTest(field=field, value=value):
                    self.assert_update_rejected(self.part_model, **{field: value})
        for value in (Decimal("0.01"), Decimal("1.00")):
            self.assertEqual(PartModel.objects.filter(pk=self.part_model.pk).update(layer_height_mm=value), 1)
        for bad_layer in (Decimal("0.00"), Decimal("-0.10"), Decimal("1.01")):
            with self.subTest(layer_height_mm=bad_layer):
                self.assert_update_rejected(self.part_model, layer_height_mm=bad_layer)
        for value in (0, 100):
            self.assertEqual(PartModel.objects.filter(pk=self.part_model.pk).update(infill_percent=value), 1)
        for bad_infill in (-1, 101):
            with self.subTest(infill_percent=bad_infill):
                self.assert_update_rejected(self.part_model, infill_percent=bad_infill)

    def test_positive_printer_dimensions_and_speed(self):
        for field in ("width_mm", "depth_mm", "height_mm", "max_speed_mm_s"):
            for value in (0, -1):
                with self.subTest(field=field, value=value):
                    self.assert_update_rejected(self.printer, **{field: value})

    def test_positive_item_quantity(self):
        for value in (0, -1):
            with self.subTest(value=value):
                self.assert_update_rejected(self.item, quantity=value)

    def test_print_job_lifecycle_constraints_and_partial_unique_printer(self):
        active = self.create_job(1, status=PrintJob.Status.PRINTING)
        self.assertIsNone(active.finished_at)
        self.assertEqual(active.printed_qty, 0)
        # Only one active printing job per printer at DB level.
        with self.assertRaises(IntegrityError), transaction.atomic():
            self.create_job(1, status=PrintJob.Status.PRINTING)
        # Invalid printing state: non-zero printed_qty or non-null finished_at.
        self.assert_update_rejected(active, printed_qty=1)
        self.assert_update_rejected(active, finished_at=timezone.now())
        self.assert_update_rejected(active, planned_qty=0)
        self.assert_update_rejected(active, estimated_duration_min=0)
        # Invalid finished state: finished_at < started_at or finished_at NULL.
        self.assert_update_rejected(active, status=PrintJob.Status.COMPLETED, finished_at=None)
        self.assert_update_rejected(
            active, status=PrintJob.Status.COMPLETED, finished_at=active.started_at - timedelta(seconds=1),
        )
        # Cancelled with partial printed_qty is valid and frees the printer for a new printing job.
        now = timezone.now()
        PrintJob.objects.filter(pk=active.pk).update(
            status=PrintJob.Status.CANCELLED, finished_at=now, printed_qty=1,
        )
        self.assert_update_rejected(active, printed_qty=-1)
        second_active = self.create_job(1, status=PrintJob.Status.PRINTING)
        self.assertEqual(second_active.status, PrintJob.Status.PRINTING)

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
        model_owner = get_user_model().objects.create_user(username="designer")
        PartModel.objects.create(
            owner=model_owner, name="Деталь", file_format="OBJ", file_url="models/part.obj",
            width_mm=20, depth_mm=20, height_mm=20, layer_height_mm=Decimal("0.20"), infill_percent=15,
        )
        for user in (self.customer, self.operator, model_owner):
            with self.subTest(username=user.username), self.assertRaises(ProtectedError):
                user.delete()

    def test_material_and_part_model_deletion(self):
        with self.assertRaises(ProtectedError):
            self.material.delete()
        with self.assertRaises(ProtectedError):
            self.part_model.delete()
        Material.objects.create(name="PETG").delete()
        self.second_model.delete()
        self.assertEqual(list(Material.objects.all()), [self.material])
        self.assertEqual(list(PartModel.objects.all()), [self.part_model])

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
        self.order.items.create(part_model=self.second_model, material=self.material, quantity=2)
        self.order.delete()
        self.assertFalse(PrintOrder.objects.exists())
        self.assertFalse(PrintOrderItem.objects.exists())
        self.assertTrue(Material.objects.filter(pk=self.material.pk).exists())
        self.assertTrue(PartModel.objects.filter(pk=self.part_model.pk).exists())
