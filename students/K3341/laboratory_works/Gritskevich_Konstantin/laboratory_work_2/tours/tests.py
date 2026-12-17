import datetime
from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from tours.models import Tour, Reservation, Review


class TourAgencyTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username="testclient", password="password123")
        self.staff_user = User.objects.create_user(username="testadmin", password="password123", is_staff=True)

        self.tour = Tour.objects.create(
            title="Тестовый тур во Францию",
            agency="Test Agency",
            country="Франция",
            city="Париж",
            description="Удивительный тур в Париж",
            start_date=datetime.date(datetime.date.today().year + 1, 9, 1),
            end_date=datetime.date(datetime.date.today().year + 1, 9, 10),
            price=100000,
            payment_terms="Предоплата 50%",
            capacity=10,
        )

    def test_tour_list_view(self):
        """Проверка отображения списка туров и фильтрации."""
        response = self.client.get(reverse('tours:tour_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Тестовый тур во Францию")
        self.assertContains(response, "Франция")

    def test_tour_detail_view(self):
        """Проверка детальной страницы тура."""
        response = self.client.get(reverse('tours:tour_detail', kwargs={'pk': self.tour.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Удивительный тур в Париж")
        self.assertContains(response, "Предоплата 50%")

    def test_reservation_creation_and_auto_total_price(self):
        """Проверка резервирования тура и автоматического расчета суммы."""
        self.client.login(username="testclient", password="password123")
        response = self.client.post(
            reverse('tours:create_reservation', kwargs={'pk': self.tour.pk}),
            {
                'seats': 2,
                'customer_phone': '+79991234567',
                'notes': 'Тестовое пожелание',
            }
        )
        self.assertEqual(response.status_code, 302)
        reservation = Reservation.objects.get(user=self.user, tour=self.tour)
        self.assertEqual(reservation.seats, 2)
        self.assertEqual(reservation.total_price, 200000)
        self.assertEqual(reservation.status, Reservation.Status.PENDING)

    def test_user_can_edit_own_reservation(self):
        """Пользователь может редактировать свое бронирование."""
        reservation = Reservation.objects.create(
            tour=self.tour,
            user=self.user,
            seats=1,
            total_price=100000,
            customer_phone='+79991112233'
        )
        self.client.login(username="testclient", password="password123")
        response = self.client.post(
            reverse('tours:update_reservation', kwargs={'pk': reservation.pk}),
            {
                'seats': 3,
                'customer_phone': '+79995556677',
                'notes': 'Изменилось количество человек',
            }
        )
        self.assertEqual(response.status_code, 302)
        reservation.refresh_from_db()
        self.assertEqual(reservation.seats, 3)
        self.assertEqual(reservation.total_price, 300000)

    def test_user_can_delete_own_reservation(self):
        """Пользователь может отменить / удалить свое бронирование."""
        reservation = Reservation.objects.create(
            tour=self.tour,
            user=self.user,
            seats=1,
            total_price=100000,
            customer_phone='+79991112233'
        )
        self.client.login(username="testclient", password="password123")
        response = self.client.post(reverse('tours:delete_reservation', kwargs={'pk': reservation.pk}))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Reservation.objects.filter(pk=reservation.pk).exists())

    def test_add_review(self):
        """Проверка добавления отзыва с рейтингом 1-10 и датами тура."""
        self.client.login(username="testclient", password="password123")
        response = self.client.post(
            reverse('tours:add_review', kwargs={'pk': self.tour.pk}),
            {
                'travel_period': 'Август 2025',
                'rating': 9,
                'text': 'Замечательный сервис и потрясающая экскурсионная программа!',
            }
        )
        self.assertEqual(response.status_code, 302)
        review = Review.objects.get(tour=self.tour, author=self.user)
        self.assertEqual(review.rating, 9)
        self.assertEqual(review.travel_period, self.tour.period)

    def test_sales_by_country_report(self):
        """Проверка формирования таблицы проданных туров по странам."""
        Reservation.objects.create(
            tour=self.tour,
            user=self.user,
            seats=2,
            total_price=200000,
            status=Reservation.Status.CONFIRMED,
            customer_phone='+79991112233'
        )
        self.client.force_login(self.staff_user)
        response = self.client.get(reverse('tours:sales_by_country'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Франция")
        self.assertContains(response, "200\u00a0000")

    def test_admin_client_interface_permissions(self):
        """Проверка разделения прав: обычный пользователь не может зайти в админ-панель бронирований в браузере."""
        self.client.login(username="testclient", password="password123")
        res = self.client.get(reverse('tours:admin_reservations'))
        self.assertEqual(res.status_code, 403)

        # Администратор имеет доступ
        self.client.login(username="testadmin", password="password123")
        res_admin = self.client.get(reverse('tours:admin_reservations'))
        self.assertEqual(res_admin.status_code, 200)

    def test_admin_approve_reservation_in_client(self):
        """Администратор может подтвердить бронирование прямо из клиентского интерфейса."""
        reservation = Reservation.objects.create(
            tour=self.tour,
            user=self.user,
            seats=1,
            total_price=100000,
            status=Reservation.Status.PENDING,
            customer_phone='+79991112233'
        )
        self.client.login(username="testadmin", password="password123")
        response = self.client.post(reverse('tours:admin_approve_reservation', kwargs={'pk': reservation.pk}))
        self.assertEqual(response.status_code, 302)
        reservation.refresh_from_db()
        self.assertEqual(reservation.status, Reservation.Status.CONFIRMED)

    def reserve(self, user=None, seats=1, status=Reservation.Status.PENDING):
        return Reservation.objects.create(tour=self.tour, user=user or self.user,
                                          seats=seats, status=status, customer_phone='+79991234567')

    def test_staff_routes_and_menu(self):
        for path in ('/sales-by-country/', '/staff/reservations/', '/staff/tour/new/'):
            self.assertRedirects(self.client.get(path), '/login/?next=' + path)
        self.assertNotContains(self.client.get('/'), '/sales-by-country/')
        self.client.force_login(self.user)
        self.assertNotContains(self.client.get('/'), '/sales-by-country/')
        for path in ('/sales-by-country/', '/staff/reservations/', '/staff/tour/new/',
                     f'/staff/tour/{self.tour.pk}/edit/', f'/staff/tour/{self.tour.pk}/delete/'):
            self.assertEqual(self.client.post(path).status_code, 403)
        self.client.force_login(self.staff_user)
        self.assertContains(self.client.get('/'), '/sales-by-country/')

    def test_report_only_confirmed_and_no_contacts(self):
        self.reserve(seats=3, status=Reservation.Status.CONFIRMED)
        self.reserve(self.staff_user, seats=2)
        self.client.force_login(self.staff_user)
        response = self.client.get('/sales-by-country/')
        self.assertContains(response, '300\u00a0000')
        self.assertNotContains(response, 'testclient')
        self.assertNotContains(response, '+79991234567')
        self.assertIn('no-store', response['Cache-Control'])

    def test_other_users_booking_is_private(self):
        booking = self.reserve(self.staff_user)
        self.client.force_login(self.user)
        for action in ('edit', 'delete'):
            self.assertEqual(self.client.post(f'/reservation/{booking.pk}/{action}/').status_code, 404)
        for action in ('approve', 'reject'):
            self.assertEqual(self.client.post(f'/staff/reservation/{booking.pk}/{action}/').status_code, 403)
        booking.refresh_from_db()
        self.assertEqual(booking.status, Reservation.Status.PENDING)

    def test_pagination_with_search_and_country(self):
        for i in range(4):
            self.tour.pk = None
            self.tour.title = f'Weekend {i}'
            self.tour.save()
        url = '/?q=weekend&country=Франция&sort=price_asc'
        first = self.client.get(url)
        self.assertContains(first, 'sort=price_asc&amp;page=2')
        self.assertNotContains(first, 'Weekend 3')
        self.assertContains(self.client.get(url + '&page=2'), 'Weekend 3')
        self.assertContains(self.client.get('/?country=Италия'), 'Туры не найдены')

    def test_registration_login_and_logout(self):
        data = dict(username='traveller', password='abcd', password_confirm='abcd')
        self.client.post('/register/', {**data, 'password_confirm': 'bad'})
        self.assertFalse(User.objects.filter(username='traveller').exists())
        self.assertRedirects(self.client.post('/register/', data), '/')
        self.assertContains(self.client.get('/dashboard/'), 'traveller')
        self.assertEqual(self.client.get('/logout/').status_code, 405)
        self.client.post('/logout/')
        self.assertRedirects(self.client.post('/login/?next=//example.org/', data), '/')

    def test_edit_seats_requires_approval_and_respects_capacity(self):
        booking = self.reserve(seats=2, status=Reservation.Status.CONFIRMED)
        self.reserve(self.staff_user, seats=7, status=Reservation.Status.CONFIRMED)
        self.client.force_login(self.user)
        path = f'/reservation/{booking.pk}/edit/'
        self.assertContains(self.client.post(path, dict(seats=4, customer_phone=booking.customer_phone)), 'Доступно мест')
        booking.refresh_from_db()
        self.assertEqual(booking.seats, 2)
        self.client.post(path, dict(seats=3, customer_phone=booking.customer_phone))
        booking.refresh_from_db()
        self.assertEqual(booking.status, Reservation.Status.PENDING)
        self.assertEqual(booking.total_price, 300000)

    def test_no_duplicates_or_oversized_booking(self):
        self.client.force_login(self.user)
        path = f'/tour/{self.tour.pk}/reserve/'
        for seats in (0, 11, 2, 2):
            self.client.post(path, dict(seats=seats, customer_phone='+79991112233'))
        self.assertEqual(Reservation.objects.get().seats, 2)

    def test_django_admin_bulk_and_client_capacity(self):
        first = self.reserve(seats=6)
        second = self.reserve(self.staff_user, seats=6)
        self.staff_user.is_superuser = True
        self.staff_user.save()
        self.client.force_login(self.staff_user)
        path = '/admin/tours/reservation/'
        self.assertEqual(self.client.get(path + f'{first.pk}/change/').status_code, 200)
        self.client.post(path, {'action': 'confirm_reservations', '_selected_action': [first.pk, second.pk]})
        first.refresh_from_db()
        self.assertEqual(first.status, Reservation.Status.CONFIRMED)
        self.client.post(f'/staff/reservation/{second.pk}/approve/')
        second.refresh_from_db()
        self.assertEqual(second.status, Reservation.Status.PENDING)
        self.assertEqual(self.tour.available_seats, 4)

    def test_review_rating_limits(self):
        self.client.force_login(self.user)
        for rating in (0, 11, 1, 10):
            self.client.post(f'/tour/{self.tour.pk}/review/', dict(rating=rating, text='Отзыв'))
        self.assertCountEqual(Review.objects.values_list('rating', flat=True), [1, 10])

    def test_staff_tour_forms(self):
        self.client.force_login(self.staff_user)
        path = f'/staff/tour/{self.tour.pk}/edit/'
        self.assertContains(self.client.get(path), self.tour.start_date.isoformat())
        from django.forms.models import model_to_dict
        fields = model_to_dict(self.tour)
        self.assertContains(self.client.post(path, {**fields, 'price': -1}), 'положительной')
        self.assertContains(self.client.post(path, {**fields, 'start_date': '2099-12-01'}), 'раньше')
        self.assertEqual(self.client.post('/staff/tour/new/', {**fields, 'title': 'Лион'}).status_code, 302)
        tour = Tour.objects.get(title='Лион')
        self.client.post(f'/staff/tour/{tour.pk}/edit/', {**fields, 'title': 'Лион 2'})
        tour.refresh_from_db()
        self.assertEqual(tour.title, 'Лион 2')
        self.client.post(f'/staff/tour/{tour.pk}/delete/')
        self.assertFalse(Tour.objects.filter(pk=tour.pk).exists())

    def test_booking_closed_after_departure(self):
        self.tour.start_date = datetime.date.today() - datetime.timedelta(days=2)
        self.tour.save()
        self.client.force_login(self.user)
        path = f'/tour/{self.tour.pk}/'
        self.assertContains(self.client.get(path), 'Прием заявок завершен')
        self.client.post(path + 'reserve/', dict(seats=1, customer_phone='+79991112233'))
        self.assertFalse(Reservation.objects.exists())

    def test_rejected_booking_can_be_replaced(self):
        booking = self.reserve()
        self.client.force_login(self.staff_user)
        self.client.post(f'/staff/reservation/{booking.pk}/reject/')
        self.client.force_login(self.user)
        path = f'/tour/{self.tour.pk}/'
        self.assertContains(self.client.get(path), 'min="1"')
        self.client.post(path + 'reserve/', dict(seats=2, customer_phone='+79991112233'))
        self.assertEqual(Reservation.objects.get(status=Reservation.Status.PENDING).seats, 2)

    def test_admin_total_is_read_only(self):
        booking = self.reserve()
        self.staff_user.is_superuser = True
        self.staff_user.save()
        self.client.force_login(self.staff_user)
        for endpoint in ('add/', f'{booking.pk}/change/'):
            response = self.client.get('/admin/tours/reservation/' + endpoint)
            self.assertNotContains(response, 'name="total_price"')
            self.assertContains(response, 'field-amount')
