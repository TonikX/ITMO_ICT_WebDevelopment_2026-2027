from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APITestCase

from .models import Floor, Guest, Room, RoomType


class HotelApiTests(APITestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user("manager", is_staff=True)
        self.client.force_authenticate(self.user)

    def test_staff_required(self):
        self.user.is_staff = False
        for path in ("rooms", "guests", "accommodations", "employees", "reports/quarterly"):
            with self.subTest(path=path):
                self.assertEqual(self.client.get(f"/api/{path}/").status_code, 403)
        for path in ("employees", "employees/1/dismiss", "check-in", "accommodations/1/check-out"):
            with self.subTest(path=path):
                self.assertEqual(self.client.post(f"/api/{path}/", {}).status_code, 403)

    def test_employee(self):
        data = {"last_name": "Иванова", "first_name": "Анна", "hired_on": "2020-01-01"}
        self.assertEqual(self.client.post("/api/employees/", dict(data, first_name=" ")).status_code, 400)
        response = self.client.post("/api/employees/", data)
        self.assertEqual(response.status_code, 201)
        url = f"/api/employees/{response.data['id']}/dismiss/"
        self.assertEqual(self.client.post(url, {}).data["dismissed_on"], timezone.localdate().isoformat())
        self.assertEqual(self.client.post(url, {}).status_code, 400)
        self.assertEqual(self.client.post("/api/employees/9999/dismiss/", {}).status_code, 404)

    def test_stay_across_quarters(self):
        room = Room.objects.create(number="101", floor=Floor.objects.create(number=1), phone="101",
                                   room_type=RoomType.objects.create(name="Стандарт", capacity=2, price_per_night=2000))
        guests = [Guest.objects.create(last_name="Петров", first_name="Иван", arrival_city="Москва",
                                       passport_series="1111", passport_number=str(i)).pk for i in (1, 2)]
        data = {"room": room.pk, "guests": guests, "check_in": "2025-03-31", "planned_check_out": "2025-04-04"}
        response = self.client.post("/api/check-in/", data, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(self.client.post("/api/check-in/", data, format="json").status_code, 400)
        url = f"/api/accommodations/{response.data['id']}/check-out/"
        self.assertEqual(self.client.post(url, {"actual_check_out": "2025-04-03"}).status_code, 200)
        for quarter, total, count in [(1, "2000.00", 2), (2, "4000.00", 2), (3, "0.00", 0)]:
            report = self.client.get("/api/reports/quarterly/", {"year": 2025, "quarter": quarter}).data
            self.assertEqual(report["total_revenue"], total)
            self.assertEqual(report["rooms"][0]["guest_count"], count)
            self.assertEqual(report["floors"][0]["room_count"], 1)
