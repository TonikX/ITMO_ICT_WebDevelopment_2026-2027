from datetime import date, timedelta

from django.contrib.auth.models import User
from django.utils import timezone
from rest_framework.test import APITestCase

from .models import Author, Book, Copy, Hall, Issue, Reader, Registration


class LibraryTestCase(APITestCase):
    def setUp(self):
        self.today = timezone.localdate()
        self.client.force_authenticate(User.objects.create_user("librarian"))

        self.hall = Hall.objects.create(number=1, name="Первый зал", capacity=10)
        self.other_hall = Hall.objects.create(number=2, name="Второй зал", capacity=10)
        self.book = Book.objects.create(title="Книга", publisher="АСТ", year=2020, section="Физика", cipher="1")
        self.book.authors.add(Author.objects.create(full_name="Автор"))
        self.copy = self.create_copy("1")
        self.reader = self.create_reader("1", date(1990, 1, 1))

    def create_copy(self, number, acquired_date=date(2020, 1, 1)):
        return Copy.objects.create(
            book=self.book, hall=self.hall, inventory_number=number, acquired_date=acquired_date
        )

    def create_reader(self, passport, birth_date, education="higher"):
        return Reader.objects.create(
            last_name="Иванов", first_name="Иван", passport=passport, birth_date=birth_date,
            address="Адрес", phone="1", education=education,
        )

    def register(self, reader, date_start, date_end=None, hall=None):
        return Registration.objects.create(
            reader=reader, hall=hall or self.hall, card_number=f"card-{reader.id}",
            date_start=date_start, date_end=date_end,
        )


class AccessTests(APITestCase):
    def test_token_is_required(self):
        self.assertEqual(self.client.get("/api/books/").status_code, 401)

    def test_signup_login_and_current_user(self):
        data = {"username": "petrov", "password": "strong-pass-2026"}
        self.assertEqual(self.client.post("/auth/users/", data).status_code, 201)

        token = self.client.post("/auth/token/login/", data).data["auth_token"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token}")
        self.assertEqual(self.client.get("/auth/users/me/").data["username"], "petrov")

        self.assertEqual(self.client.post("/auth/token/logout/").status_code, 204)
        self.assertEqual(self.client.get("/api/books/").status_code, 401)


class CrudTests(LibraryTestCase):
    def test_book_crud(self):
        data = {
            "title": "Новая", "authors": [Author.objects.first().id], "publisher": "Питер",
            "year": 2021, "section": "Химия", "cipher": "2",
        }
        response = self.client.post("/api/books/", data)
        self.assertEqual(response.status_code, 201)

        url = f"/api/books/{response.data['id']}/"
        self.assertEqual(self.client.patch(url, {"cipher": "3"}).data["cipher"], "3")
        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_book_detail_has_nested_objects(self):
        response = self.client.get(f"/api/books/{self.book.id}/")
        self.assertEqual(response.data["authors"][0]["full_name"], "Автор")
        self.assertEqual(response.data["copies"][0]["inventory_number"], "1")

    def test_used_hall_is_not_deleted(self):
        self.assertEqual(self.client.delete(f"/api/halls/{self.hall.id}/").status_code, 409)

    def test_copies_in_halls(self):
        self.create_copy("2")
        response = self.client.get(f"/api/books/{self.book.id}/halls/")
        self.assertEqual(response.data, [{"hall": "Первый зал", "copies": 2}])


class OperationTests(LibraryTestCase):
    def test_register_and_move_to_other_hall(self):
        url = f"/api/readers/{self.reader.id}/register/"
        self.assertEqual(self.client.post(url, {"hall": self.hall.id, "card_number": "A1"}).status_code, 201)
        self.assertEqual(self.client.post(url, {"hall": self.other_hall.id, "card_number": "A1"}).status_code, 201)

        active = self.reader.registrations.get(date_end=None)
        self.assertEqual(active.hall, self.other_hall)
        self.assertEqual(self.reader.registrations.count(), 2)

    def test_card_number_of_other_reader(self):
        other = self.create_reader("2", date(1990, 1, 1))
        card_number = self.register(other, self.today).card_number
        data = {"hall": self.hall.id, "card_number": card_number}
        self.assertEqual(self.client.post(f"/api/readers/{self.reader.id}/register/", data).status_code, 400)
        self.assertEqual(self.reader.registrations.count(), 0)

    def test_issue_and_return(self):
        data = {"reader": self.reader.id, "copy": self.copy.id}
        self.assertEqual(self.client.post("/api/issues/", data).status_code, 400)

        self.register(self.reader, self.today)
        response = self.client.post("/api/issues/", data)
        self.assertEqual(response.status_code, 201)
        # пока книга на руках, её нельзя выдать ещё раз, списать, а читателя нельзя выписать
        self.assertEqual(self.client.post("/api/issues/", data).status_code, 400)
        self.assertEqual(self.client.post(f"/api/copies/{self.copy.id}/write_off/").status_code, 400)
        self.assertEqual(self.client.post(f"/api/readers/{self.reader.id}/leave/").status_code, 400)

        self.assertEqual(self.client.patch(f"/api/issues/{response.data['id']}/", {}).status_code, 405)

        url = f"/api/issues/{response.data['id']}/return_book/"
        self.assertEqual(self.client.post(url).data["return_date"], str(self.today))
        self.assertEqual(self.client.post(url).status_code, 400)
        self.assertEqual(self.client.post(f"/api/readers/{self.reader.id}/leave/").status_code, 200)

    def test_written_off_copy_is_not_issued(self):
        self.register(self.reader, self.today)
        self.assertEqual(self.client.post(f"/api/copies/{self.copy.id}/write_off/").status_code, 200)
        data = {"reader": self.reader.id, "copy": self.copy.id}
        self.assertEqual(self.client.post("/api/issues/", data).status_code, 400)

    def test_exclude_expired(self):
        other = self.create_reader("2", date(1990, 1, 1))
        self.register(self.reader, self.today - timedelta(days=366))
        self.register(other, self.today - timedelta(days=365))
        self.assertEqual(self.client.post("/api/readers/exclude_expired/").data, {"excluded": 1})
        self.assertTrue(other.registrations.filter(date_end=None).exists())


class ReportTests(LibraryTestCase):
    def test_reader_books(self):
        Issue.objects.create(reader=self.reader, copy=self.copy, return_date=self.today)
        url = f"/api/reports/reader-books/{self.reader.id}/"
        self.assertEqual(self.client.get(url).data["books"], [])
        Issue.objects.create(reader=self.reader, copy=self.copy)
        self.assertEqual(self.client.get(url).data["books"][0]["title"], "Книга")

    def test_long_issues(self):
        Issue.objects.create(reader=self.reader, copy=self.copy, issue_date=self.today - timedelta(days=31))
        Issue.objects.create(reader=self.reader, copy=self.create_copy("2"), issue_date=self.today)
        response = self.client.get("/api/reports/long-issues/")
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["copy"]["id"], self.copy.id)

    def test_rare_books_ignore_written_off_copies(self):
        Issue.objects.create(reader=self.reader, copy=self.copy)
        self.create_copy("2")
        third = self.create_copy("3")
        self.assertEqual(self.client.get("/api/reports/rare-books/").data, [])

        third.written_off_date = self.today
        third.save()
        self.assertEqual(self.client.get("/api/reports/rare-books/").data[0]["copies_count"], 2)

    def test_readers_statistics(self):
        young = self.create_reader("2", self.today - timedelta(days=365 * 19), "secondary")
        self.create_reader("3", self.today - timedelta(days=365 * 10), "primary")  # не записан
        self.register(self.reader, self.today)
        self.register(young, self.today)

        self.assertEqual(self.client.get("/api/reports/young-readers/").data, {"count": 1})
        self.assertEqual(
            self.client.get("/api/reports/education/").data,
            {"total": 2, "primary": 0.0, "secondary": 50.0, "higher": 50.0, "degree": 0.0},
        )

    def test_month_report(self):
        other = self.create_reader("2", date(1990, 1, 1))
        self.register(self.reader, date(2024, 1, 10), date(2024, 2, 5))
        self.register(self.reader, date(2024, 2, 5), hall=self.other_hall)
        self.register(other, date(2024, 1, 10), date(2024, 2, 7))
        self.register(other, date(2024, 2, 7))
        self.register(self.create_reader("3", date(1990, 1, 1)), date(2024, 2, 29))
        self.create_copy("2", date(2024, 2, 10))

        data = self.client.get("/api/reports/month/?year=2024&month=2").data
        self.assertEqual(len(data["days"]), 29)
        self.assertEqual(data["days"][3]["halls"][0], {"hall": "Первый зал", "books": 1, "readers": 2})
        self.assertEqual(data["days"][4]["halls"][1], {"hall": "Второй зал", "books": 0, "readers": 1})
        self.assertEqual(data["days"][28]["total"], {"books": 2, "readers": 3})
        # переход считается записью в зал, перерегистрация в том же зале не считается
        self.assertEqual(data["new_readers"], {
            "halls": [{"hall": "Первый зал", "count": 1}, {"hall": "Второй зал", "count": 1}],
            "total": 1,
        })

    def test_wrong_month(self):
        self.assertEqual(self.client.get("/api/reports/month/?year=2024&month=13").status_code, 400)
