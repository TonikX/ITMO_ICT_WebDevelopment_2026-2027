from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Hotel, Reservation, Review, Room, RoomType


class HotelSiteTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user_model = get_user_model()
        cls.user = user_model.objects.create_user(
            username="guest",
            email="guest@example.com",
            password="StrongPass123!",
        )
        cls.other_user = user_model.objects.create_user(
            username="other",
            email="other@example.com",
            password="StrongPass123!",
        )
        cls.staff = user_model.objects.create_user(
            username="staff",
            email="staff@example.com",
            password="StrongPass123!",
            is_staff=True,
        )
        cls.hotel = Hotel.objects.create(
            name="Тестовый отель",
            owner=cls.staff,
            address="Санкт-Петербург",
            description="Отель для автоматических тестов.",
        )
        cls.room_type = RoomType.objects.create(
            hotel=cls.hotel,
            name="Стандарт",
            description="Двухместный номер",
            price_per_night=5000,
            capacity=2,
        )
        cls.room = Room.objects.create(
            hotel=cls.hotel,
            room_type=cls.room_type,
            number="101",
        )
        cls.second_room = Room.objects.create(
            hotel=cls.hotel,
            room_type=cls.room_type,
            number="102",
        )

    def future_dates(self):
        check_in = timezone.localdate() + timedelta(days=10)
        return check_in, check_in + timedelta(days=3)

    def create_reservation(self, user=None, status=Reservation.Status.PENDING):
        check_in, check_out = self.future_dates()
        return Reservation.objects.create(
            guest=user or self.user,
            room=self.room,
            check_in_date=check_in,
            check_out_date=check_out,
            guests_count=2,
            status=status,
        )

    def test_catalog_search_and_detail_render(self):
        response = self.client.get(reverse("hotels:hotel_list"), {"q": "Тестовый"})
        self.assertContains(response, "Тестовый отель")
        detail = self.client.get(
            reverse("hotels:hotel_detail", kwargs={"pk": self.hotel.pk}),
        )
        self.assertEqual(detail.status_code, 200)
        self.assertContains(detail, "Стандарт")

    def test_catalog_pagination_renders_first_and_second_pages(self):
        for index in range(7):
            Hotel.objects.create(
                name=f"Отель {index}",
                owner=self.staff,
                address="Санкт-Петербург",
                description="Отель для проверки пагинации.",
            )

        first_page = self.client.get(reverse("hotels:hotel_list"))
        second_page = self.client.get(
            reverse("hotels:hotel_list"),
            {"page": 2},
        )

        self.assertEqual(first_page.status_code, 200)
        self.assertEqual(second_page.status_code, 200)
        self.assertContains(first_page, "Вперёд")
        self.assertContains(second_page, "Назад")

    def test_reservation_creation_requires_login(self):
        response = self.client.get(
            reverse(
                "hotels:reservation_create",
                kwargs={"room_type_pk": self.room_type.pk},
            ),
        )
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("accounts:login"), response.url)

    def test_logged_in_user_can_create_reservation(self):
        self.client.force_login(self.user)
        check_in, check_out = self.future_dates()
        response = self.client.post(
            reverse(
                "hotels:reservation_create",
                kwargs={"room_type_pk": self.room_type.pk},
            ),
            {
                "check_in_date": check_in.isoformat(),
                "check_out_date": check_out.isoformat(),
                "guests_count": 2,
            },
        )
        self.assertRedirects(response, reverse("hotels:reservation_list"))
        reservation = Reservation.objects.get(guest=self.user)
        self.assertEqual(reservation.total_price, 15000)

    def test_user_cannot_change_another_users_reservation(self):
        reservation = self.create_reservation()
        self.client.force_login(self.other_user)
        response = self.client.get(
            reverse(
                "hotels:reservation_update",
                kwargs={"pk": reservation.pk},
            ),
        )
        self.assertEqual(response.status_code, 404)

    def test_owner_can_delete_pending_reservation(self):
        reservation = self.create_reservation()
        self.client.force_login(self.user)
        response = self.client.post(
            reverse(
                "hotels:reservation_delete",
                kwargs={"pk": reservation.pk},
            ),
        )
        self.assertRedirects(response, reverse("hotels:reservation_list"))
        self.assertFalse(Reservation.objects.filter(pk=reservation.pk).exists())

    def test_completed_guest_can_publish_one_review(self):
        reservation = self.create_reservation(
            status=Reservation.Status.COMPLETED,
        )
        self.client.force_login(self.user)
        response = self.client.post(
            reverse(
                "hotels:review_create",
                kwargs={"reservation_pk": reservation.pk},
            ),
            {"rating": 9, "text": "Всё понравилось."},
        )
        self.assertRedirects(response, reverse("hotels:reservation_list"))
        review = Review.objects.get(reservation=reservation)
        self.assertEqual(review.author, self.user)
        self.assertEqual(review.stay_start, reservation.check_in_date)

    def test_guest_report_is_available_only_to_staff(self):
        url = reverse("hotels:guest_report")
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(url).status_code, 403)

        self.client.force_login(self.staff)
        self.assertEqual(self.client.get(url).status_code, 200)
