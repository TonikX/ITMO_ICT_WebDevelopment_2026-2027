from datetime import date, timedelta

from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from library import services
from library.models import Book, BookCopy, BookLoan, ReaderCard, ReadingHall, StockMovement, User


class LibraryAPITests(TestCase):
    def setUp(self):
        self.librarian = User.objects.create_user(
            username="lib",
            password="StrongPassword123!",
            first_name="Ольга",
            last_name="Иванова",
            role=User.Role.LIBRARIAN,
        )
        self.reader_user = User.objects.create_user(
            username="reader1",
            password="StrongPassword123!",
            first_name="Алексей",
            last_name="Смирнов",
            role=User.Role.READER,
        )
        self.hall1 = ReadingHall.objects.create(number=1, name="Общий зал", capacity=30)
        self.hall2 = ReadingHall.objects.create(number=2, name="Научный зал", capacity=20)
        self.book1 = Book.objects.create(
            title="Алгоритмы",
            author="Т. Кормен",
            publisher="Вильямс",
            year=2020,
            section="Информатика",
            cipher="32.97-К66",
        )
        self.book2 = Book.objects.create(
            title="Редкий манускрипт",
            author="Аноним",
            publisher="Архив",
            year=1980,
            section="Редкий фонд",
            cipher="63.3-Р01",
        )

        self.client_lib = APIClient()
        self.client_lib.force_authenticate(user=self.librarian)

        self.client_reader = APIClient()
        self.client_reader.force_authenticate(user=self.reader_user)

    def test_djoser_registration_token_and_me(self):
        anon = APIClient()
        reg = anon.post(
            "/auth/users/",
            {
                "username": "new_user",
                "password": "VerySafePassword99!",
                "first_name": "Никита",
                "last_name": "Мурашов",
            },
        )
        self.assertEqual(reg.status_code, 201)

        tok = anon.post("/auth/token/login/", {"username": "new_user", "password": "VerySafePassword99!"})
        self.assertEqual(tok.status_code, 200)
        token = tok.data["auth_token"]

        anon.credentials(HTTP_AUTHORIZATION=f"Token {token}")
        me = anon.get("/auth/users/me/")
        self.assertEqual(me.status_code, 200)
        self.assertEqual(me.data["username"], "new_user")

    def test_permissions_reader_cannot_modify_books(self):
        resp = self.client_reader.post(
            "/api/books/",
            {"title": "X", "author": "Y", "publisher": "Z", "year": 2024, "section": "S", "cipher": "C-1"},
        )
        self.assertEqual(resp.status_code, 403)
        resp_get = self.client_reader.get("/api/books/")
        self.assertEqual(resp_get.status_code, 200)

    def test_copy_lifecycle_receive_transfer_write_off_and_nested_book_halls(self):
        r1 = self.client_lib.post(
            "/api/copies/receive/",
            {"book": self.book1.pk, "inventory_number": "INV-100", "hall": self.hall1.pk},
        )
        self.assertEqual(r1.status_code, 201)
        copy_id = r1.data["id"]

        r2 = self.client_lib.post(
            "/api/copies/receive/",
            {"book": self.book1.pk, "inventory_number": "INV-101", "hall": self.hall2.pk},
        )
        self.assertEqual(r2.status_code, 201)

        # Nested GET M:N /api/books/{id}/halls/
        nested = self.client_lib.get(f"/api/books/{self.book1.pk}/halls/")
        self.assertEqual(nested.status_code, 200)
        self.assertEqual(len(nested.data["halls"]), 2)

        # Transfer copy from hall1 to hall2
        tr = self.client_lib.post(f"/api/copies/{copy_id}/transfer/", {"to_hall": self.hall2.pk})
        self.assertEqual(tr.status_code, 200)
        self.assertEqual(tr.data["movement_type"], "TRANSFER")

        nested_after = self.client_lib.get(f"/api/books/{self.book1.pk}/halls/")
        self.assertEqual(len(nested_after.data["halls"]), 1)
        self.assertEqual(nested_after.data["halls"][0]["copies_count"], 2)

        # Write-off
        wo = self.client_lib.post(f"/api/copies/{copy_id}/write-off/", {"note": "Ветхость"})
        self.assertEqual(wo.status_code, 200)
        self.assertEqual(wo.data["movement_type"], "WRITE_OFF")

        # Cannot transfer written-off copy
        bad_tr = self.client_lib.post(f"/api/copies/{copy_id}/transfer/", {"to_hall": self.hall1.pk})
        self.assertEqual(bad_tr.status_code, 400)

    def test_reader_enrollment_renew_transfer_exclude_and_nested_hall_readers(self):
        resp = self.client_lib.post(
            "/api/readers/enroll/",
            {
                "user": self.reader_user.pk,
                "ticket_number": "B-001",
                "passport_number": "4010 999999",
                "birth_date": "2008-05-10",
                "address": "СПб",
                "phone": "+7-999-111-22-33",
                "education": "secondary",
                "has_academic_degree": False,
                "hall": self.hall1.pk,
            },
        )
        self.assertEqual(resp.status_code, 201)
        reader_id = resp.data["id"]

        # Nested GET 1:N /api/halls/{id}/readers/
        h1_readers = self.client_lib.get(f"/api/halls/{self.hall1.pk}/readers/")
        self.assertEqual(h1_readers.status_code, 200)
        self.assertEqual(len(h1_readers.data["readers"]), 1)
        self.assertEqual(h1_readers.data["readers"][0]["ticket_number"], "B-001")

        # Renew with new ticket number
        ren = self.client_lib.post(f"/api/readers/{reader_id}/renew/", {"new_ticket_number": "B-001-NEW"})
        self.assertEqual(ren.status_code, 200)
        self.assertEqual(ren.data["ticket_number"], "B-001-NEW")

        # Transfer hall
        th = self.client_lib.post(f"/api/readers/{reader_id}/transfer-hall/", {"hall": self.hall2.pk})
        self.assertEqual(th.status_code, 200)
        self.assertEqual(th.data["current_hall"]["id"], self.hall2.pk)

        # Exclude
        ex = self.client_lib.post(f"/api/readers/{reader_id}/exclude/")
        self.assertEqual(ex.status_code, 200)
        self.assertFalse(ex.data["is_active"])

    def test_loan_issue_return_and_mark_lost_writes_off_copy(self):
        card = ReaderCard.objects.create(
            user=self.reader_user,
            ticket_number="B-100",
            passport_number="4011 111222",
            birth_date=date(2000, 1, 1),
            address="СПб",
            phone="123",
            education=ReaderCard.Education.HIGHER,
            has_academic_degree=True,
        )
        services.enroll_reader(reader=card, hall=self.hall1)
        copy1 = services.receive_copy(book=self.book1, inventory_number="C-1", hall=self.hall1)
        copy2 = services.receive_copy(book=self.book2, inventory_number="C-2", hall=self.hall1)

        # Issue & return
        iss = self.client_lib.post("/api/loans/issue/", {"copy": copy1.pk, "reader": card.pk})
        self.assertEqual(iss.status_code, 201)
        loan1_id = iss.data["id"]

        # Cannot transfer loaned copy
        self.assertEqual(
            self.client_lib.post(f"/api/copies/{copy1.pk}/transfer/", {"to_hall": self.hall2.pk}).status_code,
            400,
        )

        ret = self.client_lib.post(f"/api/loans/{loan1_id}/return/")
        self.assertEqual(ret.status_code, 200)
        self.assertEqual(ret.data["close_reason"], "RETURNED")

        # Issue & mark lost -> copy automatically written off
        iss2 = self.client_lib.post("/api/loans/issue/", {"copy": copy2.pk, "reader": card.pk})
        loan2_id = iss2.data["id"]
        lost = self.client_lib.post(f"/api/loans/{loan2_id}/mark-lost/", {"note": "Потерял"})
        self.assertEqual(lost.status_code, 200)
        self.assertEqual(lost.data["close_reason"], "LOST")
        self.assertEqual(services.get_copy_status(copy2), "written_off")

    def test_five_analytical_reports_and_monthly_report_and_seed(self):
        call_command("seed")

        # 1. Reader books
        r_card = ReaderCard.objects.get(ticket_number="T-1001")
        r1 = self.client_lib.get(f"/api/reports/reader-books/?reader_id={r_card.pk}")
        self.assertEqual(r1.status_code, 200)
        self.assertEqual(r1.data["count"], 1)

        # 2. Overdue (> 1 month)
        r2 = self.client_lib.get("/api/reports/overdue-readers/")
        self.assertEqual(r2.status_code, 200)
        self.assertEqual(r2.data["count"], 2)

        # 3. Rare book holders (<= 2 copies)
        r3 = self.client_lib.get("/api/reports/rare-book-holders/")
        self.assertEqual(r3.status_code, 200)
        self.assertEqual(r3.data["count"], 3)

        # 4. Readers under 20
        r4 = self.client_lib.get("/api/reports/under-20/")
        self.assertEqual(r4.status_code, 200)
        self.assertEqual(r4.data["count"], 2)

        # 5. Education stats
        r5 = self.client_lib.get("/api/reports/education-stats/")
        self.assertEqual(r5.status_code, 200)
        self.assertEqual(r5.data["total_active_readers"], 4)
        self.assertEqual(r5.data["academic_degree"]["percent"], 50.0)

        # 6. Monthly report
        today = timezone.localdate()
        rm = self.client_lib.get(f"/api/reports/monthly/?year={today.year}&month={today.month}")
        self.assertEqual(rm.status_code, 200)
        self.assertGreaterEqual(len(rm.data["daily"]), 28)
        self.assertGreaterEqual(rm.data["new_registrations_total"], 1)

        # 7. Exclude overdue (> 1 year without renewal -> T-1004)
        ex = self.client_lib.post("/api/readers/exclude-overdue/")
        self.assertEqual(ex.status_code, 200)
        self.assertIn("T-1004", ex.data["excluded_tickets"])

    def test_openapi_schema_endpoint(self):
        resp = self.client_lib.get("/api/schema/")
        self.assertEqual(resp.status_code, 200)
