"""Nested relations, report totals, date boundaries and permissions."""

from datetime import timedelta

from api.tests import NOW, START, ClubAPIBase
from bookings.models import Booking
from club.models import Table


class RelationReportTests(ClubAPIBase):
    def setUp(self):
        super().setUp()
        self.second = Table.objects.create(
            number=2, billiard_type=self.table.billiard_type, tariff=self.table.tariff
        )
        self.period = {
            "date_from": START.date().isoformat(),
            "date_to": (START.date() + timedelta(days=1)).isoformat(),
        }
        self.booking()
        self.booking(start=START + timedelta(hours=1), minutes=60, value="601.01")
        self.booking(start=START + timedelta(days=1), table=self.second, user=self.admin)
        self.booking(
            start=START + timedelta(hours=3),
            user=self.admin,
            status="cancelled",
            cancelled_at=NOW,
        )
        self.booking(start=START - timedelta(days=1))
        self.booking(start=START + timedelta(days=2))

    def booking(self, start=START, minutes=30, table=None, user=None, value="300.51", **extra):
        return Booking.objects.create(
            user=user or self.user,
            table=table or self.table,
            tariff=self.table.tariff,
            starts_at=start,
            ends_at=start + timedelta(minutes=minutes),
            total_price=value,
            **extra,
        )

    def report(self, name, **params):
        response = self.staff.get(f"/api/reports/{name}/", self.period | params)
        self.assertEqual(response.status_code, 200, response.data)
        return response.json()

    def test_one_to_many_tables_and_many_to_many_unique_clients(self):
        Table.objects.filter(pk=self.second.pk).update(is_active=False)
        url = f"/api/billiard-types/{self.table.billiard_type_id}/tables/"
        self.assertEqual(len(self.staff.get(url).data["tables"]), 2)
        self.assertEqual([row["id"] for row in self.guest.get(url).data["tables"]], [self.table.pk])
        response = self.staff.get(f"/api/tables/{self.table.pk}/clients/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            [row["id"] for row in response.data["clients"]], [self.user.pk, self.admin.pk]
        )
        self.assertEqual(
            set(response.data["clients"][0]), {"id", "username", "first_name", "last_name"}
        )
        self.assertEqual(list(self.user.tables.distinct()), [self.table])

    def test_clients_and_reports_are_private(self):
        urls = [f"/api/tables/{self.table.pk}/clients/"]
        urls += [f"/api/reports/{name}/" for name in ["summary", "tables", "days", "clients"]]
        for client, status in [(self.guest, 401), (self.client, 403)]:
            for url in urls:
                self.assertEqual(client.get(url, self.period).status_code, status)

    def test_four_reports_exclude_cancelled_values_and_outside_dates(self):
        summary = self.report("summary")
        self.assertEqual(summary["booking_count"], 3)
        self.assertEqual(summary["booking_value"], "1202.03")
        self.assertEqual(summary["booked_minutes"], 120)
        self.assertEqual(summary["client_count"], 2)
        self.assertEqual(summary["cancelled_count"], 1)
        for name, key, expected in [
            ("tables", "table_id", [self.table.pk, self.second.pk]),
            ("days", "day", list(self.period.values())),
            ("clients", "user_id", [self.user.pk, self.admin.pk]),
        ]:
            rows = self.report(name)
            self.assertEqual([row[key] for row in rows], expected)
            self.assertEqual([row["booking_count"] for row in rows], [2, 1])
            self.assertEqual([row["booking_value"] for row in rows], ["901.52", "300.51"])
            self.assertEqual([row["booked_minutes"] for row in rows], [90, 30])

    def test_bad_periods_and_empty_reports(self):
        url = "/api/reports/summary/"
        for params in [
            {},
            {"date_from": "bad", "date_to": self.period["date_to"]},
            {"date_from": self.period["date_to"], "date_to": self.period["date_from"]},
        ]:
            self.assertEqual(self.staff.get(url, params).status_code, 400)
        Booking.objects.all().delete()
        summary = self.report("summary")
        self.assertEqual(summary.pop("booking_value"), "0.00")
        self.assertTrue(all(value == 0 for value in summary.values()))
        for name in ["tables", "days", "clients"]:
            self.assertEqual(self.report(name), [])

    def test_period_uses_local_dates_and_excludes_next_midnight(self):
        Booking.objects.all().delete()
        self.booking(start=START.replace(hour=0, minute=30))
        self.booking(start=(START + timedelta(days=1)).replace(hour=0, minute=0))
        days = self.report("days", date_to=self.period["date_from"])
        self.assertEqual([row["day"] for row in days], [self.period["date_from"]])
        self.assertEqual(days[0]["booking_count"], 1)
