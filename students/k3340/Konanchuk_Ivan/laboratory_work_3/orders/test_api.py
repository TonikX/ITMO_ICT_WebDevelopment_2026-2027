from datetime import timedelta

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.utils import timezone
from django.utils.crypto import get_random_string
from rest_framework.test import APIClient, APITestCase

from .models import Material, Printer, PrintJob, PrintOrder, PrintOrderItem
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
        cls.parts = [
            dict(part_name="Корпус", material_id=cls.pla.pk, quantity=2),
            dict(part_name="Крышка", material_id=cls.pla.pk, quantity=3),
            dict(part_name="Крепление", material_id=cls.petg.pk, quantity=4),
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
        self.assertFalse(PrintOrder.objects.exists())
        self.assertFalse(PrintOrderItem.objects.exists())
        path, order = self.create_order()
        for method in ("patch", "put"):
            self.request_api(method, path, 400, invalid)
            self.request_api(method, path, 400, {"items": []})
            self.assertEqual(self.request_api("get", path, 200), order)
            order = self.request_api(method, path, 200, {"items": self.parts[:1]})
            self.assertEqual(len(order["items"]), 1)
        self.request_api("delete", path, 204)
        self.assertFalse(PrintOrderItem.objects.exists())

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
                       {"printed_qty": -1}, {"printed_at": "invalid"}, {"printed_at": "2000-01-01T00:00:00"},
                       {"printed_at": (timezone.now() + timedelta(days=1)).isoformat()}):
            self.request_api("post", path + "jobs/", 400, {**base, **change})
        self.request_api("post", path + "jobs/", 400, {k: v for k, v in base.items() if k != "printed_at"})
        for item_id, qty in ((ids[0], 0), (ids[0], 1), (ids[0], 1), (ids[1], 3)):
            self.request_api("post", path + "jobs/", 201, {**base, "item_id": item_id, "printed_qty": qty})
            self.request_api("post", path + "complete/", 409)
        self.request_api("post", path + "jobs/", 409, base)
        self.request_api("post", path + "jobs/", 201, {**base, "item_id": ids[2], "printed_qty": 4})
        done = self.request_api("post", path + "complete/", 200)
        self.assertEqual(done["status"], "completed")
        self.assertIsNotNone(done["completed_at"])
        self.request_api("post", path + "jobs/", 409, base)
        self.request_api("post", path + "complete/", 409)
        jobs = self.request_api("get", path + "jobs/", 200)
        self.assertEqual(len(jobs), 5)
        self.assertEqual(set(jobs[0]), {"id", "item_id", "part_name", "printer_id", "printer_name", "printed_at", "printed_qty"})
        card = self.request_api("get", path, 200)
        self.assertEqual(card["items"][0]["jobs"], jobs[:3])
        self.assertEqual([item["printed_qty"] for item in card["items"]], [2, 3, 4])
        for detail in (f"materials/{self.pla.id}/", f"printers/{self.printer.id}/"):
            self.assertTrue(self.request_api("delete", detail, 409)["detail"])
        for user in (self.owner, self.operator):
            self.client.force_authenticate(user)
            common = {"id": order["id"], "status": "completed"}
            self.assertEqual(self.request_api("get", path + "items/", 200),
                             {**common, "items": [dict(id=pk, **part) for pk, part in zip(ids, self.parts)]})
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
