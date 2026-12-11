"""Проверки ограничений целостности аэропорта"""

from django.db import IntegrityError, transaction
from rest_framework.test import APITestCase

from .. import models
from .fixtures import AirportData


class DatabaseConstraintTests(AirportData, APITestCase):
    """Проверяет запреты на несогласованные связи между ресурсами"""

    def test_cross_resource_database_constraints(self):
        """Проверяет ограничения для мест, паспортов и экипажей, а также проверку времени рейса"""
        other_flight = self.make_flight("A2", self.aircraft[1])
        with self.assertRaises(IntegrityError), transaction.atomic():
            models.Ticket.objects.create(
                flight=other_flight,
                seat=self.seat,
                order=self.order,
                passenger_passport=self.passport,
                price=100,
            )
        employee = models.Employee.objects.create(
            full_name="Работник", age=30, education="Высшее", experience_months=12
        )
        passport = models.EmployeePassport.objects.create(
            employee=employee,
            series="00",
            number="001",
            issued_on=self.today,
            issued_by="Орган",
        )
        other = models.Employee.objects.create(
            full_name="Второй работник",
            age=31,
            education="Высшее",
            experience_months=12,
        )
        with self.assertRaises(IntegrityError), transaction.atomic():
            models.Employee.objects.filter(pk=other.pk).update(
                selected_passport=passport
            )
        with self.assertRaises(IntegrityError), transaction.atomic():
            models.FlightCrew.objects.create(
                flight=self.flight, employee=other, crew=self.crew
            )
        response = self.client.patch(
            self.endpoint("flights/A1/"),
            {"actual_departure": None, "actual_arrival": self.now},
            format="json",
        )
        self.assertEqual(response.status_code, 400, response.data)
