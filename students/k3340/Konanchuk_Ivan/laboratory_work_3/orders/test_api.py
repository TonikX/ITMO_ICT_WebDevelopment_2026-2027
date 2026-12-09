from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.utils import timezone
from django.utils.crypto import get_random_string
from rest_framework.test import APIClient, APITestCase

from .models import Material, PartModel, Printer, PrintJob, PrintOrder, PrintOrderItem
from .permissions import OPERATORS_GROUP_NAME


class AuthenticationTests(APITestCase):
    def test_token_lifecycle_and_group_membership(self):
        auth = "/api/auth/"
        credentials = {"username": "alice", "password": get_random_string(16) + "!1"}
        self.assertEqual(self.client.post(auth + "users/", credentials).status_code, 201)
        login = self.client.post(auth + "token/login/", credentials)
        self.assertEqual(login.status_code, 200)
        self.client.credentials(HTTP_AUTHORIZATION="Token " + login.data["auth_token"])
        user = get_user_model().objects.get(username="alice")
        for operator in (False, True):
            if operator:
                user.groups.add(Group.objects.get(name=OPERATORS_GROUP_NAME))
            me = self.client.get(auth + "users/me/")
            self.assertEqual(me.status_code, 200)
            self.assertEqual(me.json(), {"id": user.pk, "username": "alice", "email": "", "is_operator": operator})
        new_password = get_random_string(16) + "!2"
        change = self.client.post(auth + "users/set_password/", {
            "current_password": credentials["password"], "new_password": new_password,
        })
        self.assertEqual(change.status_code, 204)
        self.assertEqual(self.client.post(auth + "token/logout/").status_code, 204)
        self.assertEqual(self.client.get(auth + "users/me/").status_code, 401)
        fresh = APIClient()
        self.assertEqual(fresh.post(auth + "token/login/", credentials).status_code, 400)
        credentials["password"] = new_password
        self.assertEqual(fresh.post(auth + "token/login/", credentials).status_code, 200)


class OrderAPITests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        users = get_user_model().objects
        cls.owner = users.create_user("owner")
        cls.other = users.create_user("other")
        cls.operator = users.create_user("operator")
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

    def test_permissions_and_missing_orders(self):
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
        self.request_api("patch", f"part-models/{self.case_model.pk}/", 409, {"infill_percent": 50})
        self.request_api("delete", f"part-models/{self.case_model.pk}/", 409)
        for method in ("patch", "put"):
            self.request_api(method, path, 400, invalid)
            self.request_api(method, path, 400, {"items": []})
            self.assertEqual(self.request_api("get", path, 200), order)
            order = self.request_api(method, path, 200, {"items": self.parts[:1]})
            self.assertEqual(len(order["items"]), 1)
        self.request_api("delete", path, 204)
        self.assertFalse(PrintOrderItem.objects.exists())
        self.assertEqual(
            self.request_api("patch", f"part-models/{self.case_model.pk}/", 200, {"infill_percent": 35})["infill_percent"],
            35,
        )

    def test_lifecycle_and_nested_responses(self):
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
        base = dict(item_id=ids[0], printer_id=self.printer.pk, printed_at=order["created_at"], printed_qty=1)
        for change in ({"item_id": other_order["items"][0]["id"]}, {"item_id": 999999}, {"printer_id": 999999},
                       {"printer_id": self.small_printer.pk},
                       {"printed_qty": -1}, {"printed_at": "invalid"}, {"printed_at": "2000-01-01T00:00:00"},
                       {"printed_at": (timezone.now() + timedelta(days=1)).isoformat()}):
            self.request_api("post", path + "jobs/", 400, {**base, **change})
        self.request_api("post", path + "jobs/", 400, {k: v for k, v in base.items() if k != "printed_at"})
        for item_id, qty in ((ids[0], 0), (ids[0], 1), (ids[0], 1), (ids[1], 3)):
            self.request_api("post", path + "jobs/", 201, {**base, "item_id": item_id, "printed_qty": qty})
            self.request_api("post", path + "complete/", 409)
        self.request_api("post", path + "jobs/", 409, base)
        self.request_api("post", path + "jobs/", 201, {**base, "item_id": ids[2], "printer_id": self.small_printer.pk, "printed_qty": 4})
        done = self.request_api("post", path + "complete/", 200)
        self.assertEqual(done["status"], "completed")
        self.assertIsNotNone(done["completed_at"])
        self.request_api("post", path + "jobs/", 409, base)
        self.request_api("post", path + "complete/", 409)
        jobs = self.request_api("get", path + "jobs/", 200)
        self.assertEqual(len(jobs), 5)
        self.assertEqual(
            set(jobs[0]),
            {"id", "item_id", "part_model_id", "part_name", "printer_id", "printer_name", "printed_at", "printed_qty"},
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
                self.assertEqual(item_data["part_model"]["name"], model.name)
                self.assertEqual(item_data["part_model"]["file_format"], model.file_format)
                self.assertEqual(item_data["part_model"]["width_mm"], model.width_mm)
            self.assertEqual(self.request_api("get", path + "materials/", 200),
                             {**common, "materials": [{"id": self.pla.id, "name": "PLA"},
                                                     {"id": self.petg.id, "name": "PETG"}]})
        self.client.force_authenticate(self.owner)
        self.request_api("put", path, 409, {"items": self.parts})
        self.request_api("delete", path, 409)

    def test_new_order_with_existing_job_and_empty_active_order(self):
        path, order = self.create_order()
        PrintJob.objects.create(item_id=order["items"][0]["id"], printer=self.printer,
                                printed_at=timezone.now(), printed_qty=0)
        self.request_api("delete", path, 409)
        empty = PrintOrder.objects.create(client=self.owner, operator=self.operator, status="in_progress")
        self.client.force_authenticate(self.operator)
        self.request_api("post", f"orders/{empty.id}/complete/", 409)
