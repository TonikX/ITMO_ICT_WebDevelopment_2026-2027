"""Проверки маршрутов CRUD, вложенных ресурсов и допуска экипажа"""

from datetime import timedelta

from rest_framework.test import APITestCase

from .. import models
from .fixtures import AirportData


class AirportAPITests(AirportData, APITestCase):
    """Проверяет получение ресурсов и кадровые операции через API"""

    def test_router_and_nested_objects(self):
        """Проверяет маршрутизацию ресурсов и выдачу связанных объектов"""
        path = self.endpoint("route-aircraft-models/")
        key = {"route": self.route.pk, "model": self.aircraft_models[0].pk}
        response = self.client.post(path, key, format="json")
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(self.client.post(path, key, format="json").status_code, 400)
        detail = path + f"{self.route.pk}/{self.aircraft_models[0].pk}/"
        self.assertEqual(self.client.get(detail).json(), key)
        self.assertEqual(
            self.client.patch(
                detail, {"model": self.aircraft_models[1].pk}
            ).status_code,
            400,
        )
        route = self.client.get(self.endpoint(f"routes/{self.route.pk}/")).json()
        self.assertEqual(
            [row["model_id"] for row in route["allowed_models"]],
            [self.aircraft_models[0].pk],
        )
        flight = self.client.get(self.endpoint("flights/A1/")).json()
        self.assertEqual(flight["stops"], [])
        self.assertEqual([seat["label"] for seat in flight["seats"]], ["1A"])
        for number in (2, 1):
            response = self.client.post(
                self.endpoint("flight-stops/"),
                {
                    "flight": "A1",
                    "stop_number": number,
                    "airport": self.route.origin_id,
                    "arrived_at": self.now + timedelta(minutes=number * 10),
                    "departed_at": self.now + timedelta(minutes=number * 10 + 3),
                },
                format="json",
            )
            self.assertEqual(response.status_code, 201, response.data)
        flight = self.client.get(self.endpoint("flights/A1/")).json()
        self.assertEqual([row["stop_number"] for row in flight["stops"]], [1, 2])
        self.assertEqual(self.client.delete(detail).status_code, 204)
        self.assertEqual(self.client.get(detail).status_code, 404)
        self.assertEqual(
            self.client.delete(
                self.endpoint(f"companies/{self.company.pk}/")
            ).status_code,
            400,
        )

    def test_employment_and_crew_clearance(self):
        """Проверяет трудоустройство, членство в экипаже и изменение допуска к рейсу"""
        employee = models.Employee.objects.create(
            full_name="Учебный сотрудник",
            age=37,
            education="Высшее",
            experience_months=100,
        )
        payload = {
            "employee": employee.pk,
            "company": self.carrier.pk,
            "hired_on": str(self.today),
        }
        response = self.client.post(
            self.endpoint("employments/"), payload, format="json"
        )
        self.assertEqual(response.status_code, 201, response.data)
        employee.refresh_from_db()
        self.assertEqual(employee.company, self.carrier)
        stats = self.endpoint(
            f"analytics/companies/{self.carrier.pk}/active-employees/"
        )
        self.assertEqual(self.client.get(stats).json()["count"], 1)
        hire_url = self.endpoint(
            f"employments/{employee.pk}/{self.carrier.pk}/{self.today}/"
        )
        response = self.client.patch(
            hire_url, {"dismissed_on": str(self.today)}, format="json"
        )
        self.assertEqual(response.status_code, 200, response.data)
        employee.refresh_from_db()
        self.assertIsNone(employee.company)
        self.assertEqual(self.client.get(stats).json()["count"], 0)

        assignment = {"flight": "A1", "employee": employee.pk, "crew": self.crew.pk}
        self.assertEqual(
            self.client.post(self.endpoint("flight-crew/"), assignment).status_code, 400
        )
        models.CrewMember.objects.create(
            crew=self.crew, employee=employee, crew_role="captain"
        )
        response = self.client.post(self.endpoint("flight-crew/"), assignment)
        self.assertEqual(response.status_code, 201, response.data)
        self.assertIsNone(response.json()["cleared_for_flight"])
        assignment_path = self.endpoint(f"flight-crew/A1/{employee.pk}/")
        for value in (False, True):
            response = self.client.patch(
                assignment_path, {"cleared_for_flight": value}, format="json"
            )
            self.assertEqual(response.status_code, 200, response.data)
            self.assertIs(response.json()["cleared_for_flight"], value)
        self.assertEqual(
            self.client.delete(
                self.endpoint(f"crew-members/{self.crew.pk}/{employee.pk}/")
            ).status_code,
            400,
        )
