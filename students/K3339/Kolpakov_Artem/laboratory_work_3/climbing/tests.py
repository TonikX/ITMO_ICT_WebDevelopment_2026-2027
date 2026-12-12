from datetime import timedelta

from django.contrib.auth.models import User
from django.utils.dateparse import parse_datetime
from rest_framework.test import APITestCase

from .models import Ascent, AscentParticipant, Climber, Club, Mountain


class ClimbingAPITests(APITestCase):
    def setUp(self):
        self.staff = User.objects.create_user("admin", password="Admin-test-4821", is_staff=True)
        self.reader = User.objects.create_user("reader", password="Reader-test-4821")
        self.client.force_authenticate(self.staff)
        self.mountain = Mountain.objects.create(name="Эльбрус", elevation_m=5642, country="Россия", region="Кавказ")
        self.empty_mountain = Mountain.objects.create(name="Белуха", elevation_m=4506, country="Россия", region="Алтай")
        self.climber = Climber.objects.create(full_name="Олег Иванов", address="Санкт-Петербург")
        self.second_climber = Climber.objects.create(full_name="Анна Петрова", address="Москва")
        self.start = parse_datetime("2026-07-01T10:00:00+03:00")
        self.first = self.create_ascent(self.start, self.start + timedelta(days=2))
        self.second = self.create_ascent(self.start + timedelta(days=9), self.start + timedelta(days=11))
        self.planned = self.create_ascent(self.start + timedelta(days=20), None, planned=True)
        self.first_participant = AscentParticipant.objects.create(ascent=self.first, climber=self.climber)
        AscentParticipant.objects.create(ascent=self.first, climber=self.second_climber)
        AscentParticipant.objects.create(ascent=self.second, climber=self.climber)
        AscentParticipant.objects.create(ascent=self.planned, climber=self.second_climber)

    def create_ascent(self, start, end, planned=False, mountain=None):
        return Ascent.objects.create(
            mountain=mountain or self.mountain, route_description="Учебный маршрут",
            planned_start_at=start, planned_end_at=start + timedelta(days=2),
            actual_start_at=None if planned else start, actual_end_at=end,
        )

    def test_staff_can_create_update_and_delete_records(self):
        club = self.client.post("/api/clubs/", {
            "name": "Высота", "country": "Россия", "city": "Москва",
            "contact_person": "Иван", "email": "club@example.com", "phone": "+79000000000",
        })
        self.assertEqual(club.status_code, 201)
        climber = self.client.post("/api/climbers/", {
            "full_name": "Павел Соколов", "address": "Казань", "club": club.data["id"],
        })
        self.assertEqual(climber.status_code, 201)
        climber_url = f"/api/climbers/{climber.data['id']}/"
        self.assertEqual(self.client.patch(climber_url, {"address": "Москва"}).status_code, 200)
        self.assertEqual(self.client.get(climber_url).data["address"], "Москва")
        mountain = self.client.post("/api/mountains/", {
            "name": "Казбек", "elevation_m": 5033, "country": "Грузия", "region": "Кавказ",
        })
        self.assertEqual(mountain.status_code, 201)
        mountain_url = f"/api/mountains/{mountain.data['id']}/"
        self.assertEqual(self.client.patch(mountain_url, {"elevation_m": 5034}).status_code, 200)
        ascent = self.client.post("/api/ascents/", {
            "mountain": mountain.data["id"], "route_description": "Через метеостанцию",
            "planned_start_at": "2026-08-01T06:00:00+03:00",
            "planned_end_at": "2026-08-03T18:00:00+03:00",
        })
        self.assertEqual(ascent.status_code, 201)
        ascent_url = f"/api/ascents/{ascent.data['id']}/"
        participant = self.client.post("/api/participants/", {
            "ascent": ascent.data["id"], "climber": climber.data["id"],
        })
        self.assertEqual(participant.status_code, 201)
        participant_url = f"/api/participants/{participant.data['id']}/"
        self.assertEqual(len(self.client.get(ascent_url).data["participants"]), 1)
        self.assertEqual(self.client.delete(participant_url).status_code, 204)
        self.assertEqual(self.client.delete(ascent_url).status_code, 204)
        self.assertEqual(self.client.delete(climber_url).status_code, 204)
        self.assertEqual(self.client.delete(mountain_url).status_code, 204)
        self.assertEqual(self.client.delete(f"/api/clubs/{club.data['id']}/").status_code, 204)

    def test_get_returns_nested_participants_and_many_to_many_climbers(self):
        clubs = []
        for name in ["Высота", "Вершина"]:
            clubs.append(Club.objects.create(
                name=name, country="Россия", city="Москва", contact_person="Олег",
                email="club@example.com", phone="123",
            ))
        self.climber.club = clubs[0]
        self.climber.save()
        self.second_climber.club = clubs[1]
        self.second_climber.save()
        independent = Climber.objects.create(full_name="Иван Сидоров", address="Казань")
        AscentParticipant.objects.create(ascent=self.first, climber=independent)

        detail = self.client.get(f"/api/ascents/{self.first.id}/")
        self.assertEqual(detail.status_code, 200)
        self.assertEqual(len(detail.data["participants"]), 3)
        self.assertEqual(
            {row["climber"] for row in detail.data["participants"]},
            {self.climber.id, self.second_climber.id, independent.id},
        )
        climbers = {row["id"]: row for row in detail.data["climbers"]}
        self.assertEqual(climbers[self.climber.id]["club"], clubs[0].id)
        self.assertEqual(climbers[self.second_climber.id]["club"], clubs[1].id)
        self.assertEqual(climbers[self.climber.id]["address"], self.climber.address)
        self.assertIsNone(climbers[independent.id]["club"])

        listing = self.client.get("/api/ascents/")
        group = next(row for row in listing.data["results"] if row["id"] == self.first.id)
        self.assertEqual(group["climbers"], detail.data["climbers"])
        second = self.client.get(f"/api/ascents/{self.second.id}/")
        self.assertEqual([row["id"] for row in second.data["climbers"]], [self.climber.id])

    def test_results_incidents_and_durations(self):
        response = self.client.patch(f"/api/ascents/{self.first.id}/", {
            "group_success": False, "group_notes": "Возврат из-за травмы.",
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["planned_duration_hours"], 48)
        self.assertEqual(response.data["actual_duration_hours"], 48)
        response = self.client.patch(f"/api/participants/{self.first_participant.id}/", {
            "is_successful": False, "incident_type": "травма", "incident_details": "Растяжение.",
        })
        self.assertEqual(response.status_code, 200)
        self.first_participant.refresh_from_db()
        self.assertFalse(self.first_participant.is_successful)
        self.assertEqual(self.first_participant.incident_type, "травма")
        self.assertIsNone(self.client.get(f"/api/ascents/{self.planned.id}/").data["actual_duration_hours"])

    def test_anonymous_cannot_read_or_write(self):
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get("/api/ascents/").status_code, 401)
        self.assertEqual(self.client.post("/api/climbers/", {}).status_code, 401)

    def test_reader_can_read_but_cannot_change_data(self):
        self.client.force_authenticate(self.reader)
        self.assertEqual(self.client.get("/api/ascents/").status_code, 200)
        self.assertEqual(self.client.post("/api/climbers/", {}).status_code, 403)
        self.assertEqual(self.client.patch(f"/api/ascents/{self.first.id}/", {}).status_code, 403)
        self.assertEqual(self.client.delete(f"/api/climbers/{self.climber.id}/").status_code, 403)

    def test_invalid_dates_are_rejected_including_partial_updates(self):
        url = f"/api/ascents/{self.first.id}/"
        self.assertEqual(self.client.patch(url, {"planned_end_at": self.start.isoformat()}).status_code, 400)
        self.assertEqual(self.client.patch(url, {"actual_end_at": (self.start - timedelta(days=1)).isoformat()}).status_code, 400)
        self.assertEqual(self.client.patch(url, {"actual_start_at": None}, format="json").status_code, 400)

    def test_invalid_height_missing_foreign_key_and_duplicate_participant(self):
        self.assertEqual(self.client.patch(f"/api/mountains/{self.mountain.id}/", {"elevation_m": 0}).status_code, 400)
        self.assertEqual(self.client.post("/api/participants/", {
            "ascent": self.first.id, "climber": self.climber.id,
        }).status_code, 400)
        self.assertEqual(self.client.post("/api/participants/", {
            "ascent": self.first.id, "climber": 999999,
        }).status_code, 400)

    def test_climber_without_club_and_deleting_club(self):
        self.assertIsNone(self.client.get(f"/api/climbers/{self.climber.id}/").data["club_name"])
        club = Club.objects.create(name="Высота", country="Россия", city="Москва", contact_person="Олег", email="a@example.com", phone="123")
        self.climber.club = club
        self.climber.save()
        self.assertEqual(self.client.delete(f"/api/clubs/{club.id}/").status_code, 204)
        self.climber.refresh_from_db()
        self.assertIsNone(self.climber.club)

    def test_history_is_protected_and_missing_record_returns_404(self):
        self.assertEqual(self.client.delete(f"/api/mountains/{self.mountain.id}/").status_code, 400)
        self.assertEqual(self.client.delete(f"/api/climbers/{self.climber.id}/").status_code, 400)
        self.assertEqual(self.client.get("/api/ascents/999999/").status_code, 404)

    def test_period_includes_overlap_and_excludes_planned_ascents(self):
        params = {"date_from": "2026-07-02", "date_to": "2026-07-02"}
        response = self.client.get("/api/ascents/", params)
        self.assertEqual([row["id"] for row in response.data["results"]], [self.first.id])
        response = self.client.get("/api/climbers/", params)
        self.assertEqual(response.data["count"], 2)
        response = self.client.get("/api/climbers/", {"date_from": "2026-07-01", "date_to": "2026-07-31"})
        self.assertEqual(response.data["count"], 2)

    def test_period_uses_moscow_days_and_includes_ongoing_ascents(self):
        # 21:00 UTC соответствует полуночи следующего дня в Москве.
        boundary = self.create_ascent(parse_datetime("2026-07-14T21:00:00Z"), None)
        params = {"date_from": "2026-07-15", "date_to": "2026-07-15"}
        response = self.client.get("/api/ascents/", params)
        self.assertEqual([row["id"] for row in response.data["results"]], [boundary.id])
        params = {"date_from": "2026-07-14", "date_to": "2026-07-14"}
        self.assertEqual(self.client.get("/api/ascents/", params).data["count"], 0)

    def test_bad_period_returns_400(self):
        for params in [
            {"date_from": "2026-07-01"},
            {"date_from": "invalid", "date_to": "2026-07-31"},
            {"date_from": "2026-07-31", "date_to": "2026-07-01"},
        ]:
            self.assertEqual(self.client.get("/api/ascents/", params).status_code, 400)
        self.assertEqual(self.client.get("/api/reports/ascents/").status_code, 400)

    def test_statistics_count_people_once_and_ascent_occurrences_separately(self):
        rows = self.client.get("/api/statistics/mountain-climbers/").data["results"]
        counts = {row["id"]: row["climbers_count"] for row in rows}
        self.assertEqual(counts, {self.mountain.id: 2, self.empty_mountain.id: 0})
        rows = self.client.get("/api/statistics/climber-ascents/").data["results"]
        self.assertEqual({row["climber_id"]: row["ascents_count"] for row in rows}, {
            self.climber.id: 2, self.second_climber.id: 1,
        })

    def test_mountains_without_actual_ascents_include_planned_only_mountains(self):
        self.create_ascent(self.start, None, planned=True, mountain=self.empty_mountain)
        response = self.client.get("/api/statistics/mountains-without-ascents/")
        self.assertEqual([row["id"] for row in response.data["results"]], [self.empty_mountain.id])

    def test_report_group_order_counts_and_empty_mountains(self):
        response = self.client.get("/api/reports/ascents/", {"date_from": "2026-07-01", "date_to": "2026-07-31"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["total_groups"], 2)
        self.assertEqual(response.data["total_participants"], 3)
        self.assertEqual(response.data["unique_climbers"], 2)
        rows = {row["mountain"]["id"]: row["groups"] for row in response.data["mountains"]}
        self.assertEqual([row["id"] for row in rows[self.mountain.id]], [self.first.id, self.second.id])
        self.assertEqual([row["participants_count"] for row in rows[self.mountain.id]], [2, 1])
        self.assertEqual(rows[self.empty_mountain.id], [])
        empty = self.client.get("/api/reports/ascents/", {"date_from": "2025-01-01", "date_to": "2025-01-01"})
        self.assertEqual(empty.data["total_participants"], 0)

    def test_participant_filter(self):
        response = self.client.get("/api/participants/", {"ascent": self.first.id})
        self.assertEqual(response.data["count"], 2)
        self.assertEqual(self.client.get("/api/participants/", {"ascent": "abc"}).status_code, 400)


class AuthenticationTests(APITestCase):
    def test_registration_token_current_user_and_logout(self):
        password = "Mountain-test-4821"
        response = self.client.post("/auth/users/", {
            "username": "climber", "email": "climber@example.com",
            "password": password, "re_password": password,
        })
        self.assertEqual(response.status_code, 201)
        self.assertFalse(User.objects.get(username="climber").is_staff)
        response = self.client.post("/auth/token/login/", {"username": "climber", "password": password})
        self.assertEqual(response.status_code, 200)
        self.client.credentials(HTTP_AUTHORIZATION="Token " + response.data["auth_token"])
        self.assertEqual(self.client.get("/auth/users/me/").data["username"], "climber")
        self.assertEqual(self.client.get("/api/ascents/").status_code, 200)
        self.assertEqual(self.client.post("/auth/token/logout/").status_code, 204)
        self.assertEqual(self.client.get("/auth/users/me/").status_code, 401)

    def test_wrong_password_and_password_retype_are_rejected(self):
        response = self.client.post("/auth/users/", {
            "username": "climber", "password": "Mountain-test-4821", "re_password": "other",
        })
        self.assertEqual(response.status_code, 400)
        self.assertEqual(self.client.post("/auth/token/login/", {
            "username": "nobody", "password": "wrong",
        }).status_code, 400)
