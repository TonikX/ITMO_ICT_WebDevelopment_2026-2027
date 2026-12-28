from io import StringIO
from secrets import token_urlsafe

from django.contrib.auth import get_user_model
from django.core.management import call_command
from rest_framework.test import APITestCase

from .models import Climber, Club, Mountain


class MountaineeringTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_demo", stdout=StringIO())
        cls.staff = get_user_model().objects.create_user("manager", is_staff=True)
        cls.reader = get_user_model().objects.create_user("reader")

    def test_djoser_registration_login_me_and_logout(self):
        credentials = {"username": "reviewer", "password": token_urlsafe(24)}
        created = self.client.post("/api/auth/users/", credentials, format="json")
        self.assertEqual(created.status_code, 201, created.data)
        login = self.client.post("/api/auth/token/login/", credentials, format="json")
        self.assertEqual(login.status_code, 200, login.data)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {login.data['auth_token']}")
        self.assertEqual(self.client.get("/api/auth/users/me/").data["username"], "reviewer")
        self.assertEqual(self.client.post("/api/auth/token/logout/").status_code, 204)
        self.assertEqual(self.client.get("/api/mountains/").status_code, 401)

    def test_authentication_and_staff_permissions(self):
        self.assertEqual(self.client.get("/api/climbers/").status_code, 401)
        self.client.force_authenticate(self.reader)
        self.assertEqual(self.client.get("/api/climbers/").status_code, 200)
        self.assertEqual(self.client.post("/api/climbers/", {}).status_code, 403)

    def test_nested_mountain_and_ascent(self):
        self.client.force_authenticate(self.reader)
        mountain = Mountain.objects.get(name="Эльбрус")
        detail = self.client.get(f"/api/mountains/{mountain.pk}/")
        self.assertEqual(len(detail.data["ascents"]), 2)
        ascent = self.client.get(f"/api/ascents/{detail.data['ascents'][0]['id']}/")
        self.assertEqual(len(ascent.data["participants"]), 2)
        self.assertIn("full_name", ascent.data["participants"][0]["climber"])
        self.assertEqual(ascent.data["actual_duration"], "09:00:00")

    def test_crud_and_protection(self):
        self.client.force_authenticate(self.staff)
        new = self.client.post("/api/mountains/", {
            "name": "Учебная вершина", "height_m": 1800, "country": "Россия", "region": "Урал",
        }, format="json")
        self.assertEqual(new.status_code, 201, new.data)
        path = f"/api/mountains/{new.data['id']}/"
        self.assertEqual(self.client.patch(path, {"height_m": -1}, format="json").status_code, 400)
        self.assertEqual(self.client.patch(path, {"height_m": 1801}, format="json").data["height_m"], 1801)
        self.assertEqual(self.client.delete(path).status_code, 204)
        used = Mountain.objects.get(name="Эльбрус")
        self.assertEqual(self.client.delete(f"/api/mountains/{used.pk}/").status_code, 409)

    def test_finish_only_after_all_results(self):
        self.client.force_authenticate(self.staff)
        mountain = Mountain.objects.first()
        club = Club.objects.first()
        schedule = {
            "mountain": mountain.pk, "organizer_club": club.pk, "route_description": "Учебный маршрут",
            "planned_start_at": "2026-10-10T07:00:00+03:00",
            "planned_end_at": "2026-10-10T17:00:00+03:00",
            "actual_start_at": "2026-10-10T07:20:00+03:00",
        }
        created = self.client.post("/api/ascents/", schedule, format="json")
        self.assertEqual(created.status_code, 201, created.data)
        ascent = f"/api/ascents/{created.data['id']}/"
        participant = {"ascent": created.data["id"], "climber": Climber.objects.first().pk}
        added = self.client.post("/api/participations/", participant, format="json")
        self.assertEqual(added.status_code, 201, added.data)
        self.assertEqual(self.client.post("/api/participations/", participant, format="json").status_code, 400)
        finish = {"actual_end_at": "2026-10-10T16:30:00+03:00", "group_success": False}
        self.assertEqual(self.client.patch(ascent, finish, format="json").status_code, 400)
        member = f"/api/participations/{added.data['id']}/"
        self.assertEqual(self.client.patch(member, {"summit_reached": False}, format="json").status_code, 200)
        self.assertEqual(self.client.patch(ascent, finish, format="json").status_code, 200)
        self.assertEqual(self.client.delete(member).status_code, 400)

    def test_period_analytics_and_report(self):
        self.client.force_authenticate(self.reader)
        period = {"date_from": "2026-06-01", "date_to": "2026-07-31"}
        self.assertEqual(len(self.client.get("/api/analytics/climbers-by-period/", period).data), 3)
        self.assertEqual(len(self.client.get("/api/analytics/ascents-by-period/", period).data), 3)
        counts = self.client.get("/api/analytics/climbers-per-mountain/").data
        self.assertEqual(next(row for row in counts if row["name"] == "Эльбрус")["climber_count"], 2)
        unattempted = self.client.get("/api/analytics/unattempted-mountains/").data
        self.assertEqual([row["name"] for row in unattempted], ["Большой Тхач"])
        histories = self.client.get("/api/analytics/ascents-per-climber/").data
        self.assertEqual(next(row for row in histories if row["full_name"] == "Алексей Берегов")["ascent_count"], 2)
        report = self.client.get("/api/reports/ascents/", period).data
        self.assertEqual(report["total_participations"], 6)
        dates = [row["actual_start_at"] for row in report["mountains"][1]["ascents"]]
        self.assertEqual(dates, sorted(dates))
        self.assertEqual(self.client.get("/api/reports/ascents/", {"date_from": "bad"}).status_code, 400)

    def test_period_includes_overlap_on_last_day(self):
        self.client.force_authenticate(self.reader)
        day = {"date_from": "2026-06-12", "date_to": "2026-06-12"}
        self.assertEqual(len(self.client.get("/api/analytics/ascents-by-period/", day).data), 1)
        day = {"date_from": "2026-06-13", "date_to": "2026-06-13"}
        self.assertEqual(self.client.get("/api/analytics/ascents-by-period/", day).data, [])
