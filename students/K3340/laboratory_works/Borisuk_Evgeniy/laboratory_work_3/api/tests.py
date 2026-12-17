"""API workflows and database protection for the billiard club."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, time, timedelta
from io import StringIO
from threading import Barrier
from unittest.mock import patch
from zoneinfo import ZoneInfo

from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.core.management.base import CommandError
from django.db import IntegrityError, close_old_connections, connections, transaction
from django.test import TransactionTestCase
from django.urls import reverse
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient, APITestCase

from accounts.models import User
from bookings.models import Booking
from bookings.services import create_booking
from club.exceptions import ConflictError
from club.models import BilliardType, OpeningHours, Table, Tariff
from club.services import save_catalog

START = datetime(2030, 1, 7, 12, tzinfo=ZoneInfo("Europe/Moscow"))
NOW = START - timedelta(hours=2)
PASSWORD = "Cue-table-741!Long"


def create_state():
    for day in range(1, 8):
        OpeningHours.objects.update_or_create(
            weekday=day, defaults={"is_closed": False, "opens_at": time(10), "closes_at": time(23)}
        )
    user = User.objects.create_user(username="client", email="client@example.com")
    admin = User.objects.create_user(username="manager", email="manager@example.com", is_staff=True)
    kind = BilliardType.objects.create(name="Пул")
    tariff = Tariff.objects.create(code="V1", name="Стандарт", hourly_price="601.01")
    return user, admin, Table.objects.create(number=1, billiard_type=kind, tariff=tariff)


class ClubAPIBase(APITestCase):
    def setUp(self):
        self.user, self.admin, self.table = create_state()
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Token {Token.objects.create(user=self.user).key}"
        )
        self.staff, self.guest = APIClient(), APIClient()
        self.staff.credentials(
            HTTP_AUTHORIZATION=f"Token {Token.objects.create(user=self.admin).key}"
        )
        clock = patch("django.utils.timezone.now", return_value=NOW)
        clock.start()
        self.addCleanup(clock.stop)
        self.payload = {
            "table": self.table.pk,
            "starts_at": START.isoformat(),
            "ends_at": (START + timedelta(minutes=30)).isoformat(),
        }

    def reserve(self, client=None, **changes):
        return (client or self.client).post("/api/bookings/", self.payload | changes, format="json")


class ClubAPITests(ClubAPIBase):
    def test_registration_token_profile_password_change_and_logout(self):
        payload = {"username": "new", "email": "new@example.com", "password": PASSWORD}
        self.assertEqual(self.guest.post("/auth/users/", payload).status_code, 201)
        self.assertFalse(User.objects.get(username="new").is_staff)
        login = self.guest.post("/auth/token/login/", {"username": "new", "password": PASSWORD})
        self.assertEqual(login.status_code, 200)
        self.guest.credentials(HTTP_AUTHORIZATION=f"Token {login.data['auth_token']}")
        self.assertEqual(self.guest.get("/auth/users/me/").data["username"], "new")
        changed = self.guest.post(
            "/auth/users/set_password/",
            {"current_password": PASSWORD, "new_password": "Another-cue-852!Long"},
        )
        self.assertEqual(changed.status_code, 204)
        self.assertEqual(self.guest.get("/auth/users/me/").status_code, 401)
        self.guest.credentials()
        login = self.guest.post(
            "/auth/token/login/", {"username": "new", "password": "Another-cue-852!Long"}
        )
        self.assertEqual(login.status_code, 200)
        self.guest.credentials(HTTP_AUTHORIZATION=f"Token {login.data['auth_token']}")
        self.assertEqual(self.guest.post("/auth/token/logout/").status_code, 204)
        self.assertEqual(self.guest.get("/auth/users/me/").status_code, 401)

    def test_bad_registration_privilege_fields_and_inactive_tokens(self):
        base = {"username": "new", "email": "new@example.com", "password": PASSWORD}
        for change in [
            {"email": ""},
            {"password": "123"},
            {"is_staff": True},
            {"is_superuser": True},
        ]:
            with self.subTest(change=change):
                self.assertEqual(self.guest.post("/auth/users/", base | change).status_code, 400)
        self.assertEqual(self.client.patch("/auth/users/me/", {"is_staff": True}).status_code, 400)
        User.objects.filter(pk=self.user.pk).update(is_active=False)
        self.assertEqual(self.client.get("/auth/users/me/").status_code, 401)

    def test_catalog_is_public_and_writes_require_staff(self):
        for name in ["billiard-type", "table", "tariff", "opening-hours"]:
            url = reverse(f"{name}-list")
            with self.subTest(resource=name):
                self.assertEqual(self.guest.get(url).status_code, 200)
                self.assertEqual(self.guest.post(url, {}).status_code, 401)
                self.assertEqual(self.client.post(url, {}).status_code, 403)
        self.assertEqual(self.guest.get("/api/bookings/").status_code, 401)
        self.assertEqual(self.reserve(client=self.guest).status_code, 401)
        self.assertEqual(self.guest.get("/api/tables/", {"billiard_type": "bad"}).status_code, 400)
        Table.objects.filter(pk=self.table.pk).update(is_active=False)
        self.assertEqual(self.guest.get("/api/tables/").data["count"], 0)
        self.assertEqual(self.staff.get("/api/tables/").data["count"], 1)

    def test_price_conflicts_cancellation_and_rebooking(self):
        response = self.reserve()
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(response.data["total_price"], "300.51")
        self.assertEqual(self.reserve().status_code, 409)
        self.assertEqual(
            self.reserve(
                starts_at=(START + timedelta(minutes=30)).isoformat(),
                ends_at=(START + timedelta(hours=1)).isoformat(),
            ).status_code,
            201,
        )
        url = f"/api/bookings/{response.data['id']}/cancel/"
        cancelled = self.client.post(url)
        self.assertEqual(cancelled.data["status"], "cancelled")
        self.assertEqual(self.client.post(url).data["cancelled_at"], cancelled.data["cancelled_at"])
        self.assertEqual(self.reserve().status_code, 201)

    def test_bad_intervals_and_server_owned_fields_are_rejected(self):
        changes = [
            {"starts_at": START.replace(tzinfo=None).isoformat()},
            {"starts_at": "bad"},
            {"starts_at": (START + timedelta(minutes=1)).isoformat()},
            {"starts_at": NOW.isoformat()},
            {"ends_at": START.isoformat()},
            {"ends_at": (START + timedelta(hours=5)).isoformat()},
            {"ends_at": (START + timedelta(days=1)).isoformat()},
            {"starts_at": START.replace(hour=8).isoformat()},
            {"table": 999999},
        ]
        for field, value in {
            "user": self.admin.pk,
            "total_price": "1.00",
            "status": "cancelled",
        }.items():
            changes.append({field: value})
        for change in changes:
            with self.subTest(change=change):
                self.assertEqual(self.reserve(**change).status_code, 400)
        self.assertFalse(Booking.objects.exists())

    def test_closed_hours_and_inactive_catalog_prevent_reservations(self):
        for model, pk, changes, status in [
            (OpeningHours, 1, {"is_closed": True, "opens_at": None, "closes_at": None}, 400),
            (OpeningHours, 1, {"opens_at": time(13)}, 400),
            (OpeningHours, 1, {"closes_at": time(12)}, 400),
            (Table, self.table.pk, {"is_active": False}, 409),
            (Tariff, self.table.tariff_id, {"is_active": False}, 409),
        ]:
            with self.subTest(model=model.__name__, changes=changes), transaction.atomic():
                model.objects.filter(pk=pk).update(**changes)
                self.assertEqual(self.reserve().status_code, status)
                self.assertFalse(Booking.objects.exists())
                transaction.set_rollback(True)

    def test_four_hour_booking_accepts_utc_and_preserves_local_time(self):
        response = self.reserve(
            starts_at=START.astimezone(ZoneInfo("UTC")).isoformat(),
            ends_at=(START + timedelta(hours=4)).astimezone(ZoneInfo("UTC")).isoformat(),
        )
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(response.data["starts_at"], START.isoformat())
        self.assertEqual(response.data["total_price"], "2404.04")

    def test_booking_privacy_read_only_history_and_cancellation_deadline(self):
        booking = self.reserve(client=self.staff).data["id"]
        url = f"/api/bookings/{booking}/"
        cancel = f"/api/bookings/{booking}/cancel/"
        self.assertEqual(self.client.get("/api/bookings/").data["count"], 0)
        self.assertEqual(self.staff.get("/api/bookings/").data["count"], 1)
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(self.client.post(cancel).status_code, 404)
        self.assertEqual(self.staff.patch(url, {"total_price": "1"}).status_code, 405)
        self.assertEqual(self.staff.delete(url).status_code, 405)
        own = self.reserve(
            starts_at=(START + timedelta(hours=1)).isoformat(),
            ends_at=(START + timedelta(hours=2)).isoformat(),
        ).data["id"]
        with patch("django.utils.timezone.now", return_value=START + timedelta(hours=1)):
            self.assertEqual(self.client.post(f"/api/bookings/{own}/cancel/").status_code, 409)
            self.assertEqual(self.staff.post(f"/api/bookings/{own}/cancel/").status_code, 200)

    def test_availability_hides_clients_and_releases_cancelled_slots(self):
        url = f"/api/tables/{self.table.pk}/availability/"
        for params in [{}, {"date": "bad"}, {"date": "2020-01-01"}]:
            self.assertEqual(self.guest.get(url, params).status_code, 400)
        params = {"date": START.date()}
        free = self.guest.get(url, params).data["free_slots"]
        booking = self.reserve().data["id"]
        busy = self.guest.get(url, params).data
        self.assertEqual(set(busy["busy"][0]), {"starts_at", "ends_at"})
        self.assertEqual(len(free) - len(busy["free_slots"]), 1)
        self.client.post(f"/api/bookings/{booking}/cancel/")
        self.assertEqual(self.guest.get(url, params).data["free_slots"], free)

    def test_catalog_edits_preserve_booking_and_price_history(self):
        booking = self.reserve().data["id"]
        kind = BilliardType.objects.create(name="Снукер")
        tariff = self.staff.post(
            "/api/tariffs/", {"code": "V2", "name": "Новый", "hourly_price": "900.00"}
        )
        self.assertEqual(tariff.status_code, 201)
        table_url = f"/api/tables/{self.table.pk}/"
        tariff_url = f"/api/tariffs/{self.table.tariff_id}/"
        for url, data, expected in [
            (table_url, {"is_active": False}, 409),
            (table_url, {"billiard_type": kind.pk}, 409),
            (tariff_url, {"is_active": False}, 409),
            (tariff_url, {"hourly_price": "1"}, 400),
            ("/api/opening-hours/1/", {"is_closed": True}, 409),
            ("/api/opening-hours/2/", {"opens_at": "23:00:00"}, 400),
        ]:
            self.assertEqual(self.staff.patch(url, data).status_code, expected)
        self.assertEqual(
            self.staff.patch(table_url, {"tariff": tariff.data["id"]}).status_code, 200
        )
        self.assertEqual(self.staff.get(f"/api/bookings/{booking}/").data["total_price"], "300.51")
        self.assertEqual(self.staff.delete(table_url).status_code, 405)
        self.assertEqual(self.staff.post("/api/opening-hours/", {}).status_code, 405)

    def test_demo_is_repeatable_and_conflicts_roll_back(self):
        with self.assertRaises(CommandError):
            call_command("seed_demo", admin_username="client", stdout=StringIO())
        with self.assertRaises(CommandError):
            call_command("seed_demo", admin_username="manager", stdout=StringIO())
        self.assertFalse(Tariff.objects.filter(code="DEMO_V1").exists())
        self.table.delete()
        for _ in range(2):
            call_command("seed_demo", admin_username="manager", stdout=StringIO())
        self.assertEqual(Table.objects.count(), 3)
        self.assertEqual(OpeningHours.objects.filter(is_closed=False).count(), 7)

    def test_database_rejects_direct_overlaps(self):
        booking = self.reserve().data["id"]
        values = Booking.objects.values(
            "user_id", "table_id", "tariff_id", "starts_at", "ends_at", "total_price"
        ).get(pk=booking)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Booking.objects.create(**values)


class ConcurrentBookingTests(TransactionTestCase):
    def setUp(self):
        self.user, _, self.table = create_state()

    def reserve(self):
        return create_booking(
            actor=self.user,
            table_id=self.table.pk,
            starts_at=START,
            ends_at=START + timedelta(hours=1),
        )

    def race(self, *operations):
        barrier = Barrier(2, timeout=10)

        def run(operation):
            close_old_connections()
            try:
                with connections["default"].cursor() as cursor:
                    cursor.execute("SET lock_timeout = '10s'")
                barrier.wait()
                try:
                    operation()
                    return "saved"
                except ConflictError, ValidationError:
                    return "conflict"
            finally:
                connections.close_all()

        with (
            patch("django.utils.timezone.now", return_value=NOW),
            ThreadPoolExecutor(max_workers=2) as pool,
        ):
            return list(pool.map(run, operations))

    def test_only_one_simultaneous_booking_succeeds(self):
        self.assertCountEqual(self.race(self.reserve, self.reserve), ["saved", "conflict"])
        self.assertEqual(Booking.objects.count(), 1)

    def test_schedule_closure_cannot_invalidate_simultaneous_booking(self):
        def close_day():
            save_catalog(OpeningHours.objects.get(pk=1), {"is_closed": True})

        self.assertCountEqual(self.race(self.reserve, close_day), ["saved", "conflict"])
        self.assertEqual(Booking.objects.exists(), not OpeningHours.objects.get(pk=1).is_closed)
