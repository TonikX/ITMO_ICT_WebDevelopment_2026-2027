from datetime import date, datetime, timedelta
from unittest.mock import patch

from dateutil.relativedelta import relativedelta
from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APITestCase

from library import reports
from library.models import Book, BookCopy, CopyHallPeriod, Loan, Reader, ReaderHallPeriod, ReadingHall


def local(year, month, day, hour=0):
    return timezone.make_aware(datetime(year, month, day, hour))


def reader(n, hall, since, **fields):
    person = Reader.objects.create(
        ticket_number=str(n), passport_number=str(n), first_name="Имя", last_name="Фамилия",
        birth_date=fields.pop("birth_date", date(1990, 1, 1)), address="Дом", phone="000",
        education_level=fields.pop("education_level", "higher"), **fields,
    )
    ReaderHallPeriod.objects.create(reader=person, hall=hall, started_at=since, entry_reason="registration")
    return person


class ReportTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.staff = get_user_model().objects.create_user(username="staff", is_staff=True)
        cls.hall = ReadingHall.objects.create(number="I", name="Первый", capacity=8)
        cls.other = ReadingHall.objects.create(number="II", name="Второй", capacity=5)
        cls.book = Book.objects.create(
            cipher="Б", title="Книга", publisher="Издательство", publication_year=2000, section="Наука"
        )

    def setUp(self):
        self.client.force_authenticate(self.staff)

    def test_leap_month_midnight_moves_and_registrations(self):
        a = reader(1, self.hall, local(2024, 1, 25))
        a.periods.update(ended_at=local(2024, 2, 10))
        a.periods.create(hall=self.other, started_at=local(2024, 2, 10), entry_reason="transfer")
        b = reader(2, self.other, local(2024, 2, 1))
        b.periods.update(ended_at=local(2024, 2, 2, 16))
        b.periods.create(hall=self.other, started_at=local(2024, 2, 29, 23), entry_reason="registration")
        reader(3, self.hall, local(2024, 3, 1))
        copy = BookCopy.objects.create(book=self.book, inventory_number="1")
        copy.periods.create(hall=self.hall, started_at=local(2024, 1, 30),
                            ended_at=local(2024, 2, 10), end_reason="transfer")
        copy.periods.create(hall=self.other, started_at=local(2024, 2, 10),
                            ended_at=local(2024, 2, 29, 21), end_reason="worn")
        Loan.objects.create(reader=a, copy=copy, issued_at=local(2024, 2, 3),
                            closed_at=local(2024, 2, 27), close_reason="returned")
        response = self.client.get("/api/reports/monthly/?month=2024-02")
        self.assertEqual(response.status_code, 200)
        report = response.data
        self.assertEqual(report["registered"], 1)
        self.assertEqual([x["registered"] for x in report["halls"]], [0, 1])
        days = report["days"]
        self.assertEqual(len(days), 29)
        self.assertEqual(days[0]["total"], {"readers": 2, "copies": 1})
        self.assertEqual(days[1]["total"]["readers"], 1)
        self.assertEqual(days[8]["halls"][0], {"hall": self.hall.pk, "readers": 1, "copies": 1})
        self.assertEqual(days[9]["halls"][1], {"hall": self.other.pk, "readers": 1, "copies": 1})
        self.assertEqual(days[-1]["total"], {"readers": 2, "copies": 0})

    def test_current_month_and_invalid_input(self):
        url = "/api/reports/monthly/"
        today = timezone.localdate()
        report = self.client.get(url, {"month": today.strftime("%Y-%m")}).data
        self.assertEqual(report["days"][-1]["date"], today.isoformat())
        self.assertEqual(len(report["days"]), today.day)
        self.assertEqual(report["days"][0]["total"], {"copies": 0, "readers": 0})
        for month in ("invalid", "2024-13", "2024-00", "0000-01", "9999-12", ""):
            with self.subTest(month=month):
                self.assertEqual(self.client.get(url, {"month": month}).status_code, 400)
        self.assertEqual(self.client.get(url).status_code, 400)

    def test_expiry_counts_registration_or_last_renewal_but_not_transfer(self):
        now = local(2026, 3, 31, 15)
        old = now - relativedelta(years=2)
        a = reader(1, self.hall, old)
        a.periods.update(ended_at=now - timedelta(days=1))
        a.periods.create(hall=self.other, started_at=now - timedelta(days=1), entry_reason="transfer")
        reader(2, self.hall, old, last_renewed_at=now - timedelta(days=5))
        reader(3, self.hall, now - relativedelta(years=1))
        reader(4, self.hall, old, last_renewed_at=old + timedelta(days=1))
        rejoined = reader(5, self.hall, old)
        rejoined.periods.update(ended_at=old + timedelta(days=1))
        rejoined.periods.create(hall=self.hall, started_at=now - timedelta(days=2),
                                entry_reason="registration")
        with patch("django.utils.timezone.now", return_value=now):
            rows = self.client.get("/api/readers/expired/").data
            self.assertEqual([r["ticket_number"] for r in rows], ["1", "4"])
            self.assertEqual(self.client.post("/api/readers/exclude-expired/").data["excluded"], 2)
            self.assertEqual(self.client.post("/api/readers/exclude-expired/").data["excluded"], 0)
        self.assertEqual(Reader.objects.count(), 5)
        self.assertEqual(reports.active_readers().count(), 3)

    def test_rare_and_overdue_use_active_stock_and_calendar_month(self):
        now = local(2025, 3, 31, 12)
        cutoff = local(2025, 2, 28, 12)
        a = reader(1, self.hall, local(2025, 1, 1))
        for i in range(3):
            copy = BookCopy.objects.create(book=self.book, inventory_number=str(i))
            copy.periods.create(hall=self.hall, started_at=local(2025, 1, 1))
            if i < 2:
                Loan.objects.create(reader=a, copy=copy, issued_at=cutoff - timedelta(seconds=i))
        self.assertEqual(self.client.get("/api/loans/rare/").data, [])
        CopyHallPeriod.objects.filter(copy=copy).update(ended_at=now, end_reason="worn")
        self.assertEqual(len(self.client.get("/api/loans/rare/").data), 2)
        with patch("django.utils.timezone.now", return_value=now):
            data = self.client.get("/api/loans/overdue/").data
            self.assertEqual([row["inventory_number"] for row in data], ["1"])
            Loan.objects.update(closed_at=now, close_reason="returned")
            self.assertEqual(self.client.get("/api/loans/overdue/").data, [])
            self.assertEqual(self.client.get("/api/loans/rare/").data, [])

    def test_age_and_percentages(self):
        url = "/api/readers/statistics/"
        self.assertEqual(self.client.get(url).data["degree_percent"], 0)
        birthday = timezone.localdate() - relativedelta(years=20)
        start = local(2025, 1, 1)
        reader(1, self.hall, start, birth_date=birthday, has_academic_degree=True)
        reader(2, self.other, start, birth_date=birthday + timedelta(days=1), education_level="secondary")
        reader(3, self.hall, start, education_level="primary").periods.update(ended_at=start + timedelta(days=1))
        self.assertEqual(self.client.get(url).data, {
            "total": 2, "under_20": 1, "degree_percent": 50.0,
            "education_percent": {"primary": 0.0, "secondary": 50.0, "higher": 50.0},
        })
