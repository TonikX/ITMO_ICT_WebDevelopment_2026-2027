from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from .models import Broker, Lot, Manufacturer, Office, Product, TradeSession


class AccountTests(APITestCase):
    def test_token(self):
        credentials = {"username": "student", "password": "Test-7302-demo"}
        self.assertEqual(self.client.get("/api/lots/").status_code, 401)
        response = self.client.post("/api/auth/users/", credentials)
        self.assertEqual(response.status_code, 201, response.data)
        token = self.client.post("/api/auth/token/login/", credentials).data["auth_token"]
        self.client.credentials(HTTP_AUTHORIZATION="Token " + token)
        profile = "/api/auth/users/me/"
        self.assertEqual(self.client.get(profile).data["username"], "student")
        self.client.patch(profile, {"email": "test@example.org"})
        self.assertEqual(self.client.get(profile).data["email"], "test@example.org")
        self.assertEqual(self.client.post("/api/auth/token/logout/").status_code, 204)
        self.assertEqual(self.client.get(profile).status_code, 401)


class ExchangeTests(APITestCase):
    def setUp(self):
        self.client.force_authenticate(get_user_model().objects.create_user("broker"))
        self.office = Office.objects.create(office_name="Север")
        self.broker = Broker.objects.create(office=self.office, full_name="Иван Петров",
                                            monthly_office_fee=5)
        self.session = TradeSession.objects.create(started_at="2026-03-01T10:00:00+03:00")
        self.products = []
        for code, name in [("A", "Луг"), ("B", "Поле")]:
            manufacturer = Manufacturer.objects.create(manufacturer_name=name)
            self.products.append(Product.objects.create(
                manufacturer=manufacturer, product_code=code, product_name="Молоко",
                produced_on="2026-03-01", shelf_life_days=10, unit_of_measure="л"
            ))
        self.lot = {
            "trade_session": self.session.pk, "broker": self.broker.pk, "lot_number": "П1",
            "offered_on": "2026-03-01", "contract_signed_on": "2026-03-10",
            "shipped_on": "2026-03-11", "is_prepaid": True,
            "items": [{"product": self.products[0].pk, "quantity": "2.5", "unit_price": "40"}],
        }

    def create_lot(self, **changes):
        response = self.client.post("/api/lots/", {**self.lot, **changes}, format="json")
        self.assertEqual(response.status_code, 201, response.data)
        return response.data

    def report(self, name, **params):
        response = self.client.get(f"/api/reports/{name}/", params)
        self.assertEqual(response.status_code, 200, response.data)
        return response.json()

    def test_nested_data_and_last_item(self):
        office = self.client.get(f"/api/offices/{self.office.pk}/").data
        self.assertEqual(office["brokers"][0]["id"], self.broker.pk)
        lot = self.create_lot()
        url = f"/api/lots/{lot['id']}/"
        self.assertEqual(self.client.get(url).data["products"][0]["product_code"], "A")
        item_url = f"/api/lot-items/{lot['items'][0]['id']}/"
        self.assertEqual(self.client.delete(item_url).status_code, 400)
        self.assertEqual(self.client.delete(f"/api/offices/{self.office.pk}/").status_code, 400)
        self.assertEqual(self.client.patch(url, {"contract_signed_on": None}, format="json").status_code, 400)
        self.assertEqual(self.client.delete(url).status_code, 204)

    def test_invalid_lot(self):
        for changes in [{"items": []}, {"items": self.lot["items"] * 2},
                        {"shipped_on": "2026-03-09"}, {"contract_signed_on": "2026-02-28"}]:
            result = self.client.post("/api/lots/", {**self.lot, **changes}, format="json")
            self.assertEqual(result.status_code, 400)
        self.assertFalse(Lot.objects.exists())

    def test_dates_and_salary(self):
        self.create_lot()
        self.create_lot(lot_number="П2", is_prepaid=False, shipped_on="2026-04-02",
                        items=[{"product": self.products[1].pk, "quantity": 3, "unit_price": 50}])
        march = self.report("top-manufacturer", start="2026-03-10", end="2026-03-10")
        self.assertEqual(march[0]["revenue"], "100.00")
        april = self.report("top-manufacturer", start="2026-04-01", end="2026-04-30")
        self.assertEqual(april[0]["name"], "Поле")
        self.assertEqual([x["lot_number"] for x in self.report("expired")], ["П2"])
        salary = self.report("salaries", office=self.office.pk, year=2026, month=3)
        self.assertEqual(salary[0]["salary"], "20.00")
        self.assertEqual(self.report("volume", until="2026-03-01")[0]["amount"], 5.5)

    def test_latest_session_and_unoffered(self):
        self.create_lot()
        products = self.report("unoffered", office=self.office.pk)
        self.assertEqual([p["product_code"] for p in products], ["B"])
        latest = TradeSession.objects.create(started_at="2026-04-01T10:00:00+03:00")
        self.create_lot(lot_number="П3", trade_session=latest.pk, offered_on="2026-04-01",
                        contract_signed_on=None, shipped_on=None)
        report = self.report("latest-session")
        self.assertEqual(report["name_count"], 1)
        self.assertEqual(report["totals"], [{"unit": "л", "amount": 2.5}])
        self.assertEqual(report["items"][0]["lot_number"], "П3")
