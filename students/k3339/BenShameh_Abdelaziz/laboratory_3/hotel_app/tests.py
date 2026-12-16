import datetime

from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from .models import Floor, Guest, Room, RoomType


class HotelApiTests(APITestCase):
    def setUp(self):
        user = get_user_model().objects.create_user("admin", password="pass12345")
        self.client.force_authenticate(user)
        self.single = RoomType.objects.create(name="одноместный", places=1, price_per_day=1000)
        self.double = RoomType.objects.create(name="двухместный", places=2, price_per_day=1800)
        self.f1 = Floor.objects.create(number=1)
        self.f2 = Floor.objects.create(number=2)
        self.r101 = Room.objects.create(room_type=self.single, floor=self.f1, room_number="101", phone="101")
        self.r201 = Room.objects.create(room_type=self.double, floor=self.f2, room_number="201", phone="201")
        self.g = [
            Guest.objects.create(passport=f"P{i}", last_name=f"Фам{i}", first_name="Имя", city=c)
            for i, c in enumerate(["Москва", "Москва", "Казань"])
        ]

    def stay(self, room, guests, check_in, check_out=None):
        return self.client.post("/api/stays/", {
            "room": room.pk, "guests": [g.pk for g in guests],
            "check_in": check_in, "check_out": check_out}, format="json")

    def test_auth_required_and_djoser_flow(self):
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get("/api/rooms/").status_code, 401)
        r = self.client.post("/auth/users/", {"username": "u1", "password": "Str0ng-pass!"})
        self.assertEqual(r.status_code, 201)
        t = self.client.post("/auth/token/login/", {"username": "u1", "password": "Str0ng-pass!"})
        self.assertEqual(t.status_code, 200)
        self.client.credentials(HTTP_AUTHORIZATION="Token " + t.data["auth_token"])
        me = self.client.get("/auth/users/me/")
        self.assertEqual(me.data["username"], "u1")
        self.assertEqual(self.client.get("/api/rooms/").status_code, 200)

    def test_several_guests_in_one_stay(self):
        r = self.stay(self.r201, self.g[:2], "2026-01-10")
        self.assertEqual(r.status_code, 201, r.data)
        detail = self.client.get(f"/api/stays/{r.data['id']}/").data
        self.assertEqual(len(detail["guests"]), 2)
        self.assertEqual(detail["room"]["room_type"]["name"], "двухместный")

    def test_capacity_and_overlap(self):
        self.assertEqual(self.stay(self.r101, self.g[:2], "2026-01-10").status_code, 400)
        self.assertEqual(self.stay(self.r101, [self.g[0]], "2026-01-10", "2026-01-15").status_code, 201)
        # тот же номер в пересекающийся период
        self.assertEqual(self.stay(self.r101, [self.g[1]], "2026-01-12").status_code, 400)
        # тот же клиент в другом номере в те же дни
        self.assertEqual(self.stay(self.r201, [self.g[0]], "2026-01-12").status_code, 400)
        # заезд в день выезда разрешён
        self.assertEqual(self.stay(self.r101, [self.g[1]], "2026-01-15").status_code, 201)

    def test_check_out_and_free_rooms(self):
        s = self.stay(self.r101, [self.g[0]], "2026-01-10").data["id"]
        free = self.client.get("/api/rooms/free/").data
        self.assertEqual(free["count"], 1)
        self.assertEqual(free["rooms"][0]["room_number"], "201")
        r = self.client.post(f"/api/stays/{s}/check-out/", {"check_out": "2026-01-20"})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(self.client.get("/api/rooms/free/").data["count"], 2)
        self.assertEqual(self.client.post(f"/api/stays/{s}/check-out/").status_code, 400)

    def test_employee_hire_fire_schedule(self):
        e = self.client.post("/api/employees/", {"last_name": "Иванова", "first_name": "Анна"}).data
        self.assertTrue(e["is_active"])
        url = "/api/cleaning-schedule/"
        ok = self.client.post(url, {"employee": e["id"], "floor": self.f1.pk, "weekday": 1})
        self.assertEqual(ok.status_code, 201)
        # в один день один этаж
        dup = self.client.post(url, {"employee": e["id"], "floor": self.f2.pk, "weekday": 1})
        self.assertEqual(dup.status_code, 400)
        self.assertEqual(self.client.post(url, {"employee": e["id"], "floor": self.f2.pk, "weekday": 8}).status_code, 400)
        nested = self.client.get(f"/api/employees/{e['id']}/schedule/").data
        self.assertEqual(nested[0]["floor"]["number"], 1)
        self.assertEqual(self.client.post(f"/api/employees/{e['id']}/fire/").status_code, 200)
        late = self.client.post(url, {"employee": e["id"], "floor": self.f2.pk, "weekday": 2})
        self.assertEqual(late.status_code, 400)

    def test_protected_delete(self):
        self.stay(self.r101, [self.g[0]], "2026-01-10")
        self.assertEqual(self.client.delete(f"/api/rooms/{self.r101.pk}/").status_code, 409)
        self.assertEqual(self.client.delete(f"/api/guests/{self.g[0].pk}/").status_code, 409)

    def test_analytics(self):
        self.stay(self.r201, self.g[:2], "2026-01-10", "2026-01-20")
        self.stay(self.r101, [self.g[2]], "2026-01-15", "2026-01-25")
        e = self.client.post("/api/employees/", {"last_name": "Петров", "first_name": "Пётр"}).data
        self.client.post("/api/cleaning-schedule/", {"employee": e["id"], "floor": self.f2.pk, "weekday": 3})

        city = self.client.get("/api/analytics/guests-by-city/?city=Москва").data
        self.assertEqual(city["count"], 2)
        self.assertEqual(self.client.get("/api/analytics/guests-by-city/").data[0]["city"], "Москва")

        cl = self.client.get(f"/api/analytics/cleaners/?guest={self.g[0].pk}&weekday=3").data
        self.assertEqual(cl[0]["employees"][0]["last_name"], "Петров")
        self.assertEqual(self.client.get(f"/api/analytics/cleaners/?guest={self.g[0].pk}&weekday=4").data[0]["employees"], [])

        co = self.client.get(f"/api/analytics/cohabitants/?guest={self.g[0].pk}").data
        self.assertEqual({c["city"] for c in co}, {"Москва", "Казань"})
        co2 = self.client.get(f"/api/analytics/cohabitants/?guest={self.g[0].pk}&date_from=2026-01-21").data
        self.assertEqual(co2, [])

        inroom = self.client.get(f"/api/rooms/{self.r201.pk}/guests/?date_from=2026-01-19&date_to=2026-02-01").data
        self.assertEqual(len(inroom), 2)
        self.assertEqual(len(self.client.get(f"/api/rooms/{self.r201.pk}/guests/?date_from=2026-02-01").data), 0)

        self.assertEqual(len(self.client.get(f"/api/floors/{self.f2.pk}/rooms/").data), 1)
        self.assertEqual(len(self.client.get(f"/api/guests/{self.g[0].pk}/stays/").data), 1)
        self.assertEqual(len(self.client.get(f"/api/rooms/{self.r201.pk}/stays/").data), 1)

    def test_quarter_report(self):
        self.stay(self.r201, self.g[:2], "2026-03-30", "2026-04-03")  # пересекает границу кварталов
        q1 = self.client.get("/api/reports/quarterly/?quarter=1&year=2026").data
        q2 = self.client.get("/api/reports/quarterly/?quarter=2&year=2026").data
        row1 = next(r for r in q1["rooms"] if r["room"] == "201")
        row2 = next(r for r in q2["rooms"] if r["room"] == "201")
        self.assertEqual((row1["clients"], row1["nights"], row1["income"]), (2, 2, "3600.00"))
        self.assertEqual((row2["clients"], row2["nights"]), (2, 2))
        self.assertEqual(q1["total_income"], "3600.00")
        self.assertEqual(q1["floors"], [{"floor": 1, "rooms": 1}, {"floor": 2, "rooms": 1}])
        self.assertEqual(self.client.get("/api/reports/quarterly/?quarter=5").status_code, 400)
