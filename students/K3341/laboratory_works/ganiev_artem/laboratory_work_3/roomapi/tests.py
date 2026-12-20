from datetime import timedelta

from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APITestCase

from rooms.models import Booking, Building, Feature, Room
from rooms.tests import make_room


class ApiTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.room = make_room()
        cls.feature = Feature.objects.create(name="Доска")
        cls.room.features.add(cls.feature)
        cls.owner = get_user_model().objects.create_user("student")
        cls.stranger = get_user_model().objects.create_user("visitor")
        cls.staff = get_user_model().objects.create_user("coordinator", is_staff=True)
        cls.day = timezone.localdate()
        cls.booking = Booking.objects.create(
            room=cls.room, owner=cls.owner, day=cls.day, slot=10, purpose="Семинар"
        )
        cls.url = f"/api/bookings/{cls.booking.pk}/"
        cls.decision_url = f"/api/staff/bookings/{cls.booking.pk}/decide/"

    def test_djoser_registration_token_account_update_and_password(self):
        username, password = "workshop_student", "ABc-Paint-441#"
        created = self.client.post("/api/auth/users/", {
            "username": username, "password": password, "re_password": password,
        }, format="json")
        self.assertEqual(created.status_code, 201, created.data)
        login = self.client.post("/api/auth/token/login/", {"username": username, "password": password}, format="json")
        self.assertEqual(login.status_code, 200)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {login.data['auth_token']}")
        profile = self.client.patch("/api/auth/users/me/", {"first_name": "Анна", "is_staff": True}, format="json")
        self.assertEqual(profile.status_code, 200)
        self.assertEqual(profile.data["first_name"], "Анна")
        self.assertFalse(profile.data["is_staff"])
        renamed = self.client.post("/api/auth/users/set_username/", {
            "new_username": "lab_student", "current_password": password,
        }, format="json")
        self.assertEqual(renamed.status_code, 204, renamed.data)
        self.assertEqual(self.client.get("/api/auth/users/me/").data["username"], "lab_student")
        new_password = "Gd-Rocket-716!"
        changed = self.client.post("/api/auth/users/set_password/", {
            "new_password": new_password, "current_password": password,
        }, format="json")
        self.assertEqual(changed.status_code, 204, changed.data)
        self.assertEqual(self.client.get("/api/auth/users/me/").status_code, 401)
        self.client.credentials()
        login = self.client.post("/api/auth/token/login/", {"username": "lab_student", "password": new_password})
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {login.data['auth_token']}")
        self.assertEqual(self.client.post("/api/auth/token/logout/").status_code, 204)
        self.assertEqual(self.client.get("/api/auth/users/me/").status_code, 401)

    def test_public_nested_relations_and_filters(self):
        building = self.client.get(f"/api/buildings/{self.room.building_id}/")
        self.assertEqual(building.data["rooms"][0]["id"], self.room.pk)
        room = self.client.get(f"/api/rooms/{self.room.pk}/")
        self.assertEqual(room.data["features"], [{"id": self.feature.pk, "name": self.feature.name}])
        self.assertNotIn("bookings", room.data)
        matched = self.client.get("/api/rooms/", {"feature": self.feature.pk, "seats": 20, "q": "104"})
        self.assertEqual(matched.data["count"], 1)
        self.assertEqual(self.client.get("/api/rooms/", {"seats": 21}).data["count"], 0)
        self.assertEqual(self.client.get("/api/rooms/", {"seats": "-1"}).status_code, 400)

    def test_staff_catalog_crud(self):
        self.assertEqual(self.client.post("/api/features/", {"name": "Экран"}).status_code, 401)
        self.client.force_authenticate(self.owner)
        self.assertEqual(self.client.post("/api/features/", {"name": "Экран"}).status_code, 403)
        self.client.force_authenticate(self.staff)
        feature = self.client.post("/api/features/", {"name": "Экран"}).data
        building = self.client.post("/api/buildings/", {"name": "Восточный", "address": "Учебная, 3"}).data
        data = {
            "building_id": building["id"], "code": "203", "name": "Практикум",
            "capacity": 10, "feature_ids": [feature["id"]],
        }
        room = self.client.post("/api/rooms/", data, format="json")
        self.assertEqual(room.status_code, 201, room.data)
        self.assertEqual(room.data["features"], [feature])
        self.assertEqual(self.client.post("/api/rooms/", data, format="json").status_code, 400)
        url = f"/api/rooms/{room.data['id']}/"
        self.assertEqual(self.client.patch(url, {"capacity": 9}).data["capacity"], 9)
        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertEqual(self.client.delete(f"/api/buildings/{building['id']}/").status_code, 204)
        self.assertEqual(self.client.delete(f"/api/features/{feature['id']}/").status_code, 204)
        self.assertEqual(self.client.delete(f"/api/rooms/{self.room.pk}/").status_code, 400)

    def test_booking_ownership_and_moderation_bounds(self):
        self.assertEqual(self.client.get("/api/bookings/").status_code, 401)
        self.client.force_authenticate(self.stranger)
        self.assertEqual(self.client.get("/api/bookings/").data["count"], 0)
        self.assertEqual(self.client.get(self.url).status_code, 404)
        self.assertEqual(self.client.patch(self.url, {"purpose": "Новая цель"}).status_code, 404)
        self.assertEqual(self.client.delete(self.url).status_code, 404)
        self.assertEqual(self.client.get("/api/staff/bookings/").status_code, 403)
        self.assertEqual(self.client.post(self.decision_url, {"status": "approved"}).status_code, 403)
        self.client.force_authenticate(self.staff)
        decision = self.client.post(self.decision_url, {"status": "approved"})
        self.assertEqual(decision.status_code, 200)
        self.assertEqual(decision.data["applicant"], self.owner.username)
        self.assertEqual(self.client.post(self.decision_url, {"status": "rejected"}).status_code, 400)
        self.assertEqual(self.client.post("/api/staff/bookings/missing/decide/", {"status": "approved"}).status_code, 404)

    def test_booking_crud_duplicate_slot_and_rejected_slot_reuse(self):
        self.client.force_authenticate(self.owner)
        data = {"room_id": self.room.pk, "day": self.day.isoformat(), "slot": 10, "purpose": "Консультация"}
        booked = self.client.post("/api/bookings/", data)
        self.assertEqual(booked.status_code, 400)
        self.assertIn("slot", booked.data)
        self.booking.status = Booking.Status.REJECTED
        self.booking.save(update_fields=["status"])
        new = self.client.post("/api/bookings/", {**data, "status": "approved", "owner": self.stranger.pk})
        self.assertEqual(new.status_code, 201, new.data)
        self.assertEqual(new.data["status"], "pending")
        self.assertEqual(Booking.objects.get(pk=new.data["id"]).owner_id, self.owner.pk)
        url = f"/api/bookings/{new.data['id']}/"
        self.assertEqual(self.client.get(url).status_code, 200)
        self.assertEqual(self.client.patch(url, {"slot": 12}).data["slot"], 12)
        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertEqual(self.client.get(url).status_code, 404)
        past = (self.day - timedelta(days=1)).isoformat()
        self.assertEqual(self.client.post("/api/bookings/", {**data, "day": past}).status_code, 400)

    def test_four_staff_aggregations_with_period_filter(self):
        self.client.force_authenticate(self.owner)
        self.assertEqual(self.client.get("/api/stats/by-status/").status_code, 403)
        self.client.force_authenticate(self.staff)
        Booking.objects.create(
            room=self.room, owner=self.staff, day=self.day, slot=11, purpose="Разбор", status="approved"
        )
        Booking.objects.create(
            room=self.room, owner=self.staff, day=self.day + timedelta(days=2), slot=11, purpose="Позже"
        )
        filters = {"start": self.day.isoformat(), "end": self.day.isoformat()}
        expected_counts = {"applications": 2, "approved": 1}
        status = self.client.get("/api/stats/by-status/", filters)
        self.assertEqual(status.data["results"], {"pending": 1, "approved": 1, "rejected": 0})
        for metric in ("by-room", "by-day", "by-building"):
            rows = self.client.get(f"/api/stats/{metric}/", filters).data["results"]
            self.assertEqual(len(rows), 1)
            self.assertEqual({key: rows[0][key] for key in expected_counts}, expected_counts)
        self.assertEqual(self.client.get("/api/stats/by-day/", {"start": "9999-12-31"}).status_code, 200)
        self.assertEqual(
            self.client.get("/api/stats/by-day/", {"start": "2026-01-01", "end": "2028-01-01"}).status_code, 400
        )
        self.assertEqual(self.client.get("/api/stats/missing/").status_code, 404)

    def test_cors_scoped_to_loopback_frontend_and_api(self):
        url = "/api/auth/users/me/"
        allowed = "http://127.0.0.1:5175"
        preflight = self.client.options(
            url, HTTP_ORIGIN=allowed, HTTP_ACCESS_CONTROL_REQUEST_METHOD="PATCH",
            HTTP_ACCESS_CONTROL_REQUEST_HEADERS="authorization,content-type",
        )
        self.assertEqual(preflight.status_code, 200)
        self.assertEqual(preflight["Access-Control-Allow-Origin"], allowed)
        self.assertIn("authorization", preflight["Access-Control-Allow-Headers"])
        self.assertNotIn("Access-Control-Allow-Credentials", preflight)
        denied = self.client.options(
            url, HTTP_ORIGIN="https://unapproved.example", HTTP_ACCESS_CONTROL_REQUEST_METHOD="PATCH"
        )
        self.assertNotIn("Access-Control-Allow-Origin", denied)
        self.assertNotIn("Access-Control-Allow-Origin", self.client.get("/", HTTP_ORIGIN=allowed))
