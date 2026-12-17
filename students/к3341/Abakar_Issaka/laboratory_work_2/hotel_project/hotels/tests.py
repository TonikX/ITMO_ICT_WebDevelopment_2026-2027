from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Owner, Hotel, RoomType, Room, Reservation, Review

User = get_user_model()


class BaseTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        owner = Owner.objects.create(full_name='Владелец')
        cls.hotel = Hotel.objects.create(name='Тест', owner=owner, city='Москва', address='ул. 1')
        cls.rtype = RoomType.objects.create(name='Стандарт')
        cls.room = Room.objects.create(hotel=cls.hotel, number='101', room_type=cls.rtype,
                                       price=1000, capacity=2)
        cls.user = User.objects.create_user('u1', password='pass12345')
        cls.other = User.objects.create_user('u2', password='pass12345')
        cls.staff = User.objects.create_user('st', password='pass12345', is_staff=True)
        cls.admin = User.objects.create_superuser('adm', 'a@a.ru', 'pass12345')
        cls.today = timezone.localdate()

    def make_reservation(self, start, end, user=None, status=Reservation.Status.BOOKED, guests=1):
        return Reservation.objects.create(
            user=user or self.user, room=self.room,
            check_in=self.today + timedelta(days=start),
            check_out=self.today + timedelta(days=end),
            guests=guests, status=status)


class ReservationModelTests(BaseTestCase):
    def test_overlap_is_rejected(self):
        self.make_reservation(1, 4)
        second = Reservation(user=self.other, room=self.room,
                             check_in=self.today + timedelta(days=2),
                             check_out=self.today + timedelta(days=5), guests=1)
        with self.assertRaises(ValidationError):
            second.clean()

    def test_adjacent_dates_are_allowed(self):
        self.make_reservation(1, 4)
        second = Reservation(user=self.other, room=self.room,
                             check_in=self.today + timedelta(days=4),
                             check_out=self.today + timedelta(days=6), guests=1)
        second.clean()  # не должно бросать исключение

    def test_capacity_is_checked(self):
        res = Reservation(user=self.user, room=self.room,
                          check_in=self.today + timedelta(days=1),
                          check_out=self.today + timedelta(days=2), guests=3)
        with self.assertRaises(ValidationError):
            res.clean()

    def test_check_out_must_be_after_check_in(self):
        res = Reservation(user=self.user, room=self.room,
                          check_in=self.today + timedelta(days=3),
                          check_out=self.today + timedelta(days=3), guests=1)
        with self.assertRaises(ValidationError):
            res.clean()


class AuthTests(BaseTestCase):
    def test_registration_creates_and_logs_in_user(self):
        response = self.client.post(reverse('register'), {
            'username': 'newbie', 'first_name': 'Иван', 'last_name': 'Новый',
            'email': 'n@n.ru', 'password1': 'Str0ng!Pass_2026', 'password2': 'Str0ng!Pass_2026',
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(username='newbie').exists())
        self.assertIn('_auth_user_id', self.client.session)


class ReservationViewTests(BaseTestCase):
    def reserve(self, start=1, end=3, guests=1):
        return self.client.post(reverse('room_detail', args=[self.room.pk]), {
            'action': 'reserve',
            'check_in': (self.today + timedelta(days=start)).isoformat(),
            'check_out': (self.today + timedelta(days=end)).isoformat(),
            'guests': guests,
        })

    def test_user_can_reserve_room(self):
        self.client.login(username='u1', password='pass12345')
        self.assertEqual(self.reserve().status_code, 302)
        self.assertEqual(Reservation.objects.filter(user=self.user).count(), 1)

    def test_double_booking_is_rejected(self):
        self.client.login(username='u1', password='pass12345')
        self.reserve()
        self.client.logout()
        self.client.login(username='u2', password='pass12345')
        response = self.reserve()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Reservation.objects.count(), 1)

    def test_anonymous_cannot_reserve(self):
        response = self.reserve()
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Reservation.objects.count(), 0)

    def test_owner_can_edit_booking(self):
        res = self.make_reservation(1, 3)
        self.client.login(username='u1', password='pass12345')
        response = self.client.post(reverse('reservation_edit', args=[res.pk]), {
            'check_in': (self.today + timedelta(days=5)).isoformat(),
            'check_out': (self.today + timedelta(days=7)).isoformat(),
            'guests': 2,
        })
        self.assertEqual(response.status_code, 302)
        res.refresh_from_db()
        self.assertEqual(res.guests, 2)

    def test_other_user_cannot_edit_or_delete(self):
        res = self.make_reservation(1, 3)
        self.client.login(username='u2', password='pass12345')
        self.assertEqual(self.client.get(reverse('reservation_edit', args=[res.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse('reservation_delete', args=[res.pk])).status_code, 404)
        self.assertTrue(Reservation.objects.filter(pk=res.pk).exists())

    def test_owner_can_delete_booked_reservation(self):
        res = self.make_reservation(1, 3)
        self.client.login(username='u1', password='pass12345')
        self.client.post(reverse('reservation_delete', args=[res.pk]))
        self.assertFalse(Reservation.objects.filter(pk=res.pk).exists())

    def test_checked_in_reservation_cannot_be_deleted(self):
        res = self.make_reservation(-1, 2, status=Reservation.Status.CHECKED_IN)
        self.client.login(username='u1', password='pass12345')
        self.client.post(reverse('reservation_delete', args=[res.pk]))
        self.assertTrue(Reservation.objects.filter(pk=res.pk).exists())


class ReviewTests(BaseTestCase):
    def post_review(self, rating):
        return self.client.post(reverse('room_detail', args=[self.room.pk]), {
            'action': 'review',
            'stay_from': (self.today - timedelta(days=5)).isoformat(),
            'stay_to': (self.today - timedelta(days=3)).isoformat(),
            'rating': rating, 'text': 'Хорошо',
        })

    def test_valid_review_saved(self):
        self.client.login(username='u1', password='pass12345')
        self.assertEqual(self.post_review(10).status_code, 302)
        review = Review.objects.get()
        self.assertEqual((review.author, review.rating), (self.user, 10))

    def test_rating_out_of_range_rejected(self):
        self.client.login(username='u1', password='pass12345')
        self.post_review(11)
        self.post_review(0)
        self.assertEqual(Review.objects.count(), 0)

    def test_future_stay_rejected(self):
        self.client.login(username='u1', password='pass12345')
        self.client.post(reverse('room_detail', args=[self.room.pk]), {
            'action': 'review',
            'stay_from': (self.today + timedelta(days=1)).isoformat(),
            'stay_to': (self.today + timedelta(days=3)).isoformat(),
            'rating': 5, 'text': 'Из будущего',
        })
        self.assertEqual(Review.objects.count(), 0)


class GuestsTableTests(BaseTestCase):
    def test_only_last_month_guests_are_listed(self):
        recent = User.objects.create_user('recent', password='x12345678', last_name='Недавний')
        old = User.objects.create_user('old', password='x12345678', last_name='Давний')
        now = timezone.now()
        Reservation.objects.create(
            user=recent, room=self.room, check_in=self.today - timedelta(days=5),
            check_out=self.today - timedelta(days=3), guests=1,
            status=Reservation.Status.CHECKED_OUT,
            checked_in_at=now - timedelta(days=5), checked_out_at=now - timedelta(days=3))
        Reservation.objects.create(
            user=old, room=self.room, check_in=self.today - timedelta(days=70),
            check_out=self.today - timedelta(days=65), guests=1,
            status=Reservation.Status.CHECKED_OUT,
            checked_in_at=now - timedelta(days=70), checked_out_at=now - timedelta(days=65))
        self.client.login(username='u1', password='pass12345')
        response = self.client.get(reverse('guests_table'))
        self.assertContains(response, 'Недавний')
        self.assertNotContains(response, 'Давний')

    def test_requires_login(self):
        self.assertEqual(self.client.get(reverse('guests_table')).status_code, 302)


class StaffAccessTests(BaseTestCase):
    def test_anonymous_redirected(self):
        self.assertEqual(self.client.get(reverse('staff_reservations')).status_code, 302)

    def test_regular_user_forbidden(self):
        self.client.login(username='u1', password='pass12345')
        self.assertEqual(self.client.get(reverse('staff_reservations')).status_code, 403)

    def test_staff_allowed(self):
        self.client.login(username='st', password='pass12345')
        self.assertEqual(self.client.get(reverse('staff_reservations')).status_code, 200)

    def test_admin_link_only_for_staff(self):
        self.client.login(username='u1', password='pass12345')
        self.assertNotContains(self.client.get(reverse('hotel_list')), 'Админ-панель')
        self.client.logout()
        self.client.login(username='st', password='pass12345')
        self.assertContains(self.client.get(reverse('hotel_list')), 'Админ-панель')


class AdminActionTests(BaseTestCase):
    def run_action(self, action, res):
        return self.client.post(reverse('admin:hotels_reservation_changelist'), {
            'action': action, '_selected_action': [res.pk]}, follow=True)

    def test_check_in_then_check_out(self):
        res = self.make_reservation(1, 3)
        self.client.login(username='adm', password='pass12345')
        self.run_action('check_in_guests', res)
        res.refresh_from_db()
        self.assertEqual(res.status, Reservation.Status.CHECKED_IN)
        self.assertIsNotNone(res.checked_in_at)
        self.run_action('check_out_guests', res)
        res.refresh_from_db()
        self.assertEqual(res.status, Reservation.Status.CHECKED_OUT)
        self.assertIsNotNone(res.checked_out_at)


class RoomListTests(BaseTestCase):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        for number in range(102, 110):
            Room.objects.create(hotel=cls.hotel, number=str(number), room_type=cls.rtype,
                                price=1000 + number, capacity=2)

    def test_pagination_splits_rooms(self):
        page1 = self.client.get(reverse('room_list'))
        page2 = self.client.get(reverse('room_list'), {'page': 2})
        self.assertEqual(page1.status_code, 200)
        self.assertContains(page1, '№101')
        self.assertNotContains(page1, '№109')
        self.assertContains(page2, '№109')

    def test_price_filter(self):
        response = self.client.get(reverse('room_list'), {'price_max': 1103})
        self.assertContains(response, '№101')
        self.assertContains(response, '№103')
        self.assertNotContains(response, '№105')

    def test_availability_filter_hides_busy_room(self):
        self.make_reservation(2, 5)
        response = self.client.get(reverse('room_list'), {
            'check_in': (self.today + timedelta(days=3)).isoformat(),
            'check_out': (self.today + timedelta(days=4)).isoformat(),
        })
        self.assertNotContains(response, '№101')
        self.assertContains(response, '№102')