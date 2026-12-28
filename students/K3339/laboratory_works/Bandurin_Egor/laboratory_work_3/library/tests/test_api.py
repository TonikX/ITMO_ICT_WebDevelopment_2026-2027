import secrets
from io import StringIO

from dateutil.relativedelta import relativedelta
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.db import IntegrityError, transaction
from django.utils import timezone
from rest_framework.test import APITestCase

from library.models import Book, BookAuthor, BookCopy, Loan, Reader, ReaderHallPeriod, ReadingHall


class AuthTests(APITestCase):
    def test_registration_login_profile_permissions_logout(self):
        self.assertEqual(self.client.get("/api/readers/").status_code, 401)
        credentials = {"username": "visitor", "password": secrets.token_urlsafe(18)}
        response = self.client.post("/api/auth/users/", {**credentials, "is_staff": True})
        self.assertEqual(response.status_code, 201, response.data)
        self.assertNotIn("password", response.data)
        token = self.client.post("/api/auth/token/login/", credentials).data["auth_token"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token}")
        self.assertEqual(self.client.get("/api/auth/users/me/").data["username"], "visitor")
        self.assertEqual(self.client.get("/api/readers/").status_code, 403)
        self.assertEqual(self.client.post("/api/auth/token/logout/").status_code, 204)
        self.assertEqual(self.client.get("/api/auth/users/me/").status_code, 401)

    def test_profile_and_password_change_revokes_token(self):
        credentials = {"username": "member", "password": secrets.token_urlsafe(18)}
        self.client.post("/api/auth/users/", credentials)
        token = self.client.post("/api/auth/token/login/", credentials).data["auth_token"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token}")
        profile = "/api/auth/users/me/"
        changes = {"email": "member@example.org", "is_staff": True}
        result = self.client.patch(profile, changes, format="json")
        self.assertEqual(result.status_code, 200, result.data)
        self.assertEqual(self.client.get(profile).data["email"], changes["email"])
        self.assertEqual(self.client.get("/api/readers/").status_code, 403)
        new_password = secrets.token_urlsafe(18)
        change = "/api/auth/users/set_password/"
        invalid = {"current_password": secrets.token_urlsafe(18), "new_password": new_password}
        self.assertEqual(self.client.post(change, invalid).status_code, 400)
        valid = {"current_password": credentials["password"], "new_password": new_password}
        self.assertEqual(self.client.post(change, valid).status_code, 204)
        self.assertEqual(self.client.get(profile).status_code, 401)
        self.client.credentials()
        self.assertEqual(self.client.post("/api/auth/token/login/", credentials).status_code, 400)
        credentials["password"] = new_password
        self.assertEqual(self.client.post("/api/auth/token/login/", credentials).status_code, 200)

    def test_swagger_and_schema(self):
        self.assertContains(self.client.get("/api/docs/"), "swagger-ui")
        response = self.client.get("/api/schema/", HTTP_ACCEPT="application/vnd.oai.openapi+json")
        self.assertEqual(response.status_code, 200)
        paths = response.data["paths"]
        self.assertIn("/api/reports/monthly/", paths)
        self.assertIn("/api/readers/{id}/loans/", paths)

    def test_seed_twice_and_check_report(self):
        output = StringIO()
        call_command("seed_demo", stdout=output)
        call_command("seed_demo", stdout=StringIO())
        self.assertEqual(Reader.objects.count(), 4)
        self.assertEqual(BookCopy.objects.count(), 5)
        login = {"username": "librarian", "password": output.getvalue().split()[-1]}
        token = self.client.post("/api/auth/token/login/", login).data["auth_token"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token}")
        month = (timezone.localdate() - relativedelta(months=1)).strftime("%Y-%m")
        report = self.client.get("/api/reports/monthly/", {"month": month}).data
        self.assertEqual(report["registered"], 2)
        self.assertEqual(report["days"][-1]["total"], {"copies": 5, "readers": 4})


class LibraryTests(APITestCase):
    def post(self, url, fields=None, status=200):
        response = self.client.post("/api/" + url, fields or {}, format="json")
        self.assertEqual(response.status_code, status, response.data)
        return response.data

    @classmethod
    def setUpTestData(cls):
        cls.staff = get_user_model().objects.create_user(username="staff", is_staff=True)
        cls.hall = ReadingHall.objects.create(number="1", name="Общий", capacity=12)
        cls.other = ReadingHall.objects.create(number="2", name="Научный", capacity=30)
        cls.book = Book.objects.create(
            cipher="A1", title="Тест", publisher="Издательство", publication_year=2020, section="Наука"
        )

    def setUp(self):
        self.client.force_authenticate(self.staff)
        self.person = {
            "ticket_number": "R1", "passport_number": "P1", "last_name": "Иванова",
            "first_name": "Мария", "birth_date": "2007-01-15", "address": "Дом 1",
            "phone": "+70000000000", "education_level": "secondary", "hall": self.hall.pk,
        }
        self.reader = self.post("readers/", self.person, 201)["id"]
        self.copy = self.post("copies/", {
            "inventory_number": "I1", "book": self.book.pk, "hall": self.hall.pk
        }, 201)["id"]
        self.issue = {"reader": self.reader, "copy": self.copy}

    def test_catalog_crud_nested_relations_and_scopes(self):
        authors = [self.post("authors/", {"full_name": name}, 201)["id"] for name in ("Ильф", "Петров")]
        fields = {"title": "Двенадцать стульев", "publisher": "Азбука", "publication_year": 2018,
                  "section": "Проза", "cipher": "Р-12", "author_ids": authors}
        self.post("books/", {**fields, "author_ids": authors * 2}, 400)
        book = self.post("books/", fields, 201)
        url = f"/api/books/{book['id']}/"
        self.assertEqual(BookAuthor.objects.count(), 2)
        self.assertEqual(self.client.delete(f"/api/authors/{authors[0]}/").status_code, 409)
        self.assertEqual(self.client.patch(url, {"cipher": "Д-12"}).data["cipher"], "Д-12")
        self.assertEqual(self.client.get("/api/books/?search=Петров").data[0]["id"], book["id"])
        self.assertEqual(self.client.put(url, {**fields, "author_ids": authors[:1]}, format="json").status_code, 200)
        self.assertEqual(BookAuthor.objects.count(), 1)
        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertEqual(self.client.delete(f"/api/authors/{authors[0]}/").status_code, 204)
        self.assertEqual(self.client.delete(f"/api/books/{self.book.id}/").status_code, 409)
        self.assertEqual(self.client.delete(f"/api/halls/{self.hall.id}/").status_code, 409)

    def test_validation(self):
        self.post("halls/", {"number": "3", "name": "Малый", "capacity": 0}, 400)
        self.post("readers/", self.person, 400)
        self.post("readers/", {**self.person, "ticket_number": "R2", "passport_number": "P2",
                               "birth_date": "2999-01-01"}, 400)
        self.post("copies/", {"book": self.book.pk, "inventory_number": "I1", "hall": self.other.pk}, 400)
        self.assertEqual(ReaderHallPeriod.objects.count(), 1)

    def test_reader_transfer_leave_rejoin_and_renew(self):
        url = f"readers/{self.reader}/"
        self.post(url + "transfer/", {"hall": self.hall.pk}, 400)
        self.post(url + "transfer/", {"hall": self.other.pk})
        history = self.client.get("/api/" + url + "history/").data
        self.assertEqual(history[0]["ended_at"], history[1]["started_at"])
        self.assertEqual(history[1]["entry_reason"], "transfer")
        self.assertEqual(self.client.patch("/api/" + url, {"ticket_number": "R3"}).status_code, 400)
        self.assertEqual(self.client.patch("/api/" + url, {"address": "Дом 2"}).data["address"], "Дом 2")
        changed = self.post(url + "renew/", {"ticket_number": "R2"})
        self.assertEqual(changed["ticket_number"], "R2")
        self.assertIsNotNone(changed["last_renewed_at"])
        self.post(url + "leave/")
        self.post("loans/", self.issue, 400)
        self.post(url + "rejoin/", {"hall": self.hall.pk})
        self.post(url + "rejoin/", {"hall": self.hall.pk}, 400)
        self.post("loans/", self.issue, 201)

    def test_issue_return_and_repeated_issue(self):
        loan = self.post("loans/", self.issue, 201)
        self.post("loans/", self.issue, 400)
        url = f"/api/readers/{self.reader}/loans/"
        self.assertEqual(self.client.get(url).data[0]["title"], self.book.title)
        self.post(f"copies/{self.copy}/withdraw/", {"reason": "worn"}, 400)
        self.assertEqual(self.post(f"loans/{loan['id']}/return/")["close_reason"], "returned")
        self.post(f"loans/{loan['id']}/return/", status=400)
        self.assertEqual(self.client.get(url).data, [])
        self.post("loans/", self.issue, 201)

    def test_loss_closes_loan_and_stock(self):
        self.post("loans/", self.issue, 201)
        withdrawn = self.post(f"copies/{self.copy}/withdraw/", {"reason": "lost"})
        loan = Loan.objects.get()
        self.assertEqual(loan.close_reason, "lost")
        self.assertEqual(loan.closed_at, BookCopy.objects.get().periods.get().ended_at)
        self.assertEqual(withdrawn["end_reason"], "lost")
        self.post("loans/", self.issue, 400)
        self.post(f"copies/{self.copy}/transfer/", {"hall": self.other.pk}, 400)

    def test_copy_transfer_and_write_off(self):
        url = f"copies/{self.copy}/"
        self.post(url + "transfer/", {"hall": self.other.pk})
        history = self.client.get("/api/" + url + "history/").data
        self.assertEqual(history[0]["ended_at"], history[1]["started_at"])
        detail = self.client.get(f"/api/books/{self.book.id}/").data
        self.assertEqual(detail["copies"][0]["current_hall"], self.other.id)
        self.assertEqual([x["count"] for x in detail["copies_by_hall"]], [0, 1])
        self.post(url + "withdraw/", {"reason": "worn"})
        self.assertIsNone(self.client.get("/api/" + url).data["current_hall"])

    def test_database_guards(self):
        self.post("loans/", self.issue, 201)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Loan.objects.create(reader_id=self.reader, copy_id=self.copy)
        with self.assertRaises(IntegrityError), transaction.atomic():
            ReaderHallPeriod.objects.create(reader_id=self.reader, hall=self.other, entry_reason="transfer")
