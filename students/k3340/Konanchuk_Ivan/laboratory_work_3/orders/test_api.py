from decimal import Decimal

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.utils import timezone
from django.utils.crypto import get_random_string
from rest_framework.test import APIClient, APITestCase

from .models import Material, PartModel, Printer, PrintJob, PrintOrder, PrintOrderItem
from .permissions import OPERATORS_GROUP_NAME


class AuthenticationAndCorsTests(APITestCase):
    def test_cors_headers_for_allowed_and_unknown_origins(self):
        preflight = self.client.options(
            "/api/auth/token/login/",
            HTTP_ORIGIN="http://localhost:5173",
            HTTP_ACCESS_CONTROL_REQUEST_METHOD="POST",
            HTTP_ACCESS_CONTROL_REQUEST_HEADERS="authorization,content-type",
        )
        self.assertEqual(preflight.status_code, 200)
        self.assertEqual(preflight["Access-Control-Allow-Origin"], "http://localhost:5173")

        blocked = self.client.options(
            "/api/auth/token/login/",
            HTTP_ORIGIN="http://evil.example.com",
            HTTP_ACCESS_CONTROL_REQUEST_METHOD="POST",
        )
        self.assertNotIn("Access-Control-Allow-Origin", blocked)

    def test_token_lifecycle_profile_edit_and_group_membership(self):
        auth = "/api/auth/"
        password = get_random_string(16) + "!1"
        register_payload = {
            "username": "alice",
            "email": "alice@example.com",
            "first_name": "Алиса",
            "last_name": "Соколова",
            "password": password,
        }
        self.assertEqual(self.client.post(auth + "users/", register_payload).status_code, 201)
        login = self.client.post(auth + "token/login/", {"username": "alice", "password": password})
        self.assertEqual(login.status_code, 200)
        self.client.credentials(HTTP_AUTHORIZATION="Token " + login.data["auth_token"])
        user = get_user_model().objects.get(username="alice")
        for operator in (False, True):
            if operator:
                user.groups.add(Group.objects.get(name=OPERATORS_GROUP_NAME))
            me = self.client.get(auth + "users/me/")
            self.assertEqual(me.status_code, 200)
            data = me.json()
            self.assertEqual(data["id"], user.pk)
            self.assertEqual(data["username"], "alice")
            self.assertEqual(data["email"], "alice@example.com")
            self.assertEqual(data["first_name"], "Алиса")
            self.assertEqual(data["last_name"], "Соколова")
            self.assertEqual(data["is_operator"], operator)
            self.assertEqual(data["phone"], "")
            self.assertEqual(data["telegram"], "")
            self.assertEqual(data["bio"], "")
            self.assertEqual(data["avatar_url"], "")
            self.assertTrue(data["date_joined"])

        # Update user + profile fields via PATCH /api/auth/users/me/
        patched = self.client.patch(auth + "users/me/", {
            "first_name": "Алиса-Мария",
            "phone": "+7 (999) 123-45-67",
            "telegram": "@alice_3d",
            "bio": "Инженер прототипирования",
            "avatar_url": "https://example.com/avatar.png",
            "is_operator": False,  # read-only, must be ignored
        }, format="json")
        self.assertEqual(patched.status_code, 200)
        self.assertEqual(patched.data["first_name"], "Алиса-Мария")
        self.assertEqual(patched.data["phone"], "+7 (999) 123-45-67")
        self.assertEqual(patched.data["telegram"], "@alice_3d")
        self.assertEqual(patched.data["bio"], "Инженер прототипирования")
        self.assertEqual(patched.data["avatar_url"], "https://example.com/avatar.png")
        self.assertTrue(patched.data["is_operator"])

        bad_avatar = self.client.patch(auth + "users/me/", {"avatar_url": "not-a-url"}, format="json")
        self.assertEqual(bad_avatar.status_code, 400)

        new_password = get_random_string(16) + "!2"
        change = self.client.post(auth + "users/set_password/", {
            "current_password": password, "new_password": new_password,
        })
        self.assertEqual(change.status_code, 204)
        self.assertEqual(self.client.post(auth + "token/logout/").status_code, 204)
        self.assertEqual(self.client.get(auth + "users/me/").status_code, 401)
        fresh = APIClient()
        self.assertEqual(fresh.post(auth + "token/login/", {"username": "alice", "password": password}).status_code, 400)
        self.assertEqual(fresh.post(auth + "token/login/", {"username": "alice", "password": new_password}).status_code, 200)


class OrderAPITests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        users = get_user_model().objects
        cls.owner = users.create_user("owner", first_name="Алексей", last_name="Морозов")
        cls.other = users.create_user("other", first_name="Анна", last_name="Смирнова")
        cls.operator = users.create_user("operator", first_name="Иван", last_name="Конанчук")
        cls.second_operator = users.create_user("second")
        Group.objects.get(name=OPERATORS_GROUP_NAME).user_set.add(cls.operator, cls.second_operator)
        cls.pla = Material.objects.create(name="PLA")
        cls.petg = Material.objects.create(name="PETG")
        cls.printer_data = dict(name="MK4", width_mm=250, depth_mm=210, height_mm=220, max_speed_mm_s=200)
        cls.printer = Printer.objects.create(**cls.printer_data)
        cls.small_printer = Printer.objects.create(name="Mini", width_mm=70, depth_mm=70, height_mm=70, max_speed_mm_s=120)
        cls.case_model = PartModel.objects.create(
            owner=cls.owner, name="Корпус", file_format="STL", file_url="models/case.stl",
            width_mm=80, depth_mm=60, height_mm=40, layer_height_mm=Decimal("0.20"), infill_percent=20,
        )
        cls.lid_model = PartModel.objects.create(
            owner=cls.owner, name="Крышка", file_format="3MF", file_url="models/lid.3mf",
            width_mm=80, depth_mm=60, height_mm=15, layer_height_mm=Decimal("0.16"), infill_percent=30,
        )
        cls.mount_model = PartModel.objects.create(
            owner=cls.owner, name="Крепление", file_format="OBJ", file_url="models/mount.obj",
            width_mm=45, depth_mm=30, height_mm=25, layer_height_mm=Decimal("0.16"), infill_percent=40,
        )
        cls.other_model = PartModel.objects.create(
            owner=cls.other, name="Чужая деталь", file_format="STL", file_url="models/other.stl",
            width_mm=30, depth_mm=30, height_mm=30, layer_height_mm=Decimal("0.20"), infill_percent=20,
        )
        cls.parts = [
            dict(part_model_id=cls.case_model.pk, material_id=cls.pla.pk, quantity=2),
            dict(part_model_id=cls.lid_model.pk, material_id=cls.pla.pk, quantity=3),
            dict(part_model_id=cls.mount_model.pk, material_id=cls.petg.pk, quantity=4),
        ]

    def request_api(self, method, path, expected, data=None):
        response = getattr(self.client, method)("/api/" + path, data=data, format="json")
        self.assertEqual(response.status_code, expected, (method, path, response.data))
        return response.data

    def create_order(self):
        self.client.force_authenticate(self.owner)
        order = self.request_api("post", "orders/", 201, {"items": self.parts})
        self.assertEqual(order["client_id"], self.owner.id)
        self.assertEqual(order["client_username"], self.owner.username)
        self.assertEqual(order["client_full_name"], "Алексей Морозов")
        self.assertIsNone(order["operator_id"])
        self.assertEqual(order["status"], "new")
        return f"orders/{order['id']}/", order

    def test_part_models_crud_and_permissions(self):
        self.client = APIClient()
        self.request_api("get", "part-models/", 401)
        payload = dict(
            name=" Держатель ", file_format="STL", file_url=" models/holder.stl ",
            width_mm=50, depth_mm=40, height_mm=30, layer_height_mm="0.20", infill_percent=25,
        )
        self.client.force_authenticate(self.owner)
        for bad in (
            {**payload, "name": "   "},
            {**payload, "file_url": "   "},
            {**payload, "file_format": "STEP"},
            {**payload, "width_mm": 0},
            {**payload, "layer_height_mm": "1.20"},
            {**payload, "infill_percent": 101},
            {**payload, "owner_id": self.other.id},
        ):
            self.request_api("post", "part-models/", 400, bad)
        created = self.request_api("post", "part-models/", 201, payload)
        self.assertEqual(created["owner_id"], self.owner.id)
        self.assertEqual(created["name"], "Держатель")
        self.assertEqual(created["file_url"], "models/holder.stl")
        self.assertFalse(created["used_in_orders"])
        detail = f"part-models/{created['id']}/"
        self.assertEqual(self.request_api("patch", detail, 200, {"infill_percent": 50})["infill_percent"], 50)
        self.client.force_authenticate(self.other)
        other_list = self.request_api("get", "part-models/", 200)
        self.assertEqual([item["id"] for item in other_list], [self.other_model.id])
        for method in ("get", "patch", "put", "delete"):
            self.request_api(method, detail, 403)
        self.client.force_authenticate(self.operator)
        all_ids = {item["id"] for item in self.request_api("get", "part-models/", 200)}
        self.assertIn(created["id"], all_ids)
        self.assertIn(self.other_model.id, all_ids)
        self.request_api("get", detail, 200)
        self.request_api("patch", detail, 403, {"infill_percent": 60})
        self.request_api("delete", detail, 403)
        self.client.force_authenticate(self.owner)
        self.request_api("delete", detail, 204)
        self.request_api("get", detail, 404)

    def test_permissions_search_and_missing_orders(self):
        path, order = self.create_order()
        self.client = APIClient()
        self.request_api("get", "materials/", 401)
        self.request_api("get", "orders/", 401)
        forbidden = [("post", "materials/"), ("get", "printers/"), ("post", "printers/"),
                     ("post", path + "take/"), ("get", path + "jobs/"), ("post", path + "jobs/"),
                     ("post", path + "complete/")]
        for method in ("put", "patch", "delete"):
            forbidden.append((method, f"materials/{self.pla.pk}/"))
        for method in ("get", "put", "patch", "delete"):
            forbidden.append((method, f"printers/{self.printer.pk}/"))
        for report in ("orders-by-status", "orders-by-material", "printed-items", "avg-completion-time"):
            forbidden.append(("get", f"reports/{report}/"))
        for method, url in forbidden:
            self.request_api(method, url, 401)
        self.client.force_authenticate(self.other)
        for method, url in forbidden:
            self.request_api(method, url, 403)
        for method in ("get", "patch", "put", "delete"):
            self.request_api(method, path, 403)
        for suffix in ("items/", "materials/"):
            self.request_api("get", path + suffix, 403)
        self.assertEqual(self.request_api("get", "orders/", 200), [])
        self.request_api("post", "orders/", 403, {"items": [self.parts[0]]})
        for user in (self.owner, self.operator):
            self.client.force_authenticate(user)
            for suffix in ("", "items/", "materials/"):
                self.request_api("get", "orders/999999/" + suffix, 404)
        self.assertEqual(self.request_api("get", "orders/?status=new", 200)[0]["id"], order["id"])
        self.assertEqual(self.request_api("get", f"orders/?search=№{order['id']}", 200)[0]["id"], order["id"])
        self.assertEqual(self.request_api("get", "orders/?search=Морозов", 200)[0]["id"], order["id"])
        self.assertEqual(self.request_api("get", "orders/?search=Корпус", 200)[0]["id"], order["id"])
        self.assertEqual(self.request_api("get", "orders/?search=Несуществующий", 200), [])
        self.assertEqual(self.request_api("get", "orders/?status=in_progress", 200), [])
        self.request_api("get", "orders/?status=wrong", 400)
        for suffix, method in (("take/", "post"), ("jobs/", "get"), ("jobs/", "post"), ("complete/", "post")):
            self.request_api(method, "orders/999999/" + suffix, 404)
        self.request_api("patch", path, 403)
        self.request_api("delete", path, 403)

    def test_catalogs(self):
        self.client.force_authenticate(self.owner)
        self.request_api("get", "materials/", 200)
        self.request_api("get", f"materials/{self.pla.pk}/", 200)
        self.client.force_authenticate(self.operator)
        for catalog, payload, existing in (("materials", {}, "PLA"), ("printers", self.printer_data, "MK4")):
            path = catalog + "/"
            self.request_api("get", path, 200)
            for name in ("   ", " " + existing + " "):
                self.request_api("post", path, 400, {**payload, "name": name})
            entry = self.request_api("post", path, 201, {**payload, "name": " Extra "})
            self.assertEqual(entry["name"], "Extra")
            detail = f"{path}{entry['id']}/"
            self.assertEqual(self.request_api("get", detail, 200), entry)
            self.request_api("put", detail, 200, {**payload, "name": "Changed"})
            self.request_api("patch", detail, 200, {"name": "Updated"})
            self.request_api("delete", detail, 204)
            self.request_api("get", detail, 404)
        for field in ("width_mm", "depth_mm", "height_mm", "max_speed_mm_s"):
            self.request_api("patch", f"printers/{self.printer.pk}/", 400, {field: 0})

    def test_create_and_replace_items_atomically(self):
        self.client.force_authenticate(self.owner)
        invalid = {"items": [self.parts[0], {**self.parts[1], "quantity": 0}]}
        for payload in ({}, {"items": []}, invalid, {"items": self.parts, "client_id": self.other.id}):
            self.request_api("post", "orders/", 400, payload)
        self.request_api("post", "orders/", 403, {"items": [
            dict(part_model_id=self.other_model.pk, material_id=self.pla.pk, quantity=1),
        ]})
        self.assertFalse(PrintOrder.objects.exists())
        self.assertFalse(PrintOrderItem.objects.exists())
        path, order = self.create_order()
        self.assertTrue(self.request_api("get", f"part-models/{self.case_model.pk}/", 200)["used_in_orders"])
        self.request_api("patch", f"part-models/{self.case_model.pk}/", 409, {"infill_percent": 50})
        self.request_api("delete", f"part-models/{self.case_model.pk}/", 409)
        for method in ("patch", "put"):
            self.request_api(method, path, 400, invalid)
            self.request_api(method, path, 400, {"items": []})
            order = self.request_api(method, path, 200, {"items": self.parts[:1]})
            self.assertEqual(len(order["items"]), 1)
        self.request_api("delete", path, 204)
        self.assertFalse(PrintOrderItem.objects.exists())
        self.assertEqual(
            self.request_api("patch", f"part-models/{self.case_model.pk}/", 200, {"infill_percent": 35})["infill_percent"],
            35,
        )

    def test_print_job_lifecycle_printer_occupancy_and_nested_responses(self):
        path, order = self.create_order()
        ids = [item["id"] for item in order["items"]]
        other_path, other_order = self.create_order()
        self.client.force_authenticate(self.operator)
        self.request_api("post", path + "jobs/", 409)
        self.request_api("post", path + "complete/", 409)
        taken = self.request_api("post", path + "take/", 200)
        self.assertEqual((taken["operator_id"], taken["status"]), (self.operator.id, "in_progress"))
        self.request_api("post", path + "take/", 409)
        self.client.force_authenticate(self.second_operator)
        self.request_api("post", path + "jobs/", 403)
        self.request_api("post", path + "complete/", 403)
        self.client.force_authenticate(self.owner)
        self.request_api("patch", path, 409, {"items": self.parts})
        self.request_api("delete", path, 409)

        self.client.force_authenticate(self.operator)
        base = dict(item_id=ids[0], printer_id=self.printer.pk, planned_qty=1, estimated_duration_min=180)
        for change in (
            {"item_id": other_order["items"][0]["id"]},
            {"item_id": 999999},
            {"printer_id": 999999},
            {"printer_id": self.small_printer.pk},
            {"planned_qty": 0},
            {"estimated_duration_min": 0},
        ):
            self.request_api("post", path + "jobs/", 400, {**base, **change})

        # Start job 1 (planned 1) -> printer becomes busy, cannot start another on same printer
        j1 = self.request_api("post", path + "jobs/", 201, base)
        self.assertEqual(j1["status"], "printing")
        self.assertIsNone(j1["finished_at"])
        self.assertIsNone(j1["actual_duration_min"])
        printer_state = self.request_api("get", f"printers/{self.printer.pk}/", 200)
        self.assertTrue(printer_state["is_busy"])
        self.assertEqual(printer_state["active_job"]["id"], j1["id"])
        self.assertEqual(printer_state["active_job"]["order_id"], order["id"])
        self.request_api("post", path + "jobs/", 409, base)
        self.request_api("post", path + "complete/", 409)

        # Client can see active job on own order detail
        self.client.force_authenticate(self.owner)
        client_card = self.request_api("get", path, 200)
        self.assertEqual(client_card["active_jobs_count"], 1)
        self.assertEqual(client_card["items"][0]["in_progress_qty"], 1)
        self.assertEqual(client_card["items"][0]["jobs"][0]["status"], "printing")

        # Another operator cannot finish job
        self.client.force_authenticate(self.second_operator)
        self.request_api("post", f"{path}jobs/{j1['id']}/finish/", 403, {"status": "completed", "printed_qty": 1})

        # Finish job 1 as defect (0 good parts) -> frees printer
        self.client.force_authenticate(self.operator)
        self.request_api("post", f"{path}jobs/{j1['id']}/finish/", 400, {"status": "completed", "printed_qty": 2})
        j1_done = self.request_api("post", f"{path}jobs/{j1['id']}/finish/", 200, {"status": "completed", "printed_qty": 0})
        self.assertEqual(j1_done["status"], "completed")
        self.assertEqual(j1_done["printed_qty"], 0)
        self.assertIsNotNone(j1_done["finished_at"])
        self.assertIsNotNone(j1_done["actual_duration_min"])
        # Cannot finish twice
        self.request_api("post", f"{path}jobs/{j1['id']}/finish/", 409, {"status": "completed", "printed_qty": 0})
        self.assertFalse(self.request_api("get", f"printers/{self.printer.pk}/", 200)["is_busy"])

        # Start job 2 (planned 2) and cancel early with 1 good part
        j2 = self.request_api("post", path + "jobs/", 201, {**base, "planned_qty": 2})
        j2_cancel = self.request_api(
            "post", f"{path}jobs/{j2['id']}/finish/", 200, {"status": "cancelled", "printed_qty": 1},
        )
        self.assertEqual(j2_cancel["status"], "cancelled")
        self.assertEqual(j2_cancel["printed_qty"], 1)

        # Cannot plan 2 more on item 0 (only 1 remaining)
        self.request_api("post", path + "jobs/", 409, {**base, "planned_qty": 2})
        # Finish remaining items
        j3 = self.request_api("post", path + "jobs/", 201, {**base, "planned_qty": 1})
        self.request_api("post", f"{path}jobs/{j3['id']}/finish/", 200, {"status": "completed", "printed_qty": 1})
        j4 = self.request_api("post", path + "jobs/", 201, {**base, "item_id": ids[1], "planned_qty": 3})
        self.request_api("post", f"{path}jobs/{j4['id']}/finish/", 200, {"status": "completed", "printed_qty": 3})
        j5 = self.request_api(
            "post", path + "jobs/", 201,
            {"item_id": ids[2], "printer_id": self.small_printer.pk, "planned_qty": 4, "estimated_duration_min": 90},
        )
        # Order still cannot complete while j5 is printing
        self.request_api("post", path + "complete/", 409)
        self.request_api("post", f"{path}jobs/{j5['id']}/finish/", 200, {"status": "completed", "printed_qty": 4})

        done = self.request_api("post", path + "complete/", 200)
        self.assertEqual(done["status"], "completed")
        self.assertIsNotNone(done["completed_at"])
        self.request_api("post", path + "jobs/", 409, base)
        self.request_api("post", path + "complete/", 409)

        jobs = self.request_api("get", path + "jobs/", 200)
        self.assertEqual(len(jobs), 5)
        self.assertEqual(
            set(jobs[0]),
            {
                "id", "item_id", "part_model_id", "part_name", "printer_id", "printer_name",
                "status", "planned_qty", "printed_qty", "estimated_duration_min",
                "started_at", "finished_at", "actual_duration_min",
            },
        )
        card = self.request_api("get", path, 200)
        self.assertEqual(card["items"][0]["jobs"], jobs[:3])
        self.assertEqual([item["printed_qty"] for item in card["items"]], [2, 3, 4])
        for detail in (f"materials/{self.pla.id}/", f"printers/{self.printer.id}/"):
            self.assertTrue(self.request_api("delete", detail, 409)["detail"])
        expected_models = [self.case_model, self.lid_model, self.mount_model]
        for user in (self.owner, self.operator):
            self.client.force_authenticate(user)
            common = {"id": order["id"], "status": "completed"}
            items_resp = self.request_api("get", path + "items/", 200)
            self.assertEqual((items_resp["id"], items_resp["status"]), (order["id"], "completed"))
            self.assertEqual(len(items_resp["items"]), 3)
            for item_data, pk, part, model in zip(items_resp["items"], ids, self.parts, expected_models):
                self.assertEqual(item_data["id"], pk)
                self.assertEqual(item_data["material_id"], part["material_id"])
                self.assertEqual(item_data["quantity"], part["quantity"])
                self.assertEqual(item_data["part_model"]["id"], model.pk)
            self.assertEqual(
                self.request_api("get", path + "materials/", 200),
                {**common, "materials": [{"id": self.pla.id, "name": "PLA"}, {"id": self.petg.id, "name": "PETG"}]},
            )
        self.client.force_authenticate(self.owner)
        self.request_api("put", path, 409, {"items": self.parts})
        self.request_api("delete", path, 409)

    def test_new_order_with_existing_job_and_empty_active_order(self):
        path, order = self.create_order()
        now = timezone.now()
        PrintJob.objects.create(
            item_id=order["items"][0]["id"],
            printer=self.printer,
            status=PrintJob.Status.COMPLETED,
            planned_qty=1,
            estimated_duration_min=30,
            started_at=now,
            finished_at=now,
            printed_qty=0,
        )
        self.request_api("delete", path, 409)
        empty = PrintOrder.objects.create(client=self.owner, operator=self.operator, status="in_progress")
        self.client.force_authenticate(self.operator)
        self.request_api("post", f"orders/{empty.id}/complete/", 409)
