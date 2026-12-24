from datetime import date, timedelta
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APITestCase

from .models import CleaningShift, Employee, Floor, Guest, Room, Stay


class HotelTests(APITestCase):
    def setUp(self):
        self.staff = get_user_model().objects.create(username="desk", is_staff=True)
        self.client.force_authenticate(self.staff)
        self.floor = Floor.objects.create(number=7)
        self.room = Room.objects.create(number="712", floor=self.floor, kind=2, phone="7712", daily_rate=1200)
        self.guest = Guest.objects.create(first_name="Ира", last_name="Ким", passport_number="ABC", city="Омск")
        self.today = timezone.localdate()
        self.start = self.today - timedelta(days=3)

    def visit(self):
        return self.client.post("/api/stays/", {"guest": self.guest.pk, "room": self.room.pk,
                                                "check_in": self.start, "daily_rate": 5})

    def test_registration_token_permissions_and_profile(self):
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get("/api/rooms/").status_code, 401)
        payload = {"username": "visitor", "password": "Guest-test-Q8n9!"}
        self.assertEqual(self.client.post("/auth/users/", payload).status_code, 201)
        token = self.client.post("/auth/token/login/", payload).data["auth_token"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token}")
        profile = self.client.patch("/auth/users/me/", {"first_name": "Ира", "is_staff": True}, format="json")
        self.assertFalse(profile.data["is_staff"])
        self.assertEqual(profile.data["first_name"], "Ира")
        self.assertEqual(self.client.get("/api/rooms/").status_code, 200)
        self.assertEqual(self.client.get("/api/guests/").status_code, 403)
        self.assertEqual(self.client.post("/api/floors/", {"number": 99}).status_code, 403)
        self.assertEqual(self.client.post("/auth/token/logout/").status_code, 204)
        self.assertEqual(self.client.get("/api/rooms/").status_code, 401)

    def test_nested_relations_and_rates(self):
        self.assertEqual(self.visit().status_code, 201)
        self.assertEqual(Stay.objects.get().daily_rate, 1200)
        for url in (f"/api/floors/{self.floor.pk}/", f"/api/guests/{self.guest.pk}/"):
            self.assertEqual(self.client.get(url).data["rooms"][0]["floor"], 7)
        self.assertEqual(self.client.delete(f"/api/rooms/{self.room.pk}/").status_code, 400)

    def test_shift_lookup_and_dismissal(self):
        self.visit()
        employee = Employee.objects.create(last_name="Кот", first_name="Ян")
        payload = {"employee": employee.pk, "floor": 7, "weekday": 3}
        self.assertEqual(self.client.post("/api/shifts/", payload).status_code, 201)
        self.assertEqual(self.client.post("/api/shifts/", payload).status_code, 400)
        url = f"/api/search/cleaners/?guest={self.guest.pk}&weekday=3"
        self.assertEqual(self.client.get(url).data[0]["employee_name"], "Кот Ян")
        self.assertEqual(CleaningShift.objects.get().floor, self.room.floor)
        self.client.delete(f"/api/employees/{employee.pk}/")
        self.assertEqual(self.client.get(url).data, [])

    def test_checkout_and_overlaps(self):
        visit = self.visit()
        self.assertEqual(self.visit().status_code, 400)
        self.assertEqual(self.client.get("/api/availability/").data["count"], 0)
        out = f"/api/stays/{visit.data['id']}/checkout/"
        self.assertEqual(self.client.post(out, {"check_out": self.start}).status_code, 400)
        self.assertEqual(self.client.post(out).status_code, 200)
        self.assertEqual(self.client.post(out).status_code, 400)
        self.assertEqual(self.client.get("/api/availability/").data["count"], 1)

    def test_intersection_and_history(self):
        self.visit()
        second = Room.objects.create(number="702", floor=self.floor, kind=1, phone="55", daily_rate=17)
        other = Guest.objects.create(first_name="Пётр", last_name="Белов", passport_number="Z", city="Омск")
        stay = Stay.objects.create(guest=other, room=second, check_in=self.start - timedelta(days=2),
                                   check_out=self.start, daily_rate=17)
        period = {"start": self.start, "end": self.today, "guest": self.guest.pk, "room": self.room.pk}
        self.assertEqual(self.client.get("/api/search/co-guests/", period).data, [])
        stay.check_out = self.today
        stay.save()
        self.assertEqual(self.client.get("/api/search/co-guests/", period).data[0]["id"], other.pk)
        self.assertEqual(len(self.client.get("/api/search/room-visits/", period).data), 1)
        self.assertEqual(self.client.get("/api/search/city/", {"city": "Омск"}).data["count"], 2)

    @patch("reception.views.timezone.localdate", return_value=date(2026, 4, 8))
    def test_report_splits_quarters(self, _):
        Stay.objects.create(guest=self.guest, room=self.room, check_in=date(2026, 3, 30),
                            check_out=date(2026, 4, 2), daily_rate=1000)
        for quarter, expected in [(1, "2000.00"), (2, "1000.00"), (3, "0.00")]:
            report = self.client.get("/api/reports/quarterly/", {"quarter": quarter}).data
            self.assertEqual(report["total_revenue"], expected)

    def test_cors(self):
        for origin, expected in (("http://127.0.0.1:5173", True), ("http://example.org", False)):
            response = self.client.options("/api/rooms/", HTTP_ORIGIN=origin, HTTP_ACCESS_CONTROL_REQUEST_METHOD="GET")
            self.assertEqual("Access-Control-Allow-Origin" in response, expected)

    def test_practice(self):
        skill = self.client.post("/api/practice/skills/", {"title": "Python"}).data
        response = self.client.post("/api/practice/warriors/", {"name": "Иван", "race": "s",
                                    "skills": [{"skill": skill["id"], "level": 4}]}, format="json")
        url = f"/api/practice/warriors/{response.data['id']}/"
        self.assertEqual(self.client.get(url).data["skills"][0]["title"], "Python")
        self.assertEqual(self.client.patch(url, {"level": 2}).data["level"], 2)
        self.assertEqual(self.client.delete(url).status_code, 204)
