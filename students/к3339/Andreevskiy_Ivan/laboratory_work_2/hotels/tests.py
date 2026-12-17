from datetime import date

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Hotel, Room, Booking


class BookingViewsTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user('guest', password='Test-password-395!')
        self.other = get_user_model().objects.create_user('other')
        hotel = Hotel.objects.create(name='Отель', owner='Владелец', address='Адрес', description='Описание')
        self.room = Room.objects.create(hotel=hotel, room_type='Стандарт', price=1000, capacity=2, amenities='Wi-Fi')
        self.booking = Booking.objects.create(user=self.user, room=self.room, check_in=date(2027, 1, 10), check_out=date(2027, 1, 15))
        self.client.force_login(self.user)

    def test_create_and_list_own_bookings(self):
        response = self.client.post(reverse('book_room', args=[self.room.pk]), {'check_in': '2027-01-15', 'check_out': '2027-01-20'})
        self.assertRedirects(response, reverse('my_bookings'))
        self.assertEqual(Booking.objects.filter(user=self.user).count(), 2)
        self.assertContains(self.client.get(reverse('my_bookings')), 'Отель', count=2)

    def test_overlap_and_invalid_dates_rejected(self):
        for start, end in [('2027-01-12', '2027-01-16'), ('2027-01-20', '2027-01-19')]:
            response = self.client.post(reverse('book_room', args=[self.room.pk]), {'check_in': start, 'check_out': end})
            self.assertEqual(response.status_code, 200)
            self.assertContains(response, 'errorlist')
        self.assertEqual(Booking.objects.count(), 1)

    def test_update_excludes_itself_and_rejects_other_bookings(self):
        url = reverse('edit_booking', args=[self.booking.pk])
        response = self.client.post(url, {'check_in': '2027-01-11', 'check_out': '2027-01-16'})
        self.assertRedirects(response, reverse('my_bookings'))
        Booking.objects.create(user=self.other, room=self.room, check_in=date(2027, 1, 17), check_out=date(2027, 1, 20))
        response = self.client.post(url, {'check_in': '2027-01-11', 'check_out': '2027-01-19'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'errorlist')
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.check_out, date(2027, 1, 16))

    def test_cannot_read_edit_or_delete_others_booking(self):
        foreign = Booking.objects.create(user=self.other, room=self.room, check_in=date(2027, 2, 1), check_out=date(2027, 2, 5))
        response = self.client.get(reverse('my_bookings'))
        self.assertNotContains(response, reverse('edit_booking', args=[foreign.pk]))
        for name in ['edit_booking', 'cancel_booking']:
            self.assertEqual(self.client.post(reverse(name, args=[foreign.pk]), {'check_in': '2027-02-02', 'check_out': '2027-02-06'}).status_code, 404)
        self.assertTrue(Booking.objects.filter(pk=foreign.pk).exists())

    def test_delete_uses_post_and_anonymous_uses_login_page(self):
        url = reverse('cancel_booking', args=[self.booking.pk])
        self.assertEqual(self.client.get(url).status_code, 200)
        self.assertTrue(Booking.objects.filter(pk=self.booking.pk).exists())
        self.assertRedirects(self.client.post(url), reverse('my_bookings'))
        self.assertFalse(Booking.objects.filter(pk=self.booking.pk).exists())
        self.client.logout()
        for url in [reverse('my_bookings'), reverse('book_room', args=[self.room.pk])]:
            self.assertRedirects(self.client.get(url), reverse('login') + '?next=' + url)


from datetime import timedelta
from unittest.mock import patch
from django.contrib.auth.models import Permission
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.template.loader import get_template
from django.test import Client
from django.utils import timezone
from .models import Review
from .services import report_period, transition_stay


class LabRequirementsTests(TestCase):
    def setUp(self):
        self.staff = get_user_model().objects.create_superuser('staff', 'staff@example.test', 'Strong-password-452!')
        self.guest = get_user_model().objects.create_user('guest', password='Strong-password-452!')
        self.hotel = Hotel.objects.create(name='Гостиница & А', owner='Владелец', address='Невский', description='Описание')
        self.room = Room.objects.create(hotel=self.hotel, room_type='Стандарт', price=1000, capacity=2, amenities='Wi-Fi')
        self.today = timezone.localdate()
        self.booking = Booking.objects.create(user=self.guest, room=self.room, check_in=self.today, check_out=self.today + timedelta(days=3))

    def test_jinja_is_actual_client_engine_and_admin_still_works(self):
        self.assertEqual(get_template('hotels/hotel_list.html').backend.name, 'jinja2')
        self.assertContains(self.client.get('/'), 'Гостиница &amp; А')
        self.client.force_login(self.staff)
        for path in ['/admin/', '/admin/hotels/booking/', f'/admin/hotels/booking/{self.booking.pk}/change/', '/staff/bookings/', '/guest-report/']:
            self.assertEqual(self.client.get(path).status_code, 200, path)

    def test_registration_login_and_post_logout(self):
        self.assertEqual(self.client.post(reverse('register'), dict(username='new_guest', email='new@example.test', password1='Unique-password-543!', password2='Unique-password-543!')).status_code, 302)
        self.assertTrue(get_user_model().objects.get(username='new_guest').check_password('Unique-password-543!'))
        self.assertIn('_auth_user_id', self.client.session)
        self.assertEqual(self.client.get(reverse('logout')).status_code, 405)
        self.client.post(reverse('logout'))
        self.assertNotIn('_auth_user_id', self.client.session)
        self.assertEqual(self.client.post(reverse('login'), {'username': 'new_guest', 'password': 'Unique-password-543!'}).status_code, 302)

    def test_reviews_validate_dates_rating_and_escape_text(self):
        self.client.force_login(self.guest)
        data = dict(stay_start='2026-01-01', stay_end='2026-01-05', comment='<script>alert(1)</script>', rating=8)
        self.assertEqual(self.client.post(reverse('add_review', args=[self.room.pk]), data).status_code, 302)
        review = Review.objects.get()
        self.assertEqual(review.user, self.guest)
        self.assertEqual(review.room, self.room)
        self.assertContains(self.client.get('/'), '&lt;script&gt;')
        for invalid in [dict(rating=0), dict(rating=11), dict(stay_end='2025-01-01')]:
            self.assertContains(self.client.post(reverse('add_review', args=[self.room.pk]), dict(data, **invalid)), 'errorlist')
        self.assertEqual(Review.objects.count(), 1)

    def test_filters_pagination_and_encoded_search(self):
        for i in range(6):
            hotel = Hotel.objects.create(name=f'Гостиница & {i}', owner='Владелец', address='Невский', description='Описание')
            Room.objects.create(hotel=hotel, room_type='Люкс', price=5000, capacity=4, amenities='Wi-Fi')
        response = self.client.get('/', {'search': 'Гостиница &', 'capacity': '2', 'max_price': '6000'})
        self.assertContains(response, 'Страница 1 из 2')
        self.assertContains(response, '%26')
        response = self.client.get('/', {'max_price': '1000'})
        self.assertContains(response, 'Гостиница &amp; А')
        self.assertNotContains(response, 'Гостиница &amp; 0')
        response = self.client.get('/', {'capacity': '4', 'max_price': '1000'})
        self.assertContains(response, 'Отели не найдены')
        for data in [{'capacity': 'bad'}, {'max_price': 'NaN'}, {'max_price': '-1'}, {'page': 'bad'}]:
            self.assertEqual(self.client.get('/', data).status_code, 200)

    def test_admin_check_in_and_check_out_actions(self):
        self.client.force_login(self.staff)
        url = reverse('admin:hotels_booking_changelist')
        for action, expected in [('check_in_guests', Booking.Status.CHECKED_IN), ('check_out_guests', Booking.Status.CHECKED_OUT)]:
            response = self.client.post(url, {'action': action, '_selected_action': [str(self.booking.pk)], 'index': '0'})
            self.assertEqual(response.status_code, 302)
            self.booking.refresh_from_db()
            self.assertEqual(self.booking.status, expected)
        self.assertIsNotNone(self.booking.checked_in_at)
        self.assertGreaterEqual(self.booking.checked_out_at, self.booking.checked_in_at)

    def test_staff_client_actions_and_user_boundaries(self):
        url = reverse('change_stay', args=[self.booking.pk])
        self.client.force_login(self.guest)
        self.assertEqual(self.client.post(url, {'action': 'check_in'}).status_code, 302)
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.status, Booking.Status.RESERVED)
        self.assertNotContains(self.client.get('/'), reverse('staff_bookings'))
        self.client.force_login(self.staff)
        self.assertContains(self.client.get('/'), reverse('staff_bookings'))
        self.assertEqual(self.client.get(url).status_code, 405)
        self.assertEqual(self.client.post(url, {'action': 'check_in'}).status_code, 302)
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.status, Booking.Status.CHECKED_IN)
        self.client.force_login(self.guest)
        for name in ['edit_booking', 'cancel_booking']:
            self.assertEqual(self.client.post(reverse(name, args=[self.booking.pk]), {}).status_code, 404)
        self.assertTrue(Booking.objects.filter(pk=self.booking.pk).exists())

    def test_staff_needs_change_permission_for_actions(self):
        employee = get_user_model().objects.create_user('employee', is_staff=True)
        self.client.force_login(employee)
        url = reverse('change_stay', args=[self.booking.pk])
        self.assertEqual(self.client.post(url, {'action': 'check_in'}).status_code, 403)
        employee.user_permissions.add(Permission.objects.get(codename='change_booking', content_type__app_label='hotels'))
        self.assertEqual(self.client.post(url, {'action': 'check_in'}).status_code, 302)
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.status, Booking.Status.CHECKED_IN)

    def test_invalid_transitions_and_occupied_room(self):
        with self.assertRaises(ValidationError): transition_stay(self.booking.pk, 'check_out')
        with self.assertRaises(ValidationError): transition_stay(self.booking.pk, 'invalid')
        transition_stay(self.booking.pk, 'check_in')
        with self.assertRaises(ValidationError): transition_stay(self.booking.pk, 'check_in')
        other = Booking.objects.create(user=self.guest, room=self.room, check_in=self.today, check_out=self.today + timedelta(days=2))
        with self.assertRaises(ValidationError): transition_stay(other.pk, 'check_in')
        transition_stay(self.booking.pk, 'check_out')
        with self.assertRaises(ValidationError): transition_stay(self.booking.pk, 'check_out')
        future = Booking.objects.create(user=self.guest, room=self.room, check_in=self.today + timedelta(days=10), check_out=self.today + timedelta(days=12))
        with self.assertRaises(ValidationError): transition_stay(future.pk, 'check_in')

    def test_report_contains_stays_crossing_month_boundary_and_excludes_reservations(self):
        now = timezone.now()
        start, _ = report_period(now)
        self.booking.status = Booking.Status.CHECKED_IN
        self.booking.checked_in_at = start - timedelta(days=10)
        self.booking.save()
        expired = Booking.objects.create(user=self.guest, room=self.room, check_in=self.today - timedelta(days=90), check_out=self.today - timedelta(days=60), status=Booking.Status.CHECKED_OUT, checked_in_at=start-timedelta(days=60), checked_out_at=start-timedelta(days=1))
        ended = Booking.objects.create(user=self.guest, room=self.room, check_in=self.today-timedelta(days=10), check_out=self.today-timedelta(days=2), status=Booking.Status.CHECKED_OUT, checked_in_at=start-timedelta(days=5), checked_out_at=now-timedelta(days=2))
        self.client.force_login(self.staff)
        response = self.client.get(reverse('guest_report'))
        self.assertContains(response, 'Проживает')
        # Inspect actual query rendered by the report independently of template-engine test hooks.
        from django.test import RequestFactory
        from .views import guest_report
        request = RequestFactory().get('/guest-report/')
        request.user = self.staff
        with patch('hotels.views.render') as render:
            guest_report(request)
        rows = list(render.call_args.args[2]['bookings'])
        self.assertIn(self.booking, rows)
        self.assertIn(ended, rows)
        self.assertNotIn(expired, rows)
        reserved = Booking.objects.create(user=self.guest, room=self.room, check_in=self.today+timedelta(days=5), check_out=self.today+timedelta(days=6))
        self.assertNotIn(reserved, rows)
        self.assertContains(self.client.get(reverse('guest_report'), {'hotel':'bad'}), 'постояльцев нет')
        self.assertContains(self.client.get(reverse('guest_report'), {'hotel':'99999'}), 'постояльцев нет')

    def test_calendar_month_boundary(self):
        now = timezone.make_aware(__import__('datetime').datetime(2026, 3, 31, 12))
        start, end = report_period(now)
        self.assertEqual(timezone.localtime(start).date(), date(2026, 2, 28))
        self.assertEqual(end, now)

    def test_database_enforces_rating_dates_and_state(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            Review.objects.create(user=self.guest, room=self.room, stay_start=self.today, stay_end=self.today+timedelta(days=1), rating=11, comment='bad')
        with self.assertRaises(IntegrityError), transaction.atomic():
            Booking.objects.create(user=self.guest, room=self.room, check_in=self.today, check_out=self.today)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Booking.objects.filter(pk=self.booking.pk).update(status=Booking.Status.CHECKED_IN)

    def test_csrf_required_for_mutations(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.staff)
        self.assertEqual(client.post(reverse('change_stay', args=[self.booking.pk]), {'action':'check_in'}).status_code, 403)
        response = client.get(reverse('staff_bookings'))
        self.assertContains(response, 'csrfmiddlewaretoken')
        token = client.cookies['csrftoken'].value
        self.assertEqual(client.post(reverse('change_stay', args=[self.booking.pk]), {'action':'check_in', 'csrfmiddlewaretoken':token}).status_code, 302)
