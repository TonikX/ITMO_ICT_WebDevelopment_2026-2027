from datetime import timedelta

from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APITestCase

from . import services
from .models import Book, BookLoan, ReadingHall


class LabFourContractTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.librarian = get_user_model().objects.create(username='lr4-fixture', is_superuser=True)
        cls.hall = ReadingHall.objects.create(hall_number='T1', name='Тестовый зал', capacity=10)
        cls.book = Book.objects.create(title='Учебная книга', authors='Автор Т', publisher='Демо',
                                       year=2024, section='Учёба', cipher='T-B1')
        cls.copy = services.receive_book_copy(book=cls.book, hall=cls.hall, inventory_number='T-C1')
        cls.reader = services.register_reader(
            hall=cls.hall, ticket_number='T-R1', first_name='Читатель', last_name='Учебный',
            passport='DEMO-TEST', birth_date=services.subtract_months(timezone.localdate(), 18 * 12),
            address='Тестовый адрес', phone='000-000', education='secondary',
        )

    def setUp(self):
        self.client.force_authenticate(self.librarian)

    def test_allowed_and_rejected_preflight(self):
        for origin, expected in [('http://localhost:5173', 'http://localhost:5173'), ('https://unrelated.invalid', None)]:
            response = self.client.options('/api/loans/', HTTP_ORIGIN=origin,
                HTTP_ACCESS_CONTROL_REQUEST_METHOD='POST', HTTP_ACCESS_CONTROL_REQUEST_HEADERS='authorization,content-type')
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.get('Access-Control-Allow-Origin'), expected)

    def test_renumber_and_reject_duplicate(self):
        path = f'/api/copies/{self.copy.pk}/renumber/'
        response = self.client.post(path, {'inventory_number': 'T-C2'}, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['inventory_number'], 'T-C2')
        self.copy.refresh_from_db()
        self.assertEqual(self.copy.inventory_number, 'T-C2')
        services.receive_book_copy(book=self.book, hall=self.hall, inventory_number='T-C3')
        denied = self.client.post(path, {'inventory_number': 'T-C3'}, format='json')
        self.assertEqual(denied.status_code, 400)
        self.copy.refresh_from_db()
        self.assertEqual(self.copy.inventory_number, 'T-C2')

    def test_explicit_issue_time(self):
        actual = timezone.now()
        response = self.client.post('/api/loans/',
            {'book_copy': self.copy.pk, 'reader': self.reader.pk, 'issue_time': actual.isoformat()}, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(BookLoan.objects.get(pk=response.data['id']).issued_at, actual)

    def test_reject_future_and_pre_intake_issue_times(self):
        for timestamp in [timezone.now() + timedelta(days=1), timezone.now() - timedelta(days=1)]:
            response = self.client.post('/api/loans/',
                {'book_copy': self.copy.pk, 'reader': self.reader.pk, 'issue_time': timestamp.isoformat()}, format='json')
            self.assertEqual(response.status_code, 400)
            self.assertIn('issue_time', response.data)

    def test_young_readers_lists_only_needed_fields(self):
        response = self.client.get('/api/analytics/young_readers/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 1)
        row = response.data['readers'][0]
        self.assertEqual(row['ticket_number'], 'T-R1')
        self.assertNotIn('passport', row)
        self.assertEqual(self.client.get('/api/analytics/readers_under_20/').data, {'count': 1})


class PasswordSessionTests(APITestCase):
    def test_password_change_revokes_existing_token(self):
        username = 'audit-test-reader'
        old_password = 'Initial8-Study-Test!2026'
        new_password = 'Different9-Study-Audit!2026'
        get_user_model().objects.create_user(username=username, password=old_password)
        login = self.client.post('/api/auth/token/login/', {'username': username, 'password': old_password}, format='json')
        self.assertEqual(login.status_code, 200)
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + login.data['auth_token'])
        self.assertEqual(self.client.get('/api/auth/users/me/').status_code, 200)
        changed = self.client.post('/api/auth/users/set_password/',
            {'current_password': old_password, 'new_password': new_password}, format='json')
        self.assertEqual(changed.status_code, 204)
        self.assertEqual(self.client.get('/api/auth/users/me/').status_code, 401)
        self.client.credentials()
        self.assertEqual(self.client.post('/api/auth/token/login/',
            {'username': username, 'password': new_password}, format='json').status_code, 200)
