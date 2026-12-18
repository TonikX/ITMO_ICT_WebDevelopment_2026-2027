"""Проверки аналитики загрузки, ремонта и флота"""

from datetime import timedelta

from rest_framework.test import APITestCase

from .. import models
from .fixtures import AirportData


class AnalyticsTests(AirportData, APITestCase):
    """Проверяет правила группировки и фильтрации в аналитических ответах"""

    def test_analytics_ties_repairs_and_fleet(self):
        """Проверяет равенство лидеров по числу вылетов, подсчёт ремонтов и группировку флота"""
        self.make_flight("A2", self.aircraft[1])
        self.make_flight("A3", self.aircraft[0], flown=False)
        path = self.endpoint(f"analytics/routes/{self.route.pk}/most-flown-models/")
        self.assertEqual(
            [
                (row["model_id"], row["flight_count"])
                for row in self.client.get(path).json()["models"]
            ],
            [(model.pk, 1) for model in self.aircraft_models],
        )
        for days in (1, 2):
            models.AircraftRepair.objects.create(
                aircraft=self.aircraft[0], started_at=self.now - timedelta(days=days)
            )
        models.AircraftRepair.objects.create(
            aircraft=self.aircraft[1], started_at=self.now + timedelta(days=1)
        )
        models.AircraftRepair.objects.create(
            aircraft=self.aircraft[1],
            started_at=self.now - timedelta(days=2),
            finished_at=self.now - timedelta(days=1),
        )
        self.assertEqual(
            self.client.get(self.endpoint("analytics/aircraft-under-repair/")).json()[
                "count"
            ],
            1,
        )
        models.Aircraft.objects.create(
            tail_number="RA-3",
            company=self.company,
            aircraft_type="реактивный",
            speed=650,
        )
        path = self.endpoint(f"reports/companies/{self.company.pk}/fleet/")
        report = self.client.get(path).json()
        self.assertEqual(report["total"], 3)
        self.assertEqual([row["count"] for row in report["models"]], [1, 1, 1])
        self.assertIsNone(report["models"][-1]["model_id"])

    def test_load_skips_unpaid_and_unknown_capacity(self):
        """Проверяет исключение неоплаченных билетов и рейсов без положительной вместимости"""
        self.order.paid_at = None
        self.order.save(update_fields=["paid_at"])
        models.Ticket.objects.create(
            flight=self.flight,
            order=self.order,
            passenger_passport=self.passport,
            price=120,
        )
        below = self.endpoint("analytics/routes/below-load/")
        self.assertEqual(
            self.client.get(below, {"percent": 1}).json()["route_ids"], [self.route.pk]
        )
        self.assertEqual(self.client.get(below, {"percent": 101}).status_code, 400)
        for capacity in (0, None):
            models.Aircraft.objects.filter(pk=self.aircraft[0].pk).update(
                capacity=capacity
            )
            self.assertEqual(
                self.client.get(below, {"percent": 100}).json()["route_ids"], []
            )
