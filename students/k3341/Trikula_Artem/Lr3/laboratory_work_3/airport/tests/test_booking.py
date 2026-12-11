"""Проверки отмены бронирования и освобождения мест"""

from rest_framework.test import APITestCase

from .fixtures import AirportData


class BookingTests(AirportData, APITestCase):
    """Проверяет влияние бронирования и отмены на доступность мест"""

    def test_cancel_releases_seat_and_changes_load(self):
        """Проверяет освобождение места и изменение расчётной загрузки после отмены билета"""
        endpoint = self.endpoint("tickets/")
        response = self.client.post(
            endpoint, self.ticket_payload(seat=self.seat.pk), format="json"
        )
        self.assertEqual(response.status_code, 201, response.data)
        ticket_id = response.json()["ticket_id"]
        free = self.endpoint("analytics/flights/A1/free-seats/")
        below = self.endpoint("analytics/routes/below-load/")
        self.assertEqual(self.client.get(free).json()["count"], 0)
        self.assertEqual(
            self.client.get(below, {"percent": 10}).json()["route_ids"], []
        )
        self.assertEqual(
            self.client.get(below, {"percent": 11}).json()["route_ids"], [self.route.pk]
        )
        self.assertEqual(
            self.client.post(
                endpoint, self.ticket_payload(seat=self.seat.pk), format="json"
            ).status_code,
            400,
        )
        response = self.client.post(endpoint + f"{ticket_id}/cancel/")
        self.assertEqual(response.status_code, 200, response.data)
        self.assertIsNone(response.json()["seat"])
        self.assertIsNotNone(response.json()["cancelled_at"])
        self.assertEqual(self.client.get(free).json()["count"], 1)
        self.assertEqual(
            self.client.get(below, {"percent": 10}).json()["route_ids"], [self.route.pk]
        )
