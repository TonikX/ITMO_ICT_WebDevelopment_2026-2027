from datetime import date
from decimal import Decimal
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from rest_framework.test import APITestCase

from .models import CleaningSchedule, Employee, Floor, Guest, Room, RoomType, Stay, StayGuest


class HotelAPITests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.staff = get_user_model().objects.create_user("manager", password="TestPass890!", is_staff=True)
        cls.floor = Floor.objects.create(number=1)
        cls.floor2 = Floor.objects.create(number=2)
        cls.single = RoomType.objects.create(name="single", capacity=1, daily_price=Decimal("100"))
        cls.double = RoomType.objects.create(name="double", capacity=2, daily_price=Decimal("200"))
        cls.room = Room.objects.create(number="101", floor=cls.floor, room_type=cls.single, phone="101")
        cls.room2 = Room.objects.create(number="102", floor=cls.floor, room_type=cls.double, phone="102")
        cls.guests = [
            Guest.objects.create(passport_number=f"TEST{i}", last_name="Тест", first_name=f"Гость{i}")
            for i in range(4)
        ]
        cls.employee = Employee.objects.create(
            last_name="Уборщик", first_name="Анна", hired_on=date(2025, 1, 1)
        )

    def setUp(self):
        self.client.force_authenticate(self.staff)

    def create_stay(self, room=None, guests=None, start="2026-01-01", end="2026-01-04", **extra):
        return self.client.post(
            "/api/stays/",
            {
                "room": (room or self.room).pk,
                "check_in": start,
                "check_out": end,
                "occupants": [
                    {"guest": guest.pk, "origin_city": "Москва"} for guest in (guests or [self.guests[0]])
                ],
                **extra,
            },
            format="json",
        )

    def test_create_and_nested_relations(self):
        response = self.create_stay(room=self.room2, guests=self.guests[:2])
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(len(response.data["guests"]), 2)
        self.assertEqual(len(response.data["memberships"]), 2)
        self.assertEqual(Decimal(response.data["daily_rate"]), Decimal("200"))
        room = self.client.get(f"/api/rooms/{self.room2.pk}/").data
        self.assertEqual(room["stays"][0]["id"], response.data["id"])
        self.assertEqual(room["type_details"]["capacity"], 2)

    def test_capacity_failure_rolls_back_whole_stay(self):
        response = self.create_stay(guests=self.guests[:2])
        self.assertEqual(response.status_code, 400, response.data)
        self.assertEqual(Stay.objects.count(), 0)
        self.assertEqual(StayGuest.objects.count(), 0)

    def test_overlapping_room_rejected_and_adjacent_allowed(self):
        self.assertEqual(self.create_stay().status_code, 201)
        self.assertEqual(
            self.create_stay(guests=[self.guests[1]], start="2026-01-03", end="2026-01-05").status_code, 400
        )
        self.assertEqual(
            self.create_stay(guests=[self.guests[1]], start="2026-01-04", end="2026-01-05").status_code, 201
        )

    def test_guest_cannot_occupy_two_rooms(self):
        self.create_stay()
        self.assertEqual(self.create_stay(room=self.room2).status_code, 400)
        self.assertEqual(Stay.objects.count(), 1)

    def test_duplicate_guest_rejected(self):
        response = self.create_stay(room=self.room2, guests=[self.guests[0], self.guests[0]])
        self.assertEqual(response.status_code, 400)
        self.assertEqual(Stay.objects.count(), 0)

    def test_empty_stay_rejected(self):
        response = self.client.post(
            "/api/stays/", {"room": self.room.pk, "check_in": "2026-01-01", "occupants": []}, format="json"
        )
        self.assertEqual(response.status_code, 400)

    def test_invalid_and_partial_dates(self):
        self.assertEqual(self.create_stay(end="2026-01-01").status_code, 400)
        created = self.create_stay()
        response = self.client.patch(
            f"/api/stays/{created.data['id']}/", {"check_in": "2026-01-05"}, format="json"
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(Stay.objects.get().check_in, date(2026, 1, 1))

    def test_checkout_and_vacancy_boundary(self):
        created = self.create_stay(end=None)
        self.assertEqual(created.status_code, 201, created.data)
        url = f"/api/stays/{created.data['id']}/checkout/"
        self.assertEqual(self.client.get("/api/analytics/vacancies/?date=2026-01-02").data["free_rooms"], 1)
        self.assertEqual(self.client.post(url, {"date": "2026-01-03"}, format="json").status_code, 200)
        self.assertEqual(self.client.get("/api/analytics/vacancies/?date=2026-01-03").data["free_rooms"], 2)
        self.assertEqual(self.client.post(url, {"date": "2026-01-04"}, format="json").status_code, 400)

    def test_tariff_snapshot_survives_price_change(self):
        created = self.create_stay()
        response = self.client.patch(
            f"/api/room-types/{self.single.pk}/", {"daily_price": "900.00"}, format="json"
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Stay.objects.get(pk=created.data["id"]).daily_rate, Decimal("100"))

    def test_protected_history_and_last_occupant(self):
        created = self.create_stay()
        member_id = created.data["memberships"][0]["id"]
        self.assertEqual(self.client.delete(f"/api/stay-guests/{member_id}/").status_code, 400)
        self.assertEqual(self.client.delete(f"/api/guests/{self.guests[0].pk}/").status_code, 409)
        self.assertEqual(self.client.delete(f"/api/rooms/{self.room.pk}/").status_code, 409)

    def test_replacing_occupants_is_atomic(self):
        created = self.create_stay(room=self.room2, guests=self.guests[:2])
        url = f"/api/stays/{created.data['id']}/"
        response = self.client.patch(
            url,
            {"room": self.room.pk, "occupants": [{"guest": self.guests[2].pk, "origin_city": "Казань"}]},
            format="json",
        )
        self.assertEqual(response.status_code, 200, response.data)
        self.assertEqual(response.data["guests"][0]["id"], self.guests[2].pk)
        self.assertEqual(len(response.data["guests"]), 1)
        bad = self.client.patch(
            url,
            {"occupants": [{"guest": g.pk, "origin_city": "Тула"} for g in self.guests[:2]]},
            format="json",
        )
        self.assertEqual(bad.status_code, 400)
        self.assertEqual(list(Stay.objects.get().guests.values_list("pk", flat=True)), [self.guests[2].pk])

    def test_room_type_change_cannot_reduce_capacity(self):
        self.create_stay(room=self.room2, guests=self.guests[:2])
        response = self.client.patch(
            f"/api/rooms/{self.room2.pk}/", {"room_type": self.single.pk}, format="json"
        )
        self.assertEqual(response.status_code, 400)

    def test_money_uses_decimal_and_accepts_one_kopeck(self):
        self.assertEqual(self.create_stay(daily_rate="0.01").status_code, 201)
        self.assertEqual(Stay.objects.get().daily_rate, Decimal("0.01"))

    def test_room_history_and_city_aggregation(self):
        self.create_stay()
        history = self.client.get(
            f"/api/analytics/room-history/?room_id={self.room.pk}&start=2026-01-02&end=2026-01-03"
        )
        self.assertEqual(len(history.data), 1)
        empty = self.client.get(
            f"/api/analytics/room-history/?room_id={self.room.pk}&start=2026-01-04&end=2026-01-05"
        )
        self.assertEqual(empty.data, [])
        city = self.client.get("/api/analytics/city-guests/", {"city": "москва"})
        self.assertEqual(city.data["client_count"], 1)

    def test_concurrent_guests_clips_both_periods(self):
        self.create_stay(start="2026-01-01", end="2026-01-10")
        self.create_stay(room=self.room2, guests=[self.guests[1]], start="2026-01-02", end="2026-01-04")
        self.create_stay(room=self.room2, guests=[self.guests[2]], start="2026-01-05", end="2026-01-09")
        result = self.client.get(
            "/api/analytics/concurrent-guests/",
            {"guest_id": self.guests[0].pk, "start": "2026-01-05", "end": "2026-01-10"},
        )
        self.assertEqual(result.status_code, 200)
        self.assertEqual([x["guest"]["id"] for x in result.data["clients"]], [self.guests[2].pk])
        self.assertEqual(result.data["clients"][0]["origin_city"], "Москва")

    def schedule(self, **extra):
        return CleaningSchedule.objects.create(
            employee=self.employee, floor=self.floor, weekday=1, valid_from=date(2026, 1, 1), **extra
        )

    def test_schedule_history_replacement(self):
        old = self.schedule()
        response = self.client.post(
            f"/api/employees/{self.employee.pk}/schedule/",
            {"effective_from": "2026-02-01", "slots": [{"weekday": 1, "floor": self.floor2.pk}]},
            format="json",
        )
        self.assertEqual(response.status_code, 200, response.data)
        old.refresh_from_db()
        self.assertEqual(old.valid_to, date(2026, 2, 1))
        self.assertEqual(
            CleaningSchedule.objects.filter(valid_from=date(2026, 2, 1)).get().floor_id, self.floor2.pk
        )

    def test_dismiss_closes_schedules_and_keeps_history(self):
        old = self.schedule()
        response = self.client.post(
            f"/api/employees/{self.employee.pk}/dismiss/", {"date": "2026-03-01"}, format="json"
        )
        self.assertEqual(response.status_code, 200, response.data)
        old.refresh_from_db()
        self.employee.refresh_from_db()
        self.assertEqual(old.valid_to, date(2026, 3, 1))
        self.assertEqual(self.employee.dismissed_on, date(2026, 3, 1))
        self.assertEqual(
            self.client.post(
                "/api/cleaning-schedules/",
                {
                    "employee": self.employee.pk,
                    "floor": self.floor.pk,
                    "weekday": 2,
                    "valid_from": "2026-04-01",
                },
                format="json",
            ).status_code,
            400,
        )

    def test_schedule_conflict_and_invalid_replace_rollback(self):
        old = self.schedule()
        response = self.client.post(
            "/api/cleaning-schedules/",
            {"employee": self.employee.pk, "floor": self.floor2.pk, "weekday": 1, "valid_from": "2026-02-01"},
            format="json",
        )
        self.assertEqual(response.status_code, 400)
        response = self.client.post(
            f"/api/employees/{self.employee.pk}/schedule/",
            {"effective_from": "2024-01-01", "slots": []},
            format="json",
        )
        self.assertEqual(response.status_code, 400)
        old.refresh_from_db()
        self.assertIsNone(old.valid_to)

    def test_cleaners_for_date_and_weekday(self):
        self.schedule()
        self.create_stay(end="2026-01-10")
        result = self.client.get(
            "/api/analytics/cleaners/", {"guest_id": self.guests[0].pk, "date": "2026-01-05", "weekday": 1}
        )
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.data["assignments"][0]["employee"], self.employee.pk)
        self.assertEqual(
            self.client.get(
                "/api/analytics/cleaners/",
                {"guest_id": self.guests[0].pk, "date": "2026-01-05", "weekday": 2},
            ).status_code,
            400,
        )

    @patch("django.utils.timezone.localdate", return_value=date(2026, 12, 9))
    def test_quarter_income_counts_shared_room_once(self, _):
        self.create_stay(room=self.room2, guests=self.guests[:2])
        result = self.client.get("/api/reports/quarterly/?quarter=1")
        self.assertEqual(result.status_code, 200, result.data)
        self.assertEqual(Decimal(result.data["total_revenue"]), Decimal("600"))
        row = next(r for r in result.data["rooms"] if r["room_id"] == self.room2.pk)
        self.assertEqual(row["client_count"], 2)
        self.assertEqual(result.data["floors"][0]["room_count"], 2)
        self.assertEqual(
            Decimal(next(r for r in result.data["rooms"] if r["room_id"] == self.room.pk)["revenue"]), 0
        )
        csv = self.client.get("/api/reports/quarterly/?quarter=1&export=csv")
        self.assertEqual(csv.status_code, 200)
        self.assertIn("text/csv", csv["Content-Type"])
        self.assertIn("600.00", csv.content.decode("utf-8-sig"))

    @patch("django.utils.timezone.localdate", return_value=date(2026, 12, 9))
    def test_report_clips_quarter_and_open_stay(self, _):
        self.create_stay(start="2025-12-30", end="2026-01-03")
        result = self.client.get("/api/reports/quarterly/?quarter=1")
        self.assertEqual(Decimal(result.data["total_revenue"]), Decimal("200"))
        self.create_stay(room=self.room2, guests=[self.guests[1]], start="2026-04-01", end=None)
        result = self.client.get("/api/reports/quarterly/?quarter=2&as_of=2026-04-04")
        self.assertEqual(Decimal(result.data["total_revenue"]), Decimal("600"))
        self.assertEqual(self.client.get("/api/reports/quarterly/?quarter=5").status_code, 400)
        self.assertEqual(
            self.client.get("/api/reports/quarterly/?quarter=4&as_of=2027-01-01").status_code, 400
        )

    def test_database_exclusion_protects_bulk_inserts(self):
        self.create_stay()
        with self.assertRaises(IntegrityError), transaction.atomic():
            Stay.objects.bulk_create(
                [Stay(room=self.room, check_in=date(2026, 1, 2), check_out=date(2026, 1, 5), daily_rate=100)]
            )


class AuthenticationTests(APITestCase):
    def test_registration_token_me_and_permissions(self):
        response = self.client.post(
            "/auth/users/",
            {"username": "newuser", "password": "StrongTest!9281", "re_password": "StrongTest!9281"},
            format="json",
        )
        self.assertEqual(response.status_code, 201, response.data)
        login = self.client.post(
            "/auth/token/login/", {"username": "newuser", "password": "StrongTest!9281"}, format="json"
        )
        self.assertEqual(login.status_code, 200, login.data)
        token = login.data["auth_token"]
        self.client.credentials(HTTP_AUTHORIZATION="Token " + token)
        self.assertEqual(self.client.get("/auth/users/me/").data["username"], "newuser")
        self.assertEqual(self.client.get("/api/guests/").status_code, 403)
        user = get_user_model().objects.get(username="newuser")
        user.is_staff = True
        user.save()
        self.assertEqual(self.client.get("/api/guests/").status_code, 200)
        self.assertEqual(self.client.post("/auth/token/logout/").status_code, 204)
        self.assertEqual(self.client.get("/api/guests/").status_code, 401)

    def test_anonymous_cannot_read_guest_data(self):
        self.assertEqual(self.client.get("/api/guests/").status_code, 401)
