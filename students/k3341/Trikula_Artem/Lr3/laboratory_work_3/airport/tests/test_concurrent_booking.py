"""Проверка бронирования места конкурентными запросами"""

from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from django.db import close_old_connections, connection
from django.test import TransactionTestCase
from rest_framework.test import APIClient

from .. import models
from .fixtures import AirportData


class ConcurrentBookingTests(AirportData, TransactionTestCase):
    """Проверяет согласованность записей при параллельной работе клиентов"""

    def test_one_seat_can_be_booked_only_once(self):
        """Проверяет, что из двух одновременных запросов одно место получает только один"""
        barrier = Barrier(2, timeout=10)
        payload = self.ticket_payload(seat=self.seat.pk)

        def book():
            """Отправляет запрос бронирования после синхронизации потоков

            :return: Код статуса ответа API
            :rtype: int
            """
            try:
                barrier.wait()
                return (
                    APIClient()
                    .post(self.endpoint("tickets/"), payload, format="json")
                    .status_code
                )
            finally:
                connection.close()
                close_old_connections()

        with ThreadPoolExecutor(max_workers=2) as pool:
            responses = [pool.submit(book) for _ in range(2)]
            self.assertEqual(
                sorted(future.result(timeout=15) for future in responses), [201, 400]
            )
        self.assertEqual(models.Ticket.objects.filter(seat=self.seat).count(), 1)
