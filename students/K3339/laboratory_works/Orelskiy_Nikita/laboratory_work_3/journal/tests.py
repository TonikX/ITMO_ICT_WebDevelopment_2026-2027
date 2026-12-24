import os
import secrets
from datetime import timedelta
from io import StringIO
from unittest.mock import patch

from django.contrib.auth.models import User
from django.core.management import call_command
from django.db import IntegrityError, transaction
from django.utils import timezone
from rest_framework.test import APIClient, APITestCase

from .models import Ascent, Club, Mountain, Participation

JULY = "?start=2026-07-01&end=2026-07-31"


class ClubTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        with patch.dict(
            os.environ,
            CLUB_ADMIN_PASSWORD=secrets.token_urlsafe(18),
            CLUB_MEMBER_PASSWORD=secrets.token_urlsafe(18),
        ):
            call_command("seed_demo", stdout=StringIO())
        cls.admin = User.objects.get(username="admin")
        cls.member = User.objects.get(username="climber")
        cls.mountain = Mountain.objects.get(name="Эльбрус")
        cls.peak = f"/api/mountains/{cls.mountain.pk}/"
        cls.plan = Ascent.objects.get(status="planned")
        cls.url = f"/api/ascents/{cls.plan.pk}/"
        cls.people = list(cls.plan.climbers.order_by("pk").values_list("pk", flat=True))
        cls.now = timezone.now().replace(microsecond=0)

    def setUp(self):
        self.client.force_authenticate(self.admin)

    def start(self):
        return self.client.post(
            self.url + "start/",
            {"actual_start": self.now - timedelta(hours=2), "leader": self.people[0]},
            format="json",
        )

    def results(self):
        return {
            "actual_end": self.now,
            "group_success": True,
            "participants": [
                {"climber": pk, "individual_success": True} for pk in self.people
            ],
        }

    def test_seed_does_not_restore_edits(self):
        Mountain.objects.filter(name="Монблан").delete()
        Club.objects.update(name="Запад")
        call_command("seed_demo", stdout=StringIO())
        self.assertEqual(Mountain.objects.count(), 3)
        self.assertEqual(Club.objects.filter(name="Запад").count(), 2)

    def test_index(self):
        client = APIClient()
        result = client.get("/api/")
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.json()["ascents"], "/api/ascents/")
        self.assertEqual(client.get(result.json()["ascents"]).status_code, 401)

    def test_guests(self):
        self.client = APIClient()
        for url in ["ascents/", "mountains/", "stats/unused/", "auth/users/me/"]:
            self.assertEqual(self.client.get("/api/" + url).status_code, 401)

    def test_registration_login_and_logout(self):
        self.client = APIClient()
        data = {"username": "alex", "password": secrets.token_urlsafe(18)}
        self.assertEqual(
            self.client.post("/api/auth/users/", data, format="json").status_code, 400
        )
        self.assertEqual(
            self.client.post(
                "/api/auth/users/",
                {**data, "email": "a@example.org", "is_staff": True},
                format="json",
            ).status_code,
            201,
        )
        token = self.client.post("/api/auth/token/login/", data, format="json").json()[
            "auth_token"
        ]
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token}")
        profile = self.client.patch(
            "/api/auth/users/me/",
            {"email": "new@example.org", "is_staff": True, "climber": self.people[0]},
            format="json",
        ).json()
        self.assertFalse(profile["is_staff"])
        self.assertIsNone(profile["climber"])
        self.assertEqual(profile["email"], "new@example.org")
        self.assertEqual(self.client.get("/api/ascents/?mine=1").json(), [])
        self.assertEqual(self.client.post("/api/auth/token/logout/").status_code, 204)
        self.assertEqual(self.client.get("/api/auth/users/me/").status_code, 401)

    def test_password_change_invalidates_token(self):
        self.client = APIClient()
        password = secrets.token_urlsafe(18)
        self.member.set_password(password)
        self.member.save()
        login = {"username": self.member.username, "password": password}
        token = self.client.post("/api/auth/token/login/", login, format="json").json()[
            "auth_token"
        ]
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token}")
        new = secrets.token_urlsafe(18)
        result = self.client.post(
            "/api/auth/users/set_password/",
            {"current_password": password, "new_password": new},
            format="json",
        )
        self.assertEqual(result.status_code, 204)
        self.assertEqual(self.client.get("/api/auth/users/me/").status_code, 401)
        self.member.refresh_from_db()
        self.assertTrue(self.member.check_password(new))

    def test_member_denied_admin_routes(self):
        self.client.force_authenticate(self.member)
        for path in [
            "clubs/",
            "climbers/",
            "sections/",
            "accounts/",
            "report/" + JULY,
            "stats/history/",
            "stats/ascents/" + JULY,
            "stats/climbers/" + JULY,
            "ascents/?climber=1",
        ]:
            self.assertEqual(self.client.get("/api/" + path).status_code, 403)
        self.assertEqual(self.client.post(self.url + "cancel/").status_code, 403)
        self.assertEqual(self.client.delete(self.peak).status_code, 403)
        self.assertEqual(
            self.client.patch("/api/climbers/1/", {"user": None}, format="json").status_code,
            403,
        )

    def test_private_fields_not_in_mountain_or_ascent(self):
        self.client.force_authenticate(self.member)
        for rows in [
            self.client.get(self.peak).json()["ascents"],
            self.client.get("/api/ascents/").json(),
        ]:
            self.assertGreater(len(rows), 0)
            for row in rows:
                self.assertNotIn("group_note", row)
                for person in row["participants"]:
                    self.assertFalse(
                        {"incident_type", "incident_description", "phone", "address"}
                        & set(person)
                    )

    def test_member_own_ascents(self):
        self.plan.climbers.remove(self.member.climber)
        self.client.force_authenticate(self.member)
        profile = self.client.get("/api/auth/users/me/").json()
        self.assertEqual(profile["climber"], self.member.climber.pk)
        self.assertEqual(len(self.client.get("/api/ascents/?mine=1").json()), 3)

    def test_cors(self):
        for origin, allowed in [
            ("http://127.0.0.1:5175", True),
            ("http://localhost:5175", True),
            ("https://example.org", False),
        ]:
            response = self.client.options(
                "/api/ascents/", HTTP_ORIGIN=origin, HTTP_ACCESS_CONTROL_REQUEST_METHOD="POST"
            )
            self.assertEqual(
                response.get("Access-Control-Allow-Origin"), origin if allowed else None
            )

    def test_create_update_delete_mountain(self):
        data = {
            "name": "Килиманджаро",
            "region": "Восточная Африка",
            "country": "Танзания",
            "height_m": 5895,
        }
        result = self.client.post("/api/mountains/", data, format="json")
        self.assertEqual(result.status_code, 201)
        url = f"/api/mountains/{result.json()['id']}/"
        self.assertEqual(
            self.client.patch(url, {"height_m": -1}, format="json").status_code, 400
        )
        self.assertEqual(
            self.client.patch(url, {"region": "Килиманджаро"}, format="json").status_code, 200
        )
        self.assertEqual(self.client.get(url).json()["region"], "Килиманджаро")
        self.assertEqual(self.client.delete(url).status_code, 204)

    def test_linked_entities_cannot_be_deleted(self):
        for path in [
            self.peak,
            f"/api/climbers/{self.member.climber.pk}/",
            f"/api/sections/{self.plan.section_id}/",
            f"/api/clubs/{self.plan.section.club_id}/",
        ]:
            self.assertEqual(self.client.delete(path).status_code, 409)

    def test_club_and_climber(self):
        club = {
            "name": "Ледник",
            "country": "Россия",
            "city": "Томск",
            "contact_person": "Иван Петров",
            "email": "a@example.org",
            "phone": "123",
        }
        club_id = self.client.post("/api/clubs/", club, format="json").json()["id"]
        section = {"name": "Тест", "club": club_id}
        self.assertEqual(
            self.client.post("/api/sections/", section, format="json").status_code, 201
        )
        self.assertEqual(
            self.client.post("/api/sections/", section, format="json").status_code, 400
        )
        other = User.objects.create_user("test")
        person = {
            "full_name": "Иван Петров",
            "club": club_id,
            "phone": "123",
            "address": "Томск",
            "user": other.pk,
        }
        self.assertEqual(
            self.client.post("/api/climbers/", person, format="json").status_code, 201
        )
        self.assertEqual(
            self.client.post("/api/climbers/", person, format="json").status_code, 400
        )
        people = self.client.get(
            "/api/climbers/", {"club": club_id, "search": "Петров"}
        ).json()
        self.assertEqual(people[0]["username"], other.username)

    def test_plan_and_roster(self):
        fields = {
            "section": self.plan.section_id,
            "mountain": self.mountain.pk,
            "climbers": self.people,
            "route_description": "Через перевал",
            "planned_start": self.now,
            "planned_end": self.now + timedelta(days=1),
        }
        result = self.client.post("/api/ascents/", fields, format="json")
        self.assertEqual(result.status_code, 201)
        url = f"/api/ascents/{result.json()['id']}/"
        self.assertEqual(len(result.json()["participants"]), 4)
        changed = self.client.patch(url, {"climbers": self.people[:2]}, format="json")
        self.assertEqual(len(changed.json()["participants"]), 2)
        self.assertEqual(self.client.delete(url).status_code, 204)

    def test_invalid_plans(self):
        for fields in [
            {"climbers": []},
            {"climbers": [self.people[0]] * 2},
            {"planned_end": self.plan.planned_start - timedelta(seconds=1)},
            {"status": "completed"},
            {"group_success": True},
        ]:
            self.assertEqual(
                self.client.patch(self.url, fields, format="json").status_code, 400
            )

    def test_filters(self):
        for query in [
            "?climber=-1",
            "?section=no",
            "?mountain=abc",
            "?date=2026-02-31",
            "?status=unknown",
            "?mountain=9223372036854775808",
        ]:
            self.assertEqual(self.client.get("/api/ascents/" + query).status_code, 400)
        rows = self.client.get(
            "/api/ascents/",
            {"mountain": self.mountain.pk, "status": "completed", "date": "2026-07-18"},
        ).json()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["section_name"], "Высота")
        self.assertEqual(rows[0]["planned_minutes"], 720)
        self.assertEqual(rows[0]["actual_minutes"], 650)
        self.assertTrue(rows[0]["group_note"])
        self.assertEqual(sum(bool(p["incident_type"]) for p in rows[0]["participants"]), 1)

    def test_full_lifecycle(self):
        result = self.start()
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.json()["status"], "active")
        self.assertEqual(sum(p["is_leader"] for p in result.json()["participants"]), 1)
        self.assertEqual(self.start().status_code, 400)
        self.assertEqual(
            self.client.patch(
                self.url, {"climbers": self.people[:1]}, format="json"
            ).status_code,
            400,
        )
        self.assertEqual(self.client.post(self.url + "cancel/").status_code, 400)
        data = self.results()
        data["participants"][1].update(
            individual_success=False, incident_type="Травма", incident_description="Ушиб"
        )
        data["group_note"] = "Вернулся с инструктором"
        finished = self.client.post(self.url + "finish/", data, format="json")
        self.assertEqual(finished.status_code, 200)
        self.assertEqual(finished.json()["status"], "completed")
        self.assertEqual(finished.json()["actual_minutes"], 120)
        self.assertEqual(
            sum(p["individual_success"] for p in finished.json()["participants"]), 3
        )
        self.assertEqual(self.client.delete(self.url).status_code, 400)
        self.assertEqual(
            self.client.post(self.url + "finish/", data, format="json").status_code, 400
        )

    def test_no_start_without_leader(self):
        for leader, date in [
            (99999, self.now),
            (self.people[0], self.now + timedelta(days=1)),
        ]:
            self.assertEqual(
                self.client.post(
                    self.url + "start/",
                    {"leader": leader, "actual_start": date},
                    format="json",
                ).status_code,
                400,
            )
        self.plan.refresh_from_db()
        self.assertEqual(self.plan.status, "planned")

    def test_cancelled(self):
        self.assertEqual(self.client.post(self.url + "cancel/").json()["status"], "cancelled")
        self.assertEqual(self.start().status_code, 400)
        self.assertEqual(self.client.delete(self.url).status_code, 400)
        self.assertEqual(self.client.get("/api/report/" + JULY).json()["total"], 12)

    def test_invalid_finish_preserves_state(self):
        self.start()
        results = self.results()
        people = results["participants"]
        incident = [{**people[0], "incident_type": "Травма"}, *people[1:]]
        for fields in [
            {"participants": people[:-1]},
            {"participants": people[:1] * len(people)},
            {"participants": incident},
            {"actual_end": self.now - timedelta(hours=3)},
            {"actual_end": self.now + timedelta(days=2)},
        ]:
            result = self.client.post(
                self.url + "finish/", {**results, **fields}, format="json"
            )
            self.assertEqual(result.status_code, 400)
        incident[0]["incident_description"] = "Ушиб"
        bad = self.client.post(
            self.url + "finish/", {**results, "participants": incident}, format="json"
        )
        self.assertEqual(bad.status_code, 400)
        self.plan.refresh_from_db()
        self.assertEqual(self.plan.status, "active")
        self.assertFalse(
            self.plan.participants.filter(individual_success__isnull=False).exists()
        )

    def test_database_guarantees_single_leader_and_one_entry(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            Participation.objects.create(ascent=self.plan, climber_id=self.people[0])
        with self.assertRaises(IntegrityError), transaction.atomic():
            self.plan.participants.update(is_leader=True)

    def test_five_queries(self):
        people = self.client.get("/api/stats/climbers/" + JULY).json()
        self.assertEqual(len({p["id"] for p in people}), 10)
        self.assertEqual(len(people), 10)
        self.assertEqual(len(self.client.get("/api/stats/ascents/" + JULY).json()), 3)
        counts = {
            m["name"]: m["count"] for m in self.client.get("/api/stats/mountains/").json()
        }
        self.assertEqual(counts, {"Казбек": 3, "Эльбрус": 8, "Белуха": 0, "Монблан": 0})
        unused = self.client.get("/api/stats/unused/").json()
        self.assertEqual({row["name"] for row in unused}, {"Монблан", "Белуха"})
        history = self.client.get("/api/stats/history/").json()
        outings = [
            row["count"]
            for row in history
            if row["climber"] == self.member.climber.pk and row["mountain"] == self.mountain.pk
        ]
        self.assertEqual(outings, [2])

    def test_report_and_period_edges(self):
        report = self.client.get("/api/report/" + JULY).json()
        self.assertEqual(report["total"], 12)
        self.assertEqual([r["count"] for r in report["rows"]], [3, 4, 5])
        self.assertEqual(
            [r["section_name"] for r in report["rows"]], ["Север", "Ветер", "Высота"]
        )
        single = self.client.get("/api/report/?start=2026-07-05&end=2026-07-05").json()
        self.assertEqual(single["total"], 4)
        self.assertEqual(
            self.client.get("/api/report/?start=2026-07-30&end=2026-07-25").status_code, 400
        )
        self.assertEqual(self.client.get("/api/report/").status_code, 400)

    def test_in_progress_period(self):
        self.start()
        today = timezone.localdate()
        tomorrow = today + timedelta(days=1)
        current = self.client.get("/api/report/", {"start": today, "end": today}).json()
        self.assertIn(self.plan.pk, [row["id"] for row in current["rows"]])
        future = self.client.get("/api/report/", {"start": tomorrow, "end": tomorrow}).json()
        self.assertEqual(future["rows"], [])
