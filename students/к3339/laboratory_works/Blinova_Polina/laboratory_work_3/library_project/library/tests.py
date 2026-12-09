
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.db import IntegrityError, transaction
from django.utils import timezone

from rest_framework.test import APITestCase
from rest_framework.authtoken.models import Token

from .models import (
    ReadingHall,
    Reader,
    Book,
    BookCopy,
    BookLoan,
    BookCopyEvent,
    ReaderEvent,
)

from . import services


User = get_user_model()


class LibraryAPITests(APITestCase):

    @classmethod
    def setUpTestData(cls):

        cls.group = Group.objects.get(
            name='Librarians'
        )

        cls.librarian = User.objects.create_user(
            username='test_librarian',
            password='TestPassword2026!'
        )

        cls.librarian.groups.add(cls.group)

        cls.ordinary_user = User.objects.create_user(
            username='test_ordinary',
            password='TestPassword2026!'
        )

        cls.admin = User.objects.create_superuser(
            username='test_admin',
            password='TestPassword2026!'
        )

        cls.hall1 = ReadingHall.objects.create(
            hall_number='101',
            name='Основной зал',
            capacity=50
        )

        cls.hall2 = ReadingHall.objects.create(
            hall_number='102',
            name='Научный зал',
            capacity=30
        )

        cls.book = Book.objects.create(
            title='Тестовая книга',
            authors='Тестовый автор',
            publisher='Тестовое издательство',
            year=2020,
            section='Наука',
            cipher='TEST-001'
        )

        cls.reader = services.register_reader(
            hall=cls.hall1,
            ticket_number='TEST-R001',
            last_name='Иванов',
            first_name='Иван',
            middle_name='Иванович',
            passport='TEST-P001',
            birth_date=services.subtract_months(
                timezone.localdate(), 216
            ),
            address='Тестовый адрес',
            phone='+70000000001',
            education='secondary',
            academic_degree=''
        )

        cls.copy = services.receive_book_copy(
            book=cls.book,
            hall=cls.hall1,
            inventory_number='TEST-INV-001'
        )

    def setUp(self):

        self.client.force_authenticate(
            user=self.librarian
        )

    # ==========================================
    # Вспомогательные методы
    # ==========================================

    def issue_copy(self):

        response = self.client.post(
            '/api/loans/',
            {
                'book_copy': self.copy.pk,
                'reader': self.reader.pk
            },
            format='json'
        )

        self.assertEqual(
            response.status_code,
            201,
            response.data
        )

        return response.data['id']

    # ==========================================
    # 1. Безопасность
    # ==========================================

    def test_anonymous_access_denied(self):

        self.client.force_authenticate(user=None)

        paths = [
            '/api/halls/',
            '/api/readers/',
            '/api/books/',
            '/api/copies/',
            '/api/loans/',
            '/api/analytics/education_stats/',
            '/api/analytics/monthly_report/',
        ]

        for path in paths:
            with self.subTest(path=path):

                response = self.client.get(path)

                self.assertEqual(
                    response.status_code, 401
                )

    def test_ordinary_user_access_denied(self):

        self.client.force_authenticate(
            user=self.ordinary_user
        )

        response = self.client.get('/api/readers/')

        self.assertEqual(response.status_code, 403)

    def test_librarian_access(self):

        response = self.client.get('/api/readers/')

        self.assertEqual(response.status_code, 200)

    def test_admin_access(self):

        self.client.force_authenticate(
            user=self.admin
        )

        response = self.client.get('/api/readers/')

        self.assertEqual(response.status_code, 200)

    def test_real_token_authentication(self):

        self.client.force_authenticate(user=None)

        token, _ = Token.objects.get_or_create(
            user=self.librarian
        )

        self.client.credentials(
            HTTP_AUTHORIZATION=f'Token {token.key}'
        )

        response = self.client.get('/api/readers/')

        self.assertEqual(response.status_code, 200)

    # ==========================================
    # 2. Читальные залы
    # ==========================================

    def test_create_hall(self):

        response = self.client.post(
            '/api/halls/',
            {
                'hall_number': '103',
                'name': 'Новый зал',
                'capacity': 40
            },
            format='json'
        )

        self.assertEqual(response.status_code, 201)

    def test_invalid_hall_capacity(self):

        response = self.client.post(
            '/api/halls/',
            {
                'hall_number': '104',
                'name': 'Некорректный зал',
                'capacity': 0
            },
            format='json'
        )

        self.assertEqual(response.status_code, 400)

    def test_update_hall(self):

        response = self.client.patch(
            f'/api/halls/{self.hall1.pk}/',
            {'capacity': 60},
            format='json'
        )

        self.assertEqual(response.status_code, 200)

        self.hall1.refresh_from_db()

        self.assertEqual(self.hall1.capacity, 60)

    def test_hall_deletion_denied(self):

        response = self.client.delete(
            f'/api/halls/{self.hall1.pk}/'
        )

        self.assertEqual(response.status_code, 405)

    # ==========================================
    # 3. Книги
    # ==========================================

    def test_create_book(self):

        response = self.client.post(
            '/api/books/',
            {
                'title': 'Новая книга',
                'authors': 'Новый автор',
                'publisher': 'Издательство',
                'year': 2025,
                'section': 'История',
                'cipher': 'TEST-002'
            },
            format='json'
        )

        self.assertEqual(response.status_code, 201)

    def test_reclassify_book(self):

        response = self.client.patch(
            f'/api/books/{self.book.pk}/',
            {
                'cipher': 'NEW-CIPHER',
                'section': 'Информатика'
            },
            format='json'
        )

        self.assertEqual(response.status_code, 200)

        self.book.refresh_from_db()

        self.assertEqual(
            self.book.cipher, 'NEW-CIPHER'
        )

        self.assertEqual(
            self.book.section, 'Информатика'
        )

        self.assertTrue(
            BookCopy.objects.filter(
                pk=self.copy.pk,
                book=self.book
            ).exists()
        )

    def test_book_deletion_denied(self):

        response = self.client.delete(
            f'/api/books/{self.book.pk}/'
        )

        self.assertEqual(response.status_code, 405)

    # ==========================================
    # 4. Экземпляры
    # ==========================================

    def test_receive_copy(self):

        response = self.client.post(
            '/api/copies/',
            {
                'book': self.book.pk,
                'hall': self.hall1.pk,
                'inventory_number': 'TEST-INV-002'
            },
            format='json'
        )

        self.assertEqual(
            response.status_code, 201, response.data
        )

        copy = BookCopy.objects.get(
            pk=response.data['id']
        )

        self.assertIsNotNone(copy.received_at)

        self.assertTrue(
            copy.events.filter(
                event_type='received',
                to_hall=self.hall1
            ).exists()
        )

    def test_duplicate_inventory_number(self):

        response = self.client.post(
            '/api/copies/',
            {
                'book': self.book.pk,
                'hall': self.hall1.pk,
                'inventory_number':
                    self.copy.inventory_number
            },
            format='json'
        )

        self.assertEqual(response.status_code, 400)

    def test_transfer_copy(self):

        response = self.client.post(
            f'/api/copies/{self.copy.pk}/transfer/',
            {'hall': self.hall2.pk},
            format='json'
        )

        self.assertEqual(response.status_code, 200)

        self.copy.refresh_from_db()

        self.assertEqual(
            self.copy.hall_id, self.hall2.pk
        )

        self.assertTrue(
            self.copy.events.filter(
                event_type='transferred',
                from_hall=self.hall1,
                to_hall=self.hall2
            ).exists()
        )

    def test_transfer_issued_copy_denied(self):

        self.issue_copy()

        response = self.client.post(
            f'/api/copies/{self.copy.pk}/transfer/',
            {'hall': self.hall2.pk},
            format='json'
        )

        self.assertEqual(response.status_code, 400)

        self.copy.refresh_from_db()

        self.assertEqual(
            self.copy.hall_id, self.hall1.pk
        )

        self.assertFalse(
            self.copy.events.filter(
                event_type='transferred'
            ).exists()
        )

    def test_write_off_copy(self):

        response = self.client.post(
            f'/api/copies/{self.copy.pk}/write_off/',
            {'reason': 'Износ'},
            format='json'
        )

        self.assertEqual(response.status_code, 200)

        self.copy.refresh_from_db()

        self.assertIsNotNone(
            self.copy.written_off_at
        )

        self.assertEqual(
            self.copy.write_off_reason, 'Износ'
        )

        self.assertTrue(
            self.copy.events.filter(
                event_type='written_off',
                from_hall=self.hall1
            ).exists()
        )

    def test_write_off_issued_copy_denied(self):

        self.issue_copy()

        response = self.client.post(
            f'/api/copies/{self.copy.pk}/write_off/',
            {'reason': 'Износ'},
            format='json'
        )

        self.assertEqual(response.status_code, 400)

        self.copy.refresh_from_db()

        self.assertIsNone(self.copy.written_off_at)

    def test_copy_history(self):

        response = self.client.get(
            f'/api/copies/{self.copy.pk}/history/'
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(len(response.data), 1)

        self.assertEqual(
            response.data[0]['event_type'],
            'received'
        )

    # ==========================================
    # 5. Читатели
    # ==========================================

    def test_register_reader(self):

        response = self.client.post(
            '/api/readers/',
            {
                'hall': self.hall2.pk,
                'ticket_number': 'TEST-R002',
                'last_name': 'Петров',
                'first_name': 'Пётр',
                'middle_name': '',
                'passport': 'TEST-P002',
                'birth_date': '2000-01-01',
                'address': 'Тестовый адрес',
                'phone': '+70000000002',
                'education': 'higher',
                'academic_degree': ''
            },
            format='json'
        )

        self.assertEqual(
            response.status_code, 201, response.data
        )

        reader = Reader.objects.get(
            pk=response.data['id']
        )

        self.assertTrue(reader.is_active)

        self.assertTrue(
            reader.events.filter(
                event_type='registered',
                to_hall=self.hall2
            ).exists()
        )

    def test_transfer_reader(self):

        response = self.client.post(
            f'/api/readers/{self.reader.pk}/transfer/',
            {'hall': self.hall2.pk},
            format='json'
        )

        self.assertEqual(response.status_code, 200)

        self.reader.refresh_from_db()

        self.assertEqual(
            self.reader.hall_id, self.hall2.pk
        )

        self.assertTrue(
            self.reader.events.filter(
                event_type='transferred',
                from_hall=self.hall1,
                to_hall=self.hall2
            ).exists()
        )

    def test_reregister_reader(self):

        response = self.client.post(
            f'/api/readers/{self.reader.pk}/reregister/',
            {'ticket_number': 'NEW-TICKET'},
            format='json'
        )

        self.assertEqual(response.status_code, 200)

        self.reader.refresh_from_db()

        self.assertEqual(
            self.reader.ticket_number,
            'NEW-TICKET'
        )

        self.assertEqual(
            self.reader.re_registered_at,
            timezone.localdate()
        )

        self.assertTrue(
            self.reader.events.filter(
                event_type='reregistered'
            ).exists()
        )

    def test_deactivate_reader(self):

        response = self.client.post(
            f'/api/readers/{self.reader.pk}/deactivate/'
        )

        self.assertEqual(response.status_code, 200)

        self.reader.refresh_from_db()

        self.assertFalse(self.reader.is_active)

        self.assertIsNotNone(
            self.reader.deactivated_at
        )

        self.assertTrue(
            self.reader.events.filter(
                event_type='deactivated'
            ).exists()
        )

    def test_reactivate_reader(self):

        original_date = self.reader.registered_at

        services.deactivate_reader(
            reader_id=self.reader.pk
        )

        response = self.client.post(
            f'/api/readers/{self.reader.pk}/reactivate/',
            {
                'hall': self.hall2.pk,
                'ticket_number': 'REACTIVATED'
            },
            format='json'
        )

        self.assertEqual(response.status_code, 200)

        self.reader.refresh_from_db()

        self.assertTrue(self.reader.is_active)

        self.assertIsNone(
            self.reader.deactivated_at
        )

        self.assertEqual(
            self.reader.registered_at,
            original_date
        )

        self.assertEqual(
            self.reader.hall_id, self.hall2.pk
        )

        self.assertEqual(
            self.reader.ticket_number,
            'REACTIVATED'
        )

        self.assertEqual(
            self.reader.events.filter(
                event_type='registered'
            ).count(),
            2
        )

    def test_reactivate_active_reader_denied(self):

        response = self.client.post(
            f'/api/readers/{self.reader.pk}/reactivate/',
            {},
            format='json'
        )

        self.assertEqual(response.status_code, 400)

    def test_deactivate_old_readers(self):

        old_date = services.subtract_months(
            timezone.localdate(), 13
        )

        Reader.objects.filter(
            pk=self.reader.pk
        ).update(
            registered_at=old_date,
            re_registered_at=None
        )

        response = self.client.post(
            '/api/readers/deactivate_old/'
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.data['deactivated_count'], 1
        )

        self.reader.refresh_from_db()

        self.assertFalse(self.reader.is_active)

    def test_reader_history(self):

        response = self.client.get(
            f'/api/readers/{self.reader.pk}/history/'
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.data[0]['event_type'],
            'registered'
        )

    def test_direct_reader_transfer_denied(self):

        response = self.client.patch(
            f'/api/readers/{self.reader.pk}/',
            {'hall': self.hall2.pk},
            format='json'
        )

        self.assertEqual(response.status_code, 400)

    # ==========================================
    # 6. Выдачи
    # ==========================================

    def test_issue_copy(self):

        loan_id = self.issue_copy()

        loan = BookLoan.objects.get(pk=loan_id)

        self.assertEqual(
            loan.book_copy_id, self.copy.pk
        )

        self.assertEqual(
            loan.reader_id, self.reader.pk
        )

        self.assertIsNone(loan.closed_at)

    def test_duplicate_active_loan_denied(self):

        self.issue_copy()

        response = self.client.post(
            '/api/loans/',
            {
                'book_copy': self.copy.pk,
                'reader': self.reader.pk
            },
            format='json'
        )

        self.assertEqual(response.status_code, 400)

        self.assertEqual(
            BookLoan.objects.filter(
                book_copy=self.copy,
                closed_at__isnull=True
            ).count(),
            1
        )

    def test_issue_to_another_hall(self):

        services.transfer_reader(
            reader_id=self.reader.pk,
            new_hall=self.hall2
        )

        loan_id = self.issue_copy()

        loan = BookLoan.objects.get(pk=loan_id)

        self.assertEqual(
            loan.hall_id, self.hall1.pk
        )

        self.reader.refresh_from_db()

        self.assertEqual(
            self.reader.hall_id, self.hall2.pk
        )

    def test_issue_written_off_copy_denied(self):

        services.write_off_book_copy(
            copy_id=self.copy.pk,
            reason='Износ'
        )

        response = self.client.post(
            '/api/loans/',
            {
                'book_copy': self.copy.pk,
                'reader': self.reader.pk
            },
            format='json'
        )

        self.assertEqual(response.status_code, 400)

    def test_issue_to_inactive_reader_denied(self):

        services.deactivate_reader(
            reader_id=self.reader.pk
        )

        response = self.client.post(
            '/api/loans/',
            {
                'book_copy': self.copy.pk,
                'reader': self.reader.pk
            },
            format='json'
        )

        self.assertEqual(response.status_code, 400)

    def test_return_copy(self):

        loan_id = self.issue_copy()

        response = self.client.post(
            f'/api/loans/{loan_id}/return/'
        )

        self.assertEqual(response.status_code, 200)

        loan = BookLoan.objects.get(pk=loan_id)

        self.assertIsNotNone(loan.returned_at)

        self.assertEqual(
            loan.closed_at, loan.returned_at
        )

        self.assertEqual(
            loan.close_reason, 'returned'
        )

    def test_double_return_denied(self):

        loan_id = self.issue_copy()

        self.client.post(
            f'/api/loans/{loan_id}/return/'
        )

        response = self.client.post(
            f'/api/loans/{loan_id}/return/'
        )

        self.assertEqual(response.status_code, 400)

    def test_issue_again_after_return(self):

        first_loan = self.issue_copy()

        response = self.client.post(
            f'/api/loans/{first_loan}/return/'
        )

        self.assertEqual(response.status_code, 200)

        second_loan = self.issue_copy()

        self.assertNotEqual(
            first_loan, second_loan
        )

    def test_return_by_inactive_reader(self):

        loan_id = self.issue_copy()

        services.deactivate_reader(
            reader_id=self.reader.pk
        )

        response = self.client.post(
            f'/api/loans/{loan_id}/return/'
        )

        self.assertEqual(response.status_code, 200)

    def test_lost_copy(self):

        loan_id = self.issue_copy()

        response = self.client.post(
            f'/api/loans/{loan_id}/lost/'
        )

        self.assertEqual(response.status_code, 200)

        loan = BookLoan.objects.get(pk=loan_id)

        self.copy.refresh_from_db()

        self.assertEqual(loan.close_reason, 'lost')

        self.assertIsNotNone(loan.closed_at)

        self.assertIsNone(loan.returned_at)

        self.assertIsNotNone(
            self.copy.written_off_at
        )

        self.assertTrue(
            self.copy.events.filter(
                event_type='written_off'
            ).exists()
        )

    # ==========================================
    # 7. Аналитика
    # ==========================================

    def test_reader_books(self):

        self.issue_copy()

        response = self.client.get(
            f'/api/readers/{self.reader.pk}/books/'
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(len(response.data), 1)

        self.assertEqual(
            response.data[0]['book_copy'],
            self.copy.pk
        )

    def test_overdue_loans(self):

        loan_id = self.issue_copy()

        BookLoan.objects.filter(
            pk=loan_id
        ).update(
            issued_at=services.subtract_months(
                timezone.now(), 2
            )
        )

        response = self.client.get(
            '/api/analytics/overdue_loans/'
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(len(response.data), 1)

        self.assertEqual(
            response.data[0]['id'], loan_id
        )

    def test_recent_loan_not_overdue(self):

        self.issue_copy()

        response = self.client.get(
            '/api/analytics/overdue_loans/'
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(len(response.data), 0)

    def test_rare_books(self):

        loan_id = self.issue_copy()

        response = self.client.get(
            '/api/analytics/rare_books_readers/'
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(len(response.data), 1)

        self.assertEqual(
            response.data[0]['id'], loan_id
        )

    def test_book_with_three_copies_not_rare(self):

        self.issue_copy()

        for number in [2, 3]:

            services.receive_book_copy(
                book=self.book,
                hall=self.hall2,
                inventory_number=f'TEST-INV-00{number}'
            )

        response = self.client.get(
            '/api/analytics/rare_books_readers/'
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(len(response.data), 0)

    def test_readers_under_20(self):

        response = self.client.get(
            '/api/analytics/readers_under_20/'
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(response.data['count'], 1)

    def test_education_stats(self):

        response = self.client.get(
            '/api/analytics/education_stats/'
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.data['total_readers'], 1
        )

        education = {
            item['education']: item
            for item in response.data['education']
        }

        self.assertEqual(
            education['secondary']['percentage'],
            100.0
        )

        self.assertEqual(
            response.data['academic_degree']['count'],
            0
        )

    def test_academic_degree_independent(self):

        Reader.objects.filter(
            pk=self.reader.pk
        ).update(
            education='higher',
            academic_degree='к.т.н.'
        )

        response = self.client.get(
            '/api/analytics/education_stats/'
        )

        self.assertEqual(response.status_code, 200)

        education = {
            item['education']: item
            for item in response.data['education']
        }

        self.assertEqual(
            education['higher']['percentage'],
            100.0
        )

        self.assertEqual(
            response.data['academic_degree']['percentage'],
            100.0
        )

    # ==========================================
    # 8. Ежемесячный отчёт
    # ==========================================

    def test_monthly_report(self):

        today = timezone.localdate()

        response = self.client.get(
            '/api/analytics/monthly_report/',
            {
                'year': today.year,
                'month': today.month
            }
        )

        self.assertEqual(
            response.status_code, 200, response.data
        )

        last_day = response.data[
            'daily_statistics'
        ][-1]

        self.assertTrue(
            last_day['data_available']
        )

        self.assertEqual(
            last_day['total']['books_count'], 1
        )

        self.assertEqual(
            last_day['total']['readers_count'], 1
        )

        self.assertEqual(
            response.data['new_readers']['total'], 1
        )

    def test_report_reads_one_database_snapshot(self):
        from .views import build_monthly_report

        today = timezone.localdate()
        with self.assertNumQueries(1):
            report = build_monthly_report(today.year, today.month)
        last_day = report['daily_statistics'][-1]
        self.assertEqual(last_day['total']['readers_count'], 1)
        self.assertEqual(report['new_readers']['total'], 1)
        self.assertEqual(
            sum(hall['readers_count'] for hall in last_day['halls']),
            last_day['total']['readers_count']
        )

    def test_report_registration_stays_in_original_hall(self):
        from .views import build_monthly_report

        services.transfer_reader(reader_id=self.reader.pk, new_hall=self.hall2)
        today = timezone.localdate()
        report = build_monthly_report(today.year, today.month)
        registrations = {
            hall['hall_id']: hall['registered_count']
            for hall in report['new_readers']['halls']
        }
        self.assertEqual(registrations[self.hall1.pk], 1)
        self.assertEqual(registrations[self.hall2.pk], 0)
        current = {
            hall['hall_id']: hall['readers_count']
            for hall in report['daily_statistics'][-1]['halls']
        }
        self.assertEqual(current[self.hall1.pk], 0)
        self.assertEqual(current[self.hall2.pk], 1)

    def test_report_after_transfers(self):

        services.transfer_book_copy(
            copy_id=self.copy.pk,
            new_hall=self.hall2
        )

        services.transfer_reader(
            reader_id=self.reader.pk,
            new_hall=self.hall2
        )

        response = self.client.get(
            '/api/analytics/monthly_report/'
        )

        self.assertEqual(response.status_code, 200)

        last_day = response.data[
            'daily_statistics'
        ][-1]

        halls = {
            hall['hall_id']: hall
            for hall in last_day['halls']
        }

        self.assertEqual(
            halls[self.hall1.pk]['books_count'], 0
        )

        self.assertEqual(
            halls[self.hall1.pk]['readers_count'], 0
        )

        self.assertEqual(
            halls[self.hall2.pk]['books_count'], 1
        )

        self.assertEqual(
            halls[self.hall2.pk]['readers_count'], 1
        )

    def test_report_after_write_off(self):

        services.write_off_book_copy(
            copy_id=self.copy.pk,
            reason='Износ'
        )

        response = self.client.get(
            '/api/analytics/monthly_report/'
        )

        self.assertEqual(response.status_code, 200)

        last_day = response.data[
            'daily_statistics'
        ][-1]

        self.assertEqual(
            last_day['total']['books_count'], 0
        )

    def test_invalid_report_month(self):

        response = self.client.get(
            '/api/analytics/monthly_report/',
            {'year': 2026, 'month': 13}
        )

        self.assertEqual(response.status_code, 400)

    def test_future_report_denied(self):

        future = timezone.localdate() + timedelta(
            days=40
        )

        response = self.client.get(
            '/api/analytics/monthly_report/',
            {
                'year': future.year,
                'month': future.month
            }
        )

        self.assertEqual(response.status_code, 400)

    # ==========================================
    # 9. Целостность базы данных
    # ==========================================

    def test_database_unique_active_loan(self):

        self.issue_copy()

        with self.assertRaises(IntegrityError):

            with transaction.atomic():

                BookLoan.objects.create(
                    book_copy=self.copy,
                    reader=self.reader,
                    hall=self.hall1,
                    issued_at=timezone.now(),
                    returned_at=None,
                    closed_at=None,
                    close_reason=''
                )

        self.assertEqual(
            BookLoan.objects.filter(
                book_copy=self.copy,
                closed_at__isnull=True
            ).count(),
            1
        )

    def test_database_invalid_education(self):

        with self.assertRaises(IntegrityError):

            with transaction.atomic():

                Reader.objects.filter(
                    pk=self.reader.pk
                ).update(
                    education='degree'
                )

        self.reader.refresh_from_db()

        self.assertEqual(
            self.reader.education,
            'secondary'
        )

    def test_operation_rollback(self):

        initial_count = BookCopyEvent.objects.count()

        with self.assertRaises(RuntimeError):

            with transaction.atomic():

                services.transfer_book_copy(
                    copy_id=self.copy.pk,
                    new_hall=self.hall2
                )

                raise RuntimeError(
                    'Проверка отката транзакции'
                )

        self.copy.refresh_from_db()

        self.assertEqual(
            self.copy.hall_id, self.hall1.pk
        )

        self.assertEqual(
            BookCopyEvent.objects.count(),
            initial_count
        )


# ==============================================
# 10. Регистрация и авторизация Djoser
# ==============================================

class AuthenticationTests(APITestCase):

    def setUp(self):

        self.password = 'StrongTestPassword2026!'

        self.user = User.objects.create_user(
            username='auth_test_user',
            password=self.password
        )

    def login(self):

        response = self.client.post(
            '/api/auth/token/login/',
            {
                'username': self.user.username,
                'password': self.password
            },
            format='json'
        )

        self.assertEqual(
            response.status_code, 200, response.data
        )

        token = response.data['auth_token']

        self.client.credentials(
            HTTP_AUTHORIZATION=f'Token {token}'
        )

        return token

    def test_registration(self):

        response = self.client.post(
            '/api/auth/users/',
            {
                'username': 'new_test_user',
                'password': self.password
            },
            format='json'
        )

        self.assertEqual(
            response.status_code, 201, response.data
        )

        user = User.objects.get(
            username='new_test_user'
        )

        self.assertTrue(
            user.check_password(self.password)
        )

        self.assertFalse(user.is_superuser)

        self.assertFalse(
            user.groups.filter(
                name='Librarians'
            ).exists()
        )

    def test_login(self):

        token = self.login()

        self.assertTrue(
            Token.objects.filter(
                key=token,
                user=self.user
            ).exists()
        )

    def test_wrong_password(self):

        response = self.client.post(
            '/api/auth/token/login/',
            {
                'username': self.user.username,
                'password': 'IncorrectPassword!'
            },
            format='json'
        )

        self.assertEqual(response.status_code, 400)

    def test_current_user(self):

        self.login()

        response = self.client.get(
            '/api/auth/users/me/'
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.data['username'],
            self.user.username
        )

    def test_change_password(self):

        self.login()

        new_password = 'NewStrongPassword2026!'

        response = self.client.post(
            '/api/auth/users/set_password/',
            {
                'current_password': self.password,
                'new_password': new_password
            },
            format='json'
        )

        self.assertEqual(
            response.status_code, 204, response.data
        )

        self.user.refresh_from_db()

        self.assertTrue(
            self.user.check_password(new_password)
        )

    def test_change_username(self):

        self.login()

        response = self.client.post(
            '/api/auth/users/set_username/',
            {
                'current_password': self.password,
                'new_username': 'changed_test_user'
            },
            format='json'
        )

        self.assertEqual(
            response.status_code, 204, response.data
        )

        self.user.refresh_from_db()

        self.assertEqual(
            self.user.username,
            'changed_test_user'
        )

    def test_logout(self):

        token = self.login()

        response = self.client.post(
            '/api/auth/token/logout/'
        )

        self.assertEqual(response.status_code, 204)

        self.assertFalse(
            Token.objects.filter(
                key=token
            ).exists()
        )

        response = self.client.get(
            '/api/auth/users/me/'
        )

        self.assertEqual(response.status_code, 401)



from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from django.db import connections
from django.test import TransactionTestCase

from rest_framework.test import APIClient


class ConcurrentLoanTests(TransactionTestCase):

    def setUp(self):

        group, _ = Group.objects.get_or_create(
            name='Librarians'
        )

        self.users = []

        for number in [1, 2]:

            user = User.objects.create_user(
                username=f'concurrent_user_{number}',
                password='TestPassword2026!'
            )

            user.groups.add(group)

            self.users.append(user)

        self.hall = ReadingHall.objects.create(
            hall_number='201',
            name='Тестовый зал',
            capacity=50
        )

        self.book = Book.objects.create(
            title='Тест конкурентной выдачи',
            authors='Тестовый автор',
            publisher='Издательство',
            year=2025,
            section='Информатика',
            cipher='CONCURRENT-001'
        )

        self.copy = services.receive_book_copy(
            book=self.book,
            hall=self.hall,
            inventory_number='CONCURRENT-INV-001'
        )

        self.readers = []

        for number in [1, 2]:

            reader = services.register_reader(
                hall=self.hall,
                ticket_number=f'CONCURRENT-R{number}',
                last_name='Иванов',
                first_name=f'Читатель {number}',
                middle_name='',
                passport=f'CONCURRENT-P{number}',
                birth_date=services.subtract_months(
                    timezone.localdate(), 240
                ),
                address='Тестовый адрес',
                phone=f'+7000000000{number}',
                education='higher',
                academic_degree=''
            )

            self.readers.append(reader)

    def test_concurrent_issue_same_copy(self):

        barrier = Barrier(2)

        def issue(user_id, reader_id):

            try:

                user = User.objects.get(pk=user_id)

                client = APIClient()

                client.force_authenticate(user=user)

                barrier.wait(timeout=10)

                response = client.post(
                    '/api/loans/',
                    {
                        'book_copy': self.copy.pk,
                        'reader': reader_id
                    },
                    format='json'
                )

                return response.status_code

            finally:

                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as executor:

            futures = [
                executor.submit(
                    issue,
                    self.users[i].pk,
                    self.readers[i].pk
                )
                for i in range(2)
            ]

            statuses = [
                future.result(timeout=30)
                for future in futures
            ]

        self.assertEqual(
            sorted(statuses),
            [201, 400]
        )

        self.assertEqual(
            BookLoan.objects.filter(
                book_copy=self.copy,
                closed_at__isnull=True
            ).count(),
            1
        )
