from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from unittest import skipUnless

from django.contrib.auth import get_user_model
from django.db import connection, connections
from django.test import Client, TestCase, TransactionTestCase
from django.urls import reverse
from django.utils import timezone

from .models import Booking, Building, Feature, Room
from .workflow import save_request


def make_room(code="104"):
    building, _ = Building.objects.get_or_create(name="Северный", address="Учебная улица, 1")
    return Room.objects.create(building=building, code=code, name=f"Семинарская {code}", capacity=20)


class SiteTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.room = make_room()
        cls.owner = get_user_model().objects.create_user("student")
        cls.stranger = get_user_model().objects.create_user("visitor")
        cls.staff = get_user_model().objects.create_superuser("coordinator")
        cls.day = timezone.localdate().isoformat()
        cls.booking = Booking.objects.create(room=cls.room, owner=cls.owner, day=cls.day, slot=10, purpose="Семинар")

    def test_jinja_catalog_filter_pagination_and_escaping(self):
        projector = Feature.objects.create(name="Проектор")
        for number in range(110, 116):
            make_room(str(number)).features.add(projector)
        self.room.name = "<b>Помещение</b>"
        self.room.save(update_fields=["name"])
        page = self.client.get(reverse("catalog"), {"q": "Семинарская", "feature": projector.pk})
        self.assertContains(page, "Найдено аудиторий: 6")
        self.assertContains(page, f"feature={projector.pk}&amp;page=2")
        self.assertContains(self.client.get(reverse("room-detail", args=[self.room.pk])), "&lt;b&gt;Помещение&lt;/b&gt;")

    def test_session_registration_login_and_logout_honor_csrf(self):
        client = Client(enforce_csrf_checks=True)
        signup = reverse("register")
        response = client.get(signup)
        self.assertContains(response, "csrfmiddlewaretoken")
        data = {"username": "new_student", "password1": "Studio-Wagon-912!", "password2": "Studio-Wagon-912!"}
        self.assertEqual(client.post(signup, data).status_code, 403)
        data["csrfmiddlewaretoken"] = client.cookies["csrftoken"].value
        self.assertRedirects(client.post(signup, data), reverse("catalog"))
        self.assertEqual(client.get(reverse("mine")).status_code, 200)
        logout = reverse("logout")
        self.assertEqual(client.get(logout).status_code, 405)
        self.assertRedirects(
            client.post(logout, {"csrfmiddlewaretoken": client.cookies["csrftoken"].value}), reverse("catalog")
        )
        self.assertContains(client.get(reverse("login")), "Войти")

    def test_owner_isolation_and_staff_only_navigation(self):
        self.client.force_login(self.stranger)
        self.assertNotContains(self.client.get(reverse("mine")), "Семинар")
        self.assertNotContains(self.client.get(reverse("catalog")), "Модерация")
        self.assertEqual(self.client.get(reverse("moderation")).status_code, 403)
        self.assertEqual(self.client.post(reverse("booking-decide", args=[self.booking.pk]), {"status": "approved"}).status_code, 403)
        self.assertEqual(self.client.get(reverse("booking-edit", args=[self.booking.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse("booking-delete", args=[self.booking.pk])).status_code, 404)

    def test_booking_create_update_conflict_and_delete(self):
        self.client.force_login(self.owner)
        self.assertContains(self.client.get(reverse("booking-create"), {"room": self.room.pk}), "Бронирование аудитории")
        data = {"room": self.room.pk, "day": self.day, "slot": 10, "purpose": "Консультация"}
        self.assertContains(self.client.post(reverse("booking-create"), data), "Это время уже занято")
        data["slot"] = 11
        self.assertRedirects(self.client.post(reverse("booking-create"), data), reverse("mine"))
        entry = Booking.objects.get(slot=11)
        data["purpose"] = "Практикум"
        self.assertRedirects(self.client.post(reverse("booking-edit", args=[entry.pk]), data), reverse("mine"))
        entry.refresh_from_db()
        self.assertEqual(entry.purpose, "Практикум")
        self.assertEqual(self.client.get(reverse("booking-delete", args=[entry.pk])).status_code, 405)
        self.assertRedirects(self.client.post(reverse("booking-delete", args=[entry.pk])), reverse("mine"))
        self.assertFalse(Booking.objects.filter(pk=entry.pk).exists())

    def test_staff_decision_via_site_and_django_admin(self):
        self.client.force_login(self.staff)
        self.assertContains(self.client.get(reverse("catalog")), "Модерация")
        self.assertContains(self.client.get(reverse("moderation")), self.owner.username)
        self.assertRedirects(
            self.client.post(reverse("booking-decide", args=[self.booking.pk]), {"status": "approved"}),
            reverse("moderation"),
        )
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.status, Booking.Status.APPROVED)
        final_url = reverse("admin:rooms_booking_change", args=[self.booking.pk])
        self.assertEqual(self.client.post(final_url, {"status": "rejected", "_save": "1"}).status_code, 302)
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.status, Booking.Status.APPROVED)
        other = Booking.objects.create(room=self.room, owner=self.owner, day=self.day, slot=11, purpose="Лабораторная")
        admin_url = reverse("admin:rooms_booking_change", args=[other.pk])
        self.assertEqual(self.client.post(admin_url, {"status": "rejected", "_save": "1"}).status_code, 302)
        other.refresh_from_db()
        self.assertEqual(other.status, Booking.Status.REJECTED)


@skipUnless(connection.vendor == "postgresql", "Concurrency test uses PostgreSQL.")
class SlotConcurrencyTest(TransactionTestCase):
    def test_two_simultaneous_requests_leave_one_active_booking(self):
        room = make_room()
        users = [get_user_model().objects.create_user(name) for name in ("first", "second")]
        barrier = Barrier(2)
        day = timezone.localdate()

        def attempt(owner_id):
            try:
                booking = Booking(room_id=room.pk, owner_id=owner_id, day=day, slot=12, purpose="Занятие")
                barrier.wait(timeout=10)
                return save_request(booking)
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as pool:
            outcomes = list(pool.map(attempt, [owner.pk for owner in users]))
        self.assertCountEqual(outcomes, [True, False])
        self.assertEqual(Booking.objects.filter(room=room, day=day, slot=12).count(), 1)
