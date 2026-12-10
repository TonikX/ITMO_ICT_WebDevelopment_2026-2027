from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier

from django.db import IntegrityError, close_old_connections, connection, transaction
from django.test import TransactionTestCase
from django.utils import timezone
from rest_framework.test import APIClient, APITestCase

from . import models

API = "/api/airport/"


class AirportData:
    def setUp(self):
        super().setUp()
        now = timezone.now()
        self.now = now
        self.today = timezone.localdate(now)
        self.company = models.Company.objects.create(
            name="Владелец", short_name="В", inn="1000000000"
        )
        self.carrier = models.Company.objects.create(
            name="Перевозчик", short_name="П", inn="2000000000"
        )
        airports = [
            models.Airport.objects.create(
                company=self.company,
                name=city,
                city=city,
                country="Россия",
                timezone="Europe/Moscow",
                latitude=60,
                longitude=30,
            )
            for city in ("Петербург", "Москва")
        ]
        self.route = models.Route.objects.create(
            origin=airports[0],
            destination=airports[1],
            departure_time=now.time(),
            arrival_time=(now + timedelta(hours=2)).time(),
            valid_from=self.today,
        )
        self.crew = models.Crew.objects.create(name="Экипаж 1")
        self.aircraft_models = [
            models.AircraftModel.objects.create(
                manufacturer="Производитель",
                model=name,
                aircraft_type="реактивный",
                nominal_capacity=12,
                cruise_speed=650,
                description="Учебный борт",
            )
            for name in ("А1", "А2")
        ]
        self.aircraft = [
            models.Aircraft.objects.create(
                tail_number=f"RA-{index}",
                company=self.company,
                model=aircraft_model,
                capacity=10,
                aircraft_type="реактивный",
                speed=650,
            )
            for index, aircraft_model in enumerate(self.aircraft_models, start=1)
        ]
        self.flight = self.make_flight("A1", self.aircraft[0])
        self.seat = models.FlightSeat.objects.create(
            flight=self.flight, seat_class="economy", row=1, label="1A", base_price=100
        )
        passenger = models.Passenger.objects.create(
            full_name="Учебный пассажир", age=29
        )
        self.passport = models.PassengerPassport.objects.create(
            passenger=passenger,
            series="00",
            number="000001",
            issued_on=self.today,
            issued_by="Учебный орган",
        )
        office = models.TicketOffice.objects.create(
            office_number="1", address="Вокзальная, 1"
        )
        self.order = models.BookingOrder.objects.create(
            office=office, booked_at=now, paid_at=now, payment_status="paid"
        )

    def make_flight(self, number, aircraft, flown=True):
        return models.Flight.objects.create(
            flight_number=number,
            route=self.route,
            aircraft=aircraft,
            company=self.company,
            crew=self.crew,
            planned_departure=self.now,
            planned_arrival=self.now + timedelta(hours=2),
            actual_departure=self.now if flown else None,
        )

    def ticket_payload(self, **overrides):
        return {
            "flight": self.flight.pk,
            "order": self.order.pk,
            "passenger_passport": self.passport.pk,
            "price": "120.00",
            **overrides,
        }

    def endpoint(self, url):
        return API + url


class OperationsTests(AirportData, APITestCase):
    def test_router_and_nested_objects(self):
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

    def test_cross_resource_database_constraints(self):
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

    def test_cancel_releases_seat_and_changes_load(self):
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

    def test_analytics_ties_repairs_and_fleet(self):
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


class ConcurrentBookingTests(AirportData, TransactionTestCase):
    def test_one_seat_can_be_booked_only_once(self):
        barrier = Barrier(2, timeout=10)
        payload = self.ticket_payload(seat=self.seat.pk)

        def book():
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
