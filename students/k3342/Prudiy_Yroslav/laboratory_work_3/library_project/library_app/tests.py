from datetime import datetime
from unittest.mock import patch

from dateutil.relativedelta import relativedelta
from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.utils import timezone
from rest_framework.test import APITestCase

from . import reports, services
from .models import BookCopy, BookLoan, CopyPlacement, Reader, ReaderPlacement, ReadingHall


class AuthenticationTests(APITestCase):
    def test_registration_token_and_logout(self):
        self.assertEqual(self.client.get("/api/books/").status_code, 401)
        data = {"username": "worker", "password": "Sample-password_592!"}
        response = self.client.post("/auth/users/", data, format="json")
        self.assertEqual(response.status_code, 201, response.data)
        token = self.client.post("/auth/token/login/", data, format="json").data["auth_token"]
        self.client.credentials(HTTP_AUTHORIZATION="Token " + token)
        self.assertEqual(self.client.get("/auth/users/me/").data["username"], "worker")
        self.assertEqual(self.client.get("/api/books/").status_code, 200)
        self.assertEqual(self.client.post("/auth/token/logout/").status_code, 204)
        self.assertEqual(self.client.get("/api/books/").status_code, 401)


class LibraryTests(APITestCase):
    def post(self, url, data=None, code=201):
        response = self.client.post("/api/" + url, data or {}, format="json")
        self.assertEqual(response.status_code, code, response.data)
        return response.data

    def get(self, url):
        response = self.client.get("/api/" + url)
        self.assertEqual(response.status_code, 200, response.data)
        return response.json()

    def setUp(self):
        self.client.force_authenticate(get_user_model().objects.create_user("worker"))
        self.halls = [self.post("halls/", {"hall_number": str(i), "name": f"Зал {i}",
                                          "capacity": 10})["id"] for i in (1, 2)]
        self.hall, self.other = self.halls
        self.authors = [self.post("authors/", {"full_name": name})["id"]
                        for name in ("Аркадий Стругацкий", "Борис Стругацкий")]
        self.book_data = {"authors": self.authors, "title": "Пикник на обочине",
                          "section": "Фантастика", "publisher": "АСТ",
                          "publication_year": 2020, "cipher": "Ф-1"}
        self.book = self.post("books/", self.book_data)["id"]
        self.reader_data = {"ticket_number": "R1", "last_name": "Примеров", "first_name": "Иван",
                            "passport": "TEST1", "birth_date": "2010-01-01", "phone": "000",
                            "address": "Учебная", "education": "secondary", "hall": self.hall}
        self.reader = self.post("readers/", self.reader_data)["id"]
        self.copy = self.add_copy("C1")
        self.issue = {"copy": self.copy, "reader": self.reader}

    def add_copy(self, number):
        return self.post("copies/", {"book": self.book, "inventory_number": number,
                                     "hall": self.hall})["id"]

    def test_nested_and_catalog(self):
        url = f"/api/books/{self.book}/"
        self.assertEqual(self.client.delete(url).status_code, 400)
        book = self.client.get(url).json()
        self.assertEqual(len(book["authors"]), 2)
        self.assertEqual(book["copies"][0]["hall"], self.hall)
        self.assertEqual([r["copies"] for r in book["stock_by_hall"]], [1, 0])
        result = self.client.patch(url, {"cipher": "Ф-2", "authors": self.authors[:1]}, format="json")
        self.assertEqual(result.status_code, 200, result.data)
        self.assertEqual(result.data["authors"], self.authors[:1])
        self.assertEqual(result.data["cipher"], "Ф-2")
        self.assertEqual(self.client.delete(f"/api/authors/{self.authors[1]}/").status_code, 204)
        self.assertEqual(self.client.delete(f"/api/authors/{self.authors[0]}/").status_code, 400)

    def test_transfers(self):
        for kind, pk in [("readers", self.reader), ("copies", self.copy)]:
            path = f"{kind}/{pk}/"
            self.post(path + "transfer/", {"hall": self.hall}, 400)
            self.post(path + "transfer/", {"hall": self.other}, 200)
            periods = self.get(path + "placements/")
            self.assertEqual(periods[0]["ended_at"], periods[1]["started_at"])
            self.assertEqual(self.get(path)["hall"], self.other)
        self.assertEqual(self.get(f"halls/{self.hall}/")["readers"], [])
        self.assertEqual(len(self.get(f"halls/{self.other}/")["readers"]), 1)

    def test_return_and_history(self):
        loan = self.post("loans/", self.issue)["id"]
        self.post("loans/", self.issue, 400)
        url = f"readers/{self.reader}/loans/"
        self.assertEqual(self.get(url)[0]["copy"]["book"]["id"], self.book)
        result = self.post(f"loans/{loan}/return/", code=200)
        self.assertEqual(result["closed_at"], result["returned_at"])
        self.assertEqual(self.get(url), [])
        self.assertEqual(len(self.get(url + "?history=1")), 1)
        self.post(f"loans/{loan}/return/", code=400)
        self.post("loans/", self.issue)

    def test_loss(self):
        loan = self.post("loans/", self.issue)["id"]
        result = self.post(f"loans/{loan}/lost/", code=200)
        self.assertEqual(result["close_reason"], "lost")
        self.assertIsNone(result["returned_at"])
        self.assertIsNone(self.get(f"copies/{self.copy}/")["hall"])
        self.post("loans/", self.issue, 400)
        self.post(f"copies/{self.copy}/transfer/", {"hall": self.other}, 400)

    def test_rare_and_write_off(self):
        self.post("loans/", self.issue)
        self.add_copy("C2")
        extra = self.add_copy("C3")
        self.assertEqual(self.get("analytics/rare-books/"), [])
        self.post(f"copies/{extra}/write-off/", {"reason": "Износ"}, 200)
        self.assertEqual(self.get("analytics/rare-books/")[0]["reader"]["id"], self.reader)
        self.post(f"copies/{self.copy}/write-off/", {"reason": "Повреждение"}, 200)
        self.assertEqual(BookLoan.objects.get().close_reason, "written_off")
        self.assertEqual(self.get("analytics/rare-books/"), [])

    def test_reader_updates_and_exclusion(self):
        url = f"readers/{self.reader}/"
        self.assertEqual(self.client.patch("/api/" + url, {"phone": "111"}).status_code, 200)
        self.assertEqual(self.client.patch("/api/" + url, {"ticket_number": "R2"}).status_code, 400)
        self.assertEqual(self.post(url + "reregister/", {"ticket_number": "R2"}, 200)["ticket_number"], "R2")
        self.post(url + "exclude/", code=200)
        self.post("loans/", self.issue, 400)
        self.assertIsNone(self.get(url)["hall"])
        self.assertEqual(self.get("analytics/education/")["total"], 0)

    def test_year_and_month_boundaries(self):
        now = timezone.localtime().replace(microsecond=0)
        year = now - relativedelta(years=1)
        month = now - relativedelta(months=1)
        self.post("loans/", self.issue)
        with patch("django.utils.timezone.now", return_value=now):
            Reader.objects.update(registered_at=year)
            ReaderPlacement.objects.update(started_at=year)
            BookLoan.objects.update(issued_at=month)
            self.assertEqual(self.get("readers/expired/"), [])
            self.assertEqual(self.get("analytics/overdue/"), [])
            Reader.objects.update(registered_at=year - relativedelta(days=2),
                                  last_reregistered_at=year)
            self.assertEqual(self.get("readers/expired/"), [])
            Reader.objects.update(last_reregistered_at=year - relativedelta(seconds=1))
            BookLoan.objects.update(issued_at=month - relativedelta(seconds=1))
            self.assertEqual(len(self.get("analytics/overdue/")), 1)
            self.assertEqual(self.post("readers/exclude-expired/", code=200)["count"], 1)
            self.assertEqual(self.post("readers/exclude-expired/", code=200)["count"], 0)
            self.assertEqual(BookLoan.objects.filter(closed_at=None).count(), 1)

    def test_age_and_degree(self):
        birthday = timezone.localdate() - relativedelta(years=20)
        Reader.objects.update(birth_date=birthday)
        self.assertEqual(self.get("analytics/under-20/")["count"], 0)
        Reader.objects.update(birth_date=birthday + relativedelta(days=1),
                              education="higher", academic_degree="Кандидат наук")
        self.assertEqual(self.get("analytics/under-20/")["count"], 1)
        result = self.get("analytics/education/")["percent"]
        self.assertEqual(result["higher"], 100)
        self.assertEqual(result["academic_degree"], 100)

    def test_monthly(self):
        def at(day):
            return patch("django.utils.timezone.now", return_value=timezone.make_aware(
                datetime(2024, 2, day, 0, 0)))
        with at(2):
            Reader.objects.update(registered_at=timezone.now())
            ReaderPlacement.objects.update(started_at=timezone.now())
            BookCopy.objects.update(acquired_at=timezone.now())
            CopyPlacement.objects.update(started_at=timezone.now())
            self.post("loans/", self.issue)
        with at(5):
            services.transfer(Reader.objects.get(), self.get_hall())
            services.transfer(BookCopy.objects.get(), self.get_hall())
        with at(29):
            services.write_off(self.copy, "Износ")
            services.exclude(self.reader)
        report = self.get("reports/monthly/?year=2024&month=2")
        days = report["days"]
        self.assertEqual(len(days), 29)
        self.assertEqual(days[0]["total"], {"copies": 0, "readers": 0})
        self.assertEqual(days[3]["halls"][0]["copies"], 1)
        self.assertEqual(days[4]["halls"][1]["readers"], 1)
        self.assertEqual(days[4]["total"], {"copies": 1, "readers": 1})
        self.assertEqual(days[-1]["total"], days[0]["total"])
        self.assertEqual(report["new_readers"], 1)
        self.assertEqual([h["new_readers"] for h in report["halls"]], [1, 0])
        self.assertEqual(self.client.get("/api/reports/monthly/?month=13&year=2024").status_code, 400)

    def get_hall(self):
        return ReadingHall.objects.get(pk=self.other)

    def test_database_guards(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            CopyPlacement.objects.create(copy_id=self.copy, hall_id=self.other)
        self.post("loans/", self.issue)
        with self.assertRaises(IntegrityError), transaction.atomic():
            BookLoan.objects.create(reader_id=self.reader, copy_id=self.copy)

    def test_input_validation(self):
        self.post("books/", {**self.book_data, "cipher": "X", "authors": []}, 400)
        self.post("readers/", self.reader_data, 400)
        self.post("halls/", {"hall_number": "3", "capacity": 0, "name": "Зал"}, 400)
        self.assertEqual(ReaderPlacement.objects.count(), 1)

    def test_api_forms(self):
        for path in ["", "authors/", "books/", f"books/{self.book}/", "halls/",
                     f"halls/{self.hall}/", "copies/", "readers/", "loans/",
                     f"readers/{self.reader}/transfer/", f"copies/{self.copy}/write-off/"]:
            response = self.client.get("/api/" + path, HTTP_ACCEPT="text/html")
            self.assertIn(response.status_code, [200, 405], path)

    def test_full_catalog_cycle(self):
        book = self.post("books/", {**self.book_data, "cipher": "DEL"})
        url = f"/api/books/{book['id']}/"
        self.assertEqual(self.client.put(url, {**self.book_data, "cipher": "EDIT"},
                                         format="json").status_code, 200)
        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(self.client.delete(f"/api/halls/{self.hall}/").status_code, 400)

    def test_month_carry_over_and_zeroes(self):
        before = timezone.make_aware(datetime(2024, 12, 31, 23, 59))
        Reader.objects.update(registered_at=before)
        ReaderPlacement.objects.update(started_at=before)
        report = self.get("reports/monthly/?year=2025&month=1")
        self.assertEqual(report["new_readers"], 0)
        self.assertEqual(len(report["days"]), 31)
        self.assertTrue(all(d["total"]["readers"] == 1 for d in report["days"]))


class DemoTests(APITestCase):
    def test_demo_and_admin(self):
        from django.core.management import call_command, CommandError
        from io import StringIO
        call_command("seed_demo", stdout=StringIO())
        with self.assertRaises(CommandError):
            call_command("seed_demo")
        self.assertEqual(reports.rare_loans().count(), 1)
        self.assertEqual(reports.overdue_readers().count(), 1)
        self.assertEqual(services.expired_readers(timezone.now()).count(), 1)
        admin = get_user_model().objects.create_superuser("admin", "demo@example.org", None)
        self.client.force_login(admin)
        for model in ["reader", "book", "author", "bookcopy", "readinghall",
                      "bookloan", "readerplacement", "copyplacement"]:
            self.assertEqual(self.client.get(f"/admin/library_app/{model}/").status_code, 200)
