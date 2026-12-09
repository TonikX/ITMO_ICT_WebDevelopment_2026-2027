from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from decimal import Decimal
from threading import Barrier
from django.core.exceptions import ValidationError
from django.db import connection, close_old_connections
from django.test import TestCase, TransactionTestCase, Client
from django.urls import reverse
from django.utils import timezone
from project_first_app.models import User
from .models import Hotel, Room, Amenity, Booking, Review


class HotelTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            "guest", password="MapleGarden!2026", first_name="Первый", last_name="Гость"
        )
        cls.other = User.objects.create_user("other", password="MapleGarden!2026")
        cls.staff = User.objects.create_superuser("admin", "demo@example.test", "MapleGarden!2026")
        cls.hotel = Hotel.objects.create(
            name="Тихий берег",
            city="Казань",
            address="Демо",
            owner_name="Демо",
            description="Отель",
        )
        cls.room = Room.objects.create(
            hotel=cls.hotel,
            number="101",
            room_type="standard",
            price=Decimal("4200"),
            capacity=2,
            description="Комната",
        )
        cls.today = timezone.localdate()

    def booking(self, **kwargs):
        data = {
            "user": self.user,
            "room": self.room,
            "check_in": self.today,
            "check_out": self.today + timedelta(days=2),
            "guests": 2,
        }
        data.update(kwargs)
        return Booking.objects.create(**data)

    def payload(self, **kwargs):
        data = {
            "check_in": self.today.isoformat(),
            "check_out": (self.today + timedelta(days=2)).isoformat(),
            "guests": 2,
        }
        data.update(kwargs)
        return data

    def test_guest_can_browse_but_writes_require_login(self):
        self.assertContains(self.client.get(reverse("home")), "Тихий берег")
        self.assertContains(
            self.client.get(reverse("hotels:room_detail", args=[self.room.pk])), "4200"
        )
        for action in ["booking_create", "review_create"]:
            response = self.client.post(
                reverse("hotels:" + action, args=[self.room.pk]), self.payload()
            )
            self.assertEqual(response.status_code, 302)
            self.assertIn("/accounts/login/?next=", response.url)
        self.assertEqual(Booking.objects.count(), 0)

    def test_booking_create_edit_delete_with_price_snapshot(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse("hotels:booking_create", args=[self.room.pk]),
            self.payload(user=self.other.pk, status="checked_in"),
        )
        self.assertEqual(response.status_code, 302)
        booking = Booking.objects.get()
        self.assertEqual(booking.user, self.user)
        self.assertEqual(booking.status, Booking.BOOKED)
        self.assertEqual(booking.total_price, Decimal("8400"))
        self.room.price = Decimal("9999")
        self.room.save()
        response = self.client.post(
            reverse("hotels:booking_edit", args=[booking.pk]),
            self.payload(check_out=(self.today + timedelta(days=3)).isoformat()),
        )
        self.assertEqual(response.status_code, 302)
        booking.refresh_from_db()
        self.assertEqual(booking.total_price, Decimal("12600"))
        self.assertContains(self.client.get(reverse("hotels:my_bookings")), "12600")
        delete = reverse("hotels:booking_delete", args=[booking.pk])
        self.assertEqual(self.client.get(delete).status_code, 200)
        self.assertTrue(Booking.objects.filter(pk=booking.pk).exists())
        self.assertEqual(self.client.post(delete).status_code, 302)
        self.assertFalse(Booking.objects.exists())

    def test_other_user_cannot_view_modify_or_delete_reservation(self):
        booking = self.booking()
        self.client.force_login(self.other)
        self.assertNotContains(
            self.client.get(reverse("hotels:my_bookings")), "Бронь №{}".format(booking.pk)
        )
        for action in ["booking_edit", "booking_delete"]:
            url = reverse("hotels:" + action, args=[booking.pk])
            self.assertEqual(self.client.get(url).status_code, 404)
            self.assertEqual(self.client.post(url, self.payload()).status_code, 404)
        self.assertTrue(Booking.objects.filter(pk=booking.pk).exists())

    def test_invalid_booking_dates_capacity_and_overlap(self):
        self.client.force_login(self.user)
        url = reverse("hotels:booking_create", args=[self.room.pk])
        for data in [
            self.payload(guests=3),
            self.payload(guests=0),
            self.payload(check_out=self.today.isoformat()),
            self.payload(check_in=(self.today - timedelta(days=1)).isoformat()),
            self.payload(check_in="invalid"),
        ]:
            self.assertEqual(self.client.post(url, data).status_code, 200)
            self.assertEqual(Booking.objects.count(), 0)
        self.booking()
        self.assertContains(self.client.post(url, self.payload()), "уже занят")
        self.assertEqual(Booking.objects.count(), 1)
        self.assertEqual(
            self.client.post(
                url,
                self.payload(
                    check_in=(self.today + timedelta(days=2)).isoformat(),
                    check_out=(self.today + timedelta(days=3)).isoformat(),
                ),
            ).status_code,
            302,
        )

    def test_catalog_filters_availability_and_malformed_values(self):
        wifi = Amenity.objects.create(name="Wi-Fi")
        self.room.amenities.add(wifi)
        url = reverse("home")
        self.assertContains(
            self.client.get(
                url, {"q": "берег", "guests": 2, "max_price": 5000, "amenity": wifi.pk}
            ),
            "Тихий берег",
        )
        self.assertNotContains(self.client.get(url, {"guests": 3}), "Посмотреть номер")
        self.assertNotContains(self.client.get(url, {"max_price": 4000}), "Посмотреть номер")
        self.booking()
        self.assertNotContains(self.client.get(url, self.payload()), "Посмотреть номер")
        for query in [
            {"guests": "abc"},
            {"hotel": "wrong"},
            {"check_in": "2027-01-01"},
            {"check_in": "x", "check_out": "x"},
        ]:
            self.assertEqual(self.client.get(url, query).status_code, 200)

    def test_cyrillic_search_is_case_insensitive(self):
        self.assertContains(self.client.get(reverse("home"), {"q": "тиХИЙ"}), "Посмотреть номер")

    def test_catalog_pagination_keeps_filters(self):
        for i in range(8):
            Room.objects.create(
                hotel=self.hotel,
                number=str(200 + i),
                room_type="standard",
                price=1000,
                capacity=2,
                description="Комната",
            )
        response = self.client.get(reverse("home"), {"room_type": "standard", "page": 2})
        self.assertContains(response, "room_type=standard")
        self.assertEqual(response.content.decode().count("Посмотреть номер"), 3)
        self.assertEqual(self.client.get(reverse("home"), {"page": "invalid"}).status_code, 200)

    def test_review_rating_dates_author_and_html_escaping(self):
        self.client.force_login(self.user)
        url = reverse("hotels:review_create", args=[self.room.pk])
        data = {
            "stay_start": (self.today - timedelta(days=4)).isoformat(),
            "stay_end": self.today.isoformat(),
            "rating": 10,
            "text": "<script>alert(1)</script>",
            "user": self.other.pk,
        }
        for invalid in [
            {"rating": 0},
            {"rating": 11},
            {"stay_end": (self.today + timedelta(days=1)).isoformat()},
            {"stay_start": self.today.isoformat()},
        ]:
            self.assertEqual(self.client.post(url, dict(data, **invalid)).status_code, 200)
            self.assertEqual(Review.objects.count(), 0)
        self.assertEqual(self.client.post(url, data).status_code, 302)
        self.assertEqual(Review.objects.get().user, self.user)
        response = self.client.get(reverse("hotels:room_detail", args=[self.room.pk]))
        self.assertNotContains(response, data["text"])
        self.assertContains(response, "&lt;script&gt;")
        self.assertContains(response, "10 / 10")

    def test_staff_routes_reject_regular_users(self):
        booking = self.booking()
        self.client.force_login(self.user)
        for name in ["staff_bookings", "guests_report"]:
            self.assertEqual(self.client.get(reverse("hotels:" + name)).status_code, 403)
        self.assertEqual(
            self.client.post(
                reverse("hotels:change_status", args=[booking.pk]), {"action": "checked_in"}
            ).status_code,
            403,
        )
        self.assertNotContains(self.client.get(reverse("home")), "Постояльцы")

    def test_client_staff_check_in_out_and_state_transitions(self):
        booking = self.booking()
        self.client.force_login(self.staff)
        url = reverse("hotels:change_status", args=[booking.pk])
        self.assertEqual(self.client.get(url).status_code, 405)
        self.client.post(url, {"action": Booking.CHECKED_OUT})
        booking.refresh_from_db()
        self.assertEqual(booking.status, Booking.BOOKED)
        self.client.post(url, {"action": Booking.CHECKED_IN})
        booking.refresh_from_db()
        self.assertEqual(booking.status, Booking.CHECKED_IN)
        self.assertIsNotNone(booking.checked_in_at)
        self.client.force_login(self.user)
        self.assertEqual(
            self.client.post(reverse("hotels:booking_delete", args=[booking.pk])).status_code, 404
        )
        self.assertEqual(
            self.client.post(
                reverse("hotels:booking_edit", args=[booking.pk]), self.payload()
            ).status_code,
            404,
        )
        self.client.force_login(self.staff)
        self.client.post(url, {"action": Booking.CHECKED_OUT})
        booking.refresh_from_db()
        self.assertEqual(booking.status, Booking.CHECKED_OUT)
        self.assertIsNotNone(booking.checked_out_at)
        self.client.post(url, {"action": Booking.CHECKED_IN})
        booking.refresh_from_db()
        self.assertEqual(booking.status, Booking.CHECKED_OUT)

    def test_future_booking_cannot_be_checked_in(self):
        booking = self.booking(
            check_in=self.today + timedelta(days=4), check_out=self.today + timedelta(days=6)
        )
        booking.status = Booking.CHECKED_IN
        with self.assertRaises(ValidationError):
            booking.save()

    def test_django_admin_can_check_in_and_check_out(self):
        booking = self.booking()
        self.client.force_login(self.staff)
        url = reverse("admin:hotels_booking_change", args=[booking.pk])
        data = dict(
            self.payload(),
            user=self.user.pk,
            room=self.room.pk,
            status=Booking.CHECKED_IN,
            _save="Сохранить",
        )
        self.assertEqual(self.client.post(url, data).status_code, 302)
        booking.refresh_from_db()
        self.assertEqual(booking.status, Booking.CHECKED_IN)
        data["status"] = Booking.CHECKED_OUT
        self.assertEqual(self.client.post(url, data).status_code, 302)
        booking.refresh_from_db()
        self.assertEqual(booking.status, Booking.CHECKED_OUT)

    def test_month_report_uses_actual_stay_overlap_and_hotel_filter(self):
        now = timezone.now()
        recent = self.booking(
            check_in=self.today - timedelta(days=10), check_out=self.today - timedelta(days=8)
        )
        Booking.objects.filter(pk=recent.pk).update(
            status=Booking.CHECKED_OUT,
            checked_in_at=now - timedelta(days=10),
            checked_out_at=now - timedelta(days=8),
        )
        old = self.booking(
            check_in=self.today - timedelta(days=50), check_out=self.today - timedelta(days=40)
        )
        Booking.objects.filter(pk=old.pk).update(
            status=Booking.CHECKED_OUT,
            checked_in_at=now - timedelta(days=50),
            checked_out_at=now - timedelta(days=40),
        )
        long = self.booking(
            check_in=self.today - timedelta(days=39), check_out=self.today - timedelta(days=12)
        )
        Booking.objects.filter(pk=long.pk).update(
            status=Booking.CHECKED_OUT,
            checked_in_at=now - timedelta(days=39),
            checked_out_at=now - timedelta(days=12),
        )
        future = self.booking(
            check_in=self.today + timedelta(days=4), check_out=self.today + timedelta(days=5)
        )
        self.client.force_login(self.staff)
        url = reverse("hotels:guests_report")
        response = self.client.get(url)
        for included in [recent, long]:
            self.assertContains(response, "Бронь №{}".format(included.pk))
        for excluded in [old, future]:
            self.assertNotContains(response, "Бронь №{}".format(excluded.pk))
        self.assertNotContains(self.client.get(url, {"hotel": "999999"}), "Первый Гость")
        self.assertEqual(self.client.get(url, {"hotel": "invalid"}).status_code, 200)

    def test_post_forms_enforce_csrf(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.user)
        self.assertEqual(
            client.post(
                reverse("hotels:booking_create", args=[self.room.pk]), self.payload()
            ).status_code,
            403,
        )


class BookingConcurrencyTests(TransactionTestCase):
    def test_simultaneous_bookings_only_one_wins(self):
        self.assertEqual(connection.vendor, "postgresql")
        user = User.objects.create_user("parallel")
        hotel = Hotel.objects.create(
            name="Тест", city="Демо", owner_name="Демо", address="Демо", description="Тест"
        )
        room = Room.objects.create(
            hotel=hotel,
            number="1",
            room_type="standard",
            price=1000,
            capacity=2,
            description="Тест",
        )
        barrier = Barrier(2)

        def reserve():
            close_old_connections()
            try:
                barrier.wait(timeout=10)
                Booking.objects.create(
                    user_id=user.pk,
                    room_id=room.pk,
                    check_in=timezone.localdate(),
                    check_out=timezone.localdate() + timedelta(days=2),
                    guests=1,
                )
                return "created"
            except ValidationError:
                return "rejected"
            finally:
                close_old_connections()

        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(lambda _: reserve(), range(2)))
        self.assertCountEqual(results, ["created", "rejected"])
        self.assertEqual(Booking.objects.count(), 1)
