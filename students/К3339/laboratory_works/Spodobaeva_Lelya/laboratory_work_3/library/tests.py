from datetime import date, datetime, timedelta
from io import StringIO
from secrets import token_urlsafe
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError as ModelValidationError
from django.core.management import call_command
from django.db import IntegrityError, transaction
from django.utils import timezone
from rest_framework.test import APITestCase

from . import services
from .models import Author, Book, BookAuthor, BookCopy, CopyRoomHistory, Loan, Reader, ReaderRoomHistory, ReadingRoom


def at(year, month, day, hour=0):
    return timezone.make_aware(datetime(year, month, day, hour))


def reader_fields(number, **overrides):
    return {
        "card_number": f"R-{number}", "full_name": f"Тестовый читатель {number}",
        "passport_number": f"TEST-{number}", "birth_date": date(2008, 1, 1),
        "address": "Учебный адрес", "phone": "+70000000000",
        "education": Reader.Education.HIGHER, "has_degree": False,
    } | overrides


class LibraryTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.staff = get_user_model().objects.create_user(username="librarian", is_staff=True)
        cls.room = ReadingRoom.objects.create(room_number="1", name="Общий", capacity=35)
        cls.other_room = ReadingRoom.objects.create(room_number="2", name="Научный", capacity=20)
        cls.author = Author.objects.create(full_name="Тестовый Автор")
        cls.book = Book.objects.create(
            title="Тестовая книга", publisher="Учебное", publication_year=2020,
            section="История", book_code="H-1",
        )
        cls.book.authors.add(cls.author)

    def setUp(self):
        self.client.force_authenticate(self.staff)

    def enroll(self, number, room=None, when=None, **data):
        return services.register_reader(room=room or self.room, at=when, **reader_fields(number, **data))

    def receive(self, number, book=None, room=None, when=None):
        return services.receive_copy(book=book or self.book, room=room or self.room,
                                     inventory_number=f"C-{number}", at=when)

    def test_author_crud(self):
        created = self.client.post("/api/authors/", {"full_name": "Новый Автор"})
        self.assertEqual(created.status_code, 201)
        url = f"/api/authors/{created.data['id']}/"
        self.assertEqual(self.client.get(url).data["full_name"], "Новый Автор")
        self.assertEqual(self.client.put(url, {"full_name": "Другое имя"}).status_code, 200)
        self.assertEqual(self.client.patch(url, {"full_name": "Последнее имя"}).status_code, 200)
        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_book_create_nested_authors_copies_and_reclassification(self):
        path = "/api/books/"
        data = {"title": "Справочник", "publisher": "Тест", "publication_year": 2018,
                "section": "Наука", "book_code": "REF-1", "author_ids": [self.author.pk]}
        self.assertEqual(self.client.post(path, data | {"author_ids": [self.author.pk] * 2}).status_code, 400)
        created = self.client.post(path, data, format="json")
        self.assertEqual(created.status_code, 201)
        book = Book.objects.get(pk=created.data["id"])
        self.receive("nested", book)
        result = self.client.get(f"{path}{book.pk}/")
        self.assertEqual(result.data["authors"], [{"id": self.author.pk, "full_name": self.author.full_name}])
        self.assertEqual(result.data["copies"][0]["inventory_number"], "C-nested")
        self.assertEqual([item["count"] for item in result.data["copies_by_room"]], [1, 0])
        updated = self.client.patch(f"{path}{book.pk}/", {"book_code": "REF-2"})
        self.assertEqual(updated.data["book_code"], "REF-2")
        self.assertEqual(self.client.delete(f"{path}{book.pk}/").status_code, 409)
        self.assertTrue(book.copies.exists())

    def test_book_delete_requires_staff_and_preserves_authors(self):
        path = f"/api/books/{self.book.pk}/"
        user = get_user_model().objects.create_user(username="regular_reader")
        self.client.force_authenticate(user)
        self.assertEqual(self.client.delete(path).status_code, 403)
        self.client.force_authenticate(self.staff)
        self.assertEqual(self.client.delete(path).status_code, 204)
        self.assertEqual(self.client.get(path).status_code, 404)
        self.assertTrue(Author.objects.filter(pk=self.author.pk).exists())

    def test_reader_room_nested_and_reader_update(self):
        payload = reader_fields(1) | {"room": self.room.pk}
        response = self.client.post("/api/readers/", payload, format="json")
        self.assertEqual(response.status_code, 201)
        reader_id = response.data["id"]
        url = f"/api/readers/{reader_id}/"
        self.assertTrue(response.data["is_registered"])
        self.assertEqual(self.client.get(f"/api/rooms/{self.room.pk}/").data["readers"][0]["id"], reader_id)
        self.assertEqual(self.client.patch(url, {"card_number": "R-other"}).status_code, 400)
        payload.pop("room")
        self.assertEqual(self.client.put(url, payload | {"address": "Новый адрес"}, format="json").status_code, 200)

    def test_reader_transfer_reregister_exclude_and_register_again(self):
        reader = self.enroll(1)
        url = f"/api/readers/{reader.pk}/"
        self.assertEqual(self.client.post(url+"transfer/", {"room": self.room.pk}).status_code, 400)
        self.assertEqual(self.client.post(url+"transfer/", {"room": self.other_room.pk}).status_code, 200)
        self.assertEqual(self.client.post(url+"reregister/", {"card_number": "R-new"}).status_code, 200)
        reader.refresh_from_db()
        self.assertIsNotNone(reader.last_reregistered_at)
        self.assertEqual(reader.card_number, "R-new")
        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertFalse(self.client.get(url).data["is_registered"])
        self.assertEqual(self.client.post(url+"register/", {"room": self.room.pk}).status_code, 200)
        reader.refresh_from_db()
        self.assertIsNone(reader.last_reregistered_at)
        reasons = list(reader.room_periods.values_list("start_reason", flat=True))
        self.assertEqual(reasons, ["registration", "transfer", "registration"])

    def test_expired_membership_uses_registration_or_reregistration_not_transfer(self):
        now = at(2026, 12, 1, 12)
        stale = self.enroll(1, when=at(2025, 11, 30))
        services.change_reader_room(stale.pk, self.other_room, at=at(2026, 11, 28))
        renewed = self.enroll(2, when=at(2024, 12, 1), last_reregistered_at=at(2026, 7, 1))
        boundary = self.enroll(3, when=at(2025, 12, 1, 12))
        cycle = self.enroll(4, when=at(2024, 3, 1))
        services.exclude_reader(cycle.pk, at=at(2025, 4, 1))
        services.change_reader_room(cycle.pk, self.room, register=True, at=at(2026, 5, 1))
        with patch("library.services.timezone.now", return_value=now):
            response = self.client.post("/api/readers/exclude-expired/")
        self.assertEqual(response.data, {"count": 1, "reader_ids": [stale.pk]})
        for reader in (renewed, boundary, cycle):
            self.assertTrue(reader.room_periods.filter(ended_at__isnull=True).exists())

    def test_copy_receipt_transfer_and_write_off(self):
        created = self.client.post("/api/copies/", {
            "book": self.book.pk, "room": self.room.pk, "inventory_number": "ISSUE-01",
        })
        self.assertEqual(created.status_code, 201)
        url = f"/api/copies/{created.data['id']}/"
        response = self.client.post(url+"move/", {"room": self.other_room.pk})
        self.assertEqual(response.data["current_room"]["id"], self.other_room.pk)
        response = self.client.post(url+"write-off/", {"reason": "Износ"})
        self.assertEqual(response.status_code, 200)
        self.assertIsNone(response.data["current_room"])
        self.assertEqual(self.client.post(url+"move/", {"room": self.room.pk}).status_code, 400)
        self.assertEqual(CopyRoomHistory.objects.filter(copy_id=created.data["id"]).count(), 2)

    def test_issue_return_reissue_and_nested_loans(self):
        reader = self.enroll(1)
        copy = self.receive(1)
        payload = {"reader": reader.pk, "copy": copy.pk}
        created = self.client.post("/api/loans/", payload)
        self.assertEqual(created.status_code, 201)
        self.assertEqual(self.client.post("/api/loans/", payload).status_code, 400)
        expected = self.client.get(f"/api/readers/{reader.pk}/").data["active_loans"]
        self.assertEqual(expected[0]["book"]["id"], self.book.pk)
        books = self.client.get(f"/api/analytics/readers/{reader.pk}/books/")
        self.assertEqual(books.data, expected)
        path = f"/api/loans/{created.data['id']}/return/"
        self.assertEqual(self.client.post(path).data["close_reason"], "returned")
        self.assertEqual(self.client.post(path).status_code, 400)
        self.assertEqual(self.client.get(f"/api/readers/{reader.pk}/").data["active_loans"], [])
        self.assertEqual(self.client.post("/api/loans/", payload).status_code, 201)

    def test_inactive_reader_and_written_off_copy_are_rejected(self):
        reader = self.enroll(1)
        copy = self.receive(1)
        services.exclude_reader(reader.pk)
        self.assertEqual(self.client.post("/api/loans/", {"reader": reader.pk, "copy": copy.pk}).status_code, 400)
        services.change_reader_room(reader.pk, self.room, register=True)
        services.write_off_copy(copy.pk, "Износ")
        self.assertEqual(self.client.post("/api/loans/", {"reader": reader.pk, "copy": copy.pk}).status_code, 400)

    def test_lost_copy_closes_open_loan_but_old_copy_requires_return(self):
        reader = self.enroll(1)
        copy = self.receive(1)
        loan = services.issue_loan(reader=reader, copy=copy)
        url = f"/api/copies/{copy.pk}/write-off/"
        self.assertEqual(self.client.post(url, {"reason": "Износ"}).status_code, 400)
        self.assertEqual(self.client.post(url, {"reason": "Утрата", "lost": True}).status_code, 200)
        loan.refresh_from_db()
        self.assertEqual(loan.close_reason, "lost")
        self.assertIsNotNone(loan.closed_at)

    def test_model_constraints_and_invalid_fields(self):
        copy = self.receive(1)
        reader = self.enroll(1)
        services.issue_loan(reader=reader, copy=copy)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Loan.objects.create(reader=reader, copy=copy)
        with self.assertRaises(IntegrityError), transaction.atomic():
            BookAuthor.objects.create(book=self.book, author=self.author)
        with self.assertRaises(IntegrityError), transaction.atomic():
            ReaderRoomHistory.objects.create(reader=reader, room=self.other_room, start_reason="transfer")
        with self.assertRaises(IntegrityError), transaction.atomic():
            CopyRoomHistory.objects.create(copy=copy, room=self.other_room)
        with self.assertRaises(ModelValidationError):
            ReadingRoom(room_number="000", name="Тест", capacity=0).full_clean()
        self.assertEqual(self.client.post("/api/rooms/", {"room_number": "9", "name": "Тест", "capacity": -2}).status_code, 400)
        payload = reader_fields(2, birth_date=timezone.localdate()+timedelta(days=1)) | {"room": self.room.pk}
        self.assertEqual(self.client.post("/api/readers/", payload).status_code, 400)
        self.assertEqual(self.client.get("/api/reports/monthly/?year=2026&month=13").status_code, 400)

    def test_calendar_month_overdue_and_rare_copies(self):
        now = at(2026, 3, 31, 12)
        reader = self.enroll(1, when=at(2026, 1, 1))
        first = self.receive(1, when=at(2026, 1, 1))
        second = self.receive(2, when=at(2026, 1, 1))
        third = self.receive(3, when=at(2026, 1, 1))
        services.issue_loan(reader=reader, copy=first, at=at(2026, 2, 27, 18))
        services.issue_loan(reader=reader, copy=second, at=at(2026, 2, 28, 12))
        with patch("library.reports.timezone.now", return_value=now):
            overdue = self.client.get("/api/analytics/overdue-loans/").data
            self.assertEqual([x["copy"] for x in overdue[0]["loans"]], [first.pk])
            self.assertEqual(self.client.get("/api/analytics/rare-books/").data, [])
            services.write_off_copy(third.pk, "Износ")
            rare = self.client.get("/api/analytics/rare-books/").data
            self.assertEqual(rare[0]["id"], reader.pk)
            self.assertEqual({x["copy"] for x in rare[0]["loans"]}, {first.pk, second.pk})

    def test_young_readers_and_education_overlap(self):
        now = at(2026, 3, 31, 12)
        self.enroll(1, when=at(2025, 1, 1), birth_date=date(2006, 3, 31),
                    education=Reader.Education.PRIMARY)
        self.enroll(2, when=at(2025, 1, 1), birth_date=date(2006, 4, 1), has_degree=True)
        inactive = self.enroll(3, when=at(2025, 1, 1), education=Reader.Education.SECONDARY)
        services.exclude_reader(inactive.pk, at=at(2025, 5, 1))
        with patch("library.reports.timezone.now", return_value=now):
            self.assertEqual(self.client.get("/api/analytics/readers-under-20/").data, {"count": 1})
        categories = self.client.get("/api/analytics/education/").data
        self.assertEqual(categories["total"], 2)
        self.assertEqual(categories["categories"]["higher"], {"count": 1, "percent": 50.0})
        self.assertEqual(categories["categories"]["degree"], {"count": 1, "percent": 50.0})

    def test_monthly_report_end_of_day_and_distinct_registrations(self):
        a, b = self.room.pk, self.other_room.pk
        reader = self.enroll(1, when=at(2024, 2, 1, 12))
        services.change_reader_room(reader.pk, self.other_room, at=at(2024, 2, 2))
        services.exclude_reader(reader.pk, at=at(2024, 2, 3, 12))
        services.change_reader_room(reader.pk, self.other_room, register=True, at=at(2024, 2, 4, 12))
        services.exclude_reader(reader.pk, at=at(2024, 2, 5, 12))
        services.change_reader_room(reader.pk, self.other_room, register=True, at=at(2024, 2, 6, 12))
        copy = self.receive(1, when=at(2024, 1, 30, 12))
        services.move_copy(copy.pk, self.other_room, at=at(2024, 2, 2))
        services.write_off_copy(copy.pk, "Износ", at=at(2024, 2, 4, 12))
        data = self.client.get("/api/reports/monthly/?year=2024&month=2").data
        self.assertEqual(len(data["days"]), 29)
        self.assertEqual(data["days"][0]["rooms"], [
            {"room_id": a, "readers": 1, "copies": 1},
            {"room_id": b, "readers": 0, "copies": 0},
        ])
        self.assertEqual(data["days"][1]["rooms"][1], {"room_id": b, "readers": 1, "copies": 1})
        self.assertEqual((data["days"][2]["readers"], data["days"][2]["copies"]), (0, 1))
        self.assertEqual((data["days"][3]["readers"], data["days"][3]["copies"]), (1, 0))
        self.assertEqual(data["registrations"], {
            "total": 1, "rooms": [{"room_id": a, "readers": 1}, {"room_id": b, "readers": 1}],
        })

    def test_admin_lists_all_domain_models(self):
        self.staff.is_superuser = True
        self.staff.save(update_fields=["is_superuser"])
        self.client.force_login(self.staff)
        page = self.client.get("/admin/")
        self.assertEqual(page.status_code, 200)
        for link in ("author", "book", "bookauthor", "bookcopy", "readingroom", "reader",
                     "loan", "readerroomhistory", "copyroomhistory"):
            self.assertContains(page, f"/admin/library/{link}/")


class AuthenticationTests(APITestCase):
    def test_djoser_current_user_options(self):
        path = "/auth/users/me/"
        self.assertEqual(self.client.options(path).status_code, 401)

        password = token_urlsafe(27)
        user = get_user_model().objects.create_user("options-user", password=password)
        login = self.client.post("/auth/token/login/", {"username": user.username, "password": password})
        self.assertEqual(login.status_code, 200)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {login.data['auth_token']}")

        response = self.client.options(path)
        self.assertEqual(response.status_code, 200)
        self.assertIn("GET", response["Allow"].split(", "))
        self.assertIn("username", response.data["actions"]["PUT"])
        self.assertEqual(self.client.get(path).data["id"], user.pk)

    def test_djoser_registration_token_me_logout_and_staff_permission(self):
        password = token_urlsafe(27)
        self.assertEqual(self.client.get("/api/books/").status_code, 401)
        self.assertEqual(self.client.get("/api/analytics/education/").status_code, 401)
        credentials = {"username": "demo", "password": password}
        response = self.client.post("/auth/users/", credentials | {"email": "demo@example.test", "is_staff": True})
        self.assertEqual(response.status_code, 201)
        token = self.client.post("/auth/token/login/", credentials).data["auth_token"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token}")
        self.assertEqual(self.client.get("/auth/users/me/").data["username"], "demo")
        self.assertEqual(self.client.get("/api/books/").status_code, 403)
        self.assertEqual(self.client.get("/api/reports/monthly/?year=2024&month=2").status_code, 403)
        self.assertEqual(self.client.post("/auth/token/logout/").status_code, 204)
        self.assertEqual(self.client.get("/auth/users/me/").status_code, 401)

        staff = get_user_model().objects.create_user("test-staff", password=password, is_staff=True)
        self.client.credentials()
        token = self.client.post("/auth/token/login/", {"username": staff.username, "password": password}).data["auth_token"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token}")
        self.assertEqual(self.client.get("/api/books/").status_code, 200)


    def test_djoser_updates_profile_and_credentials(self):
        password = token_urlsafe(27)
        new_password = token_urlsafe(27)
        credentials = {"username": "demo-profile", "password": password}
        registration = self.client.post("/auth/users/", credentials | {"email": "old@example.test"})
        self.assertEqual(registration.status_code, 201)
        login = self.client.post("/auth/token/login/", credentials)
        self.assertEqual(login.status_code, 200)
        token = login.data["auth_token"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token}")

        profile = self.client.patch("/auth/users/me/", {"email": "new@example.test"})
        self.assertEqual(profile.status_code, 200)
        self.assertEqual(profile.data["email"], "new@example.test")
        profile = self.client.get("/auth/users/me/")
        self.assertEqual(profile.status_code, 200)
        self.assertEqual(profile.data["email"], "new@example.test")
        self.assertEqual(self.client.get("/api/books/").status_code, 403)

        change_username = {"new_username": "demo-renamed", "current_password": password}
        change_password = {"new_password": new_password, "current_password": password}
        for path, data in (
            ("/auth/users/set_username/", change_username),
            ("/auth/users/set_password/", change_password),
        ):
            wrong = data | {"current_password": token_urlsafe(27)}
            self.assertEqual(self.client.post(path, wrong).status_code, 400)
            self.assertEqual(self.client.post(path, data).status_code, 204)

        self.assertEqual(self.client.get("/auth/users/me/").data["username"], "demo-renamed")
        self.assertEqual(self.client.post("/auth/token/logout/").status_code, 204)
        self.assertEqual(self.client.get("/auth/users/me/").status_code, 401)

        self.client.credentials()
        self.assertEqual(self.client.post("/auth/token/login/", credentials).status_code, 400)
        self.assertEqual(self.client.post("/auth/token/login/", credentials | {
            "username": "demo-renamed",
        }).status_code, 400)
        self.assertEqual(self.client.post("/auth/token/login/", {
            "username": "demo-renamed", "password": new_password,
        }).status_code, 200)

    def test_vue_cors_preflight_does_not_grant_api_access(self):
        for origin in ("http://127.0.0.1:5173", "http://localhost:5173"):
            preflight = self.client.options(
                "/auth/users/me/", HTTP_ORIGIN=origin, HTTP_ACCESS_CONTROL_REQUEST_METHOD="PATCH",
                HTTP_ACCESS_CONTROL_REQUEST_HEADERS="authorization,content-type",
            )
            self.assertEqual(preflight.status_code, 200)
            self.assertEqual(preflight["Access-Control-Allow-Origin"], origin)
            self.assertIn("PATCH", preflight["Access-Control-Allow-Methods"])
            self.assertIn("authorization", preflight["Access-Control-Allow-Headers"])
            self.assertNotIn("Access-Control-Allow-Credentials", preflight)

            response = self.client.get("/api/books/", HTTP_ORIGIN=origin)
            self.assertEqual(response.status_code, 401)
            self.assertEqual(response["Access-Control-Allow-Origin"], origin)

        blocked = self.client.options(
            "/api/books/", HTTP_ORIGIN="https://untrusted.example",
            HTTP_ACCESS_CONTROL_REQUEST_METHOD="GET",
        )
        self.assertNotIn("Access-Control-Allow-Origin", blocked)
        admin = self.client.get("/admin/login/", HTTP_ORIGIN="http://localhost:5173")
        self.assertNotIn("Access-Control-Allow-Origin", admin)


class SeedTests(APITestCase):
    def test_seed_twice_preserves_counts(self):
        stdout = StringIO()
        models = [ReadingRoom, Author, Book, BookCopy, Reader, Loan, ReaderRoomHistory, CopyRoomHistory]
        call_command("seed_data", stdout=stdout)
        counts = [model.objects.count() for model in models]
        self.assertEqual(counts[:6], [4, 10, 15, 32, 15, 4])
        self.assertGreater(counts[6], 15)
        self.assertGreater(counts[7], 32)
        call_command("seed_data", stdout=stdout)
        self.assertEqual([model.objects.count() for model in models], counts)
        self.assertIn("Данные уже добавлены", stdout.getvalue())
