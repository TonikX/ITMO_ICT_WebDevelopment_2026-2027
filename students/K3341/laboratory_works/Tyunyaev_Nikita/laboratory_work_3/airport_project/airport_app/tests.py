from django.core.management import call_command
from rest_framework import status
from rest_framework.test import APITestCase

from airport_app.models import Airline, Employee, Flight, Route


class AirportAPITestCase(APITestCase):
    def setUp(self):
        call_command("init_airport_data")
        self.owner_airline = Airline.objects.get(is_owner=True)
        self.route_mow = Route.objects.get(code="LED-SVO")

    def test_djoser_registration_token_and_me(self):
        reg_resp = self.client.post(
            "/auth/users/",
            {
                "username": "new_dispatcher",
                "password": "StrongPassword123!",
                "email": "new@airport.local",
                "role": "dispatcher",
                "department": "ЦУП",
            },
            format="json",
        )
        self.assertEqual(reg_resp.status_code, status.HTTP_201_CREATED)

        login_resp = self.client.post(
            "/auth/token/login/",
            {"username": "new_dispatcher", "password": "StrongPassword123!"},
            format="json",
        )
        self.assertEqual(login_resp.status_code, status.HTTP_200_OK)
        token = login_resp.data["auth_token"]

        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token}")
        me_resp = self.client.get("/auth/users/me/")
        self.assertEqual(me_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(me_resp.data["username"], "new_dispatcher")
        self.assertEqual(me_resp.data["department"], "ЦУП")

        logout_resp = self.client.post("/auth/token/logout/")
        self.assertEqual(logout_resp.status_code, status.HTTP_204_NO_CONTENT)

    def test_employee_hire_fire_and_permissions(self):
        active_emp = Employee.objects.filter(is_employed=True).first()
        # Без авторизации запись запрещена
        unauth_resp = self.client.post(f"/api/employees/{active_emp.id}/fire/")
        self.assertEqual(unauth_resp.status_code, status.HTTP_401_UNAUTHORIZED)

        login_resp = self.client.post(
            "/auth/token/login/",
            {"username": "dispatcher", "password": "password123"},
            format="json",
        )
        token = login_resp.data["auth_token"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token}")

        fire_resp = self.client.post(f"/api/employees/{active_emp.id}/fire/", format="json")
        self.assertEqual(fire_resp.status_code, status.HTTP_200_OK)
        self.assertFalse(fire_resp.data["is_employed"])

        hire_resp = self.client.post(f"/api/employees/{active_emp.id}/hire/", format="json")
        self.assertEqual(hire_resp.status_code, status.HTTP_200_OK)
        self.assertTrue(hire_resp.data["is_employed"])

    def test_nested_endpoints_1n_and_m2m(self):
        # 1:N - Авиакомпании с самолётами и сотрудниками
        airlines_resp = self.client.get("/api/airlines/nested/")
        self.assertEqual(airlines_resp.status_code, status.HTTP_200_OK)
        self.assertTrue(len(airlines_resp.data["results"][0]["aircrafts"]) > 0)
        self.assertTrue(len(airlines_resp.data["results"][0]["employees"]) > 0)

        # 1:N - Рейс с транзитными посадками
        flight_with_transit = Flight.objects.get(flight_number="SU-500")
        flight_detail_resp = self.client.get(f"/api/flights/{flight_with_transit.id}/nested/")
        self.assertEqual(flight_detail_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(len(flight_detail_resp.data["transit_stops"]), 1)
        self.assertEqual(flight_detail_resp.data["transit_stops"][0]["city"], "Новосибирск (Толмачёво)")

        # M2M - Маршруты с допустимыми типами самолётов
        routes_resp = self.client.get("/api/routes/nested/")
        self.assertEqual(routes_resp.status_code, status.HTTP_200_OK)
        self.assertTrue(len(routes_resp.data["results"][0]["allowed_aircraft_types"]) > 0)

        # M2M - Экипажи с членами экипажа
        crews_resp = self.client.get("/api/crews/nested/")
        self.assertEqual(crews_resp.status_code, status.HTTP_200_OK)
        self.assertTrue(len(crews_resp.data["results"][0]["crew_memberships"]) > 0)

    def test_analytics_and_report_endpoints(self):
        # 1. Самая частая марка самолёта на маршруте LED-SVO (Boeing 737-800 — 2 рейса из 3)
        r1 = self.client.get(f"/api/analytics/most-frequent-aircraft-type/?route_id={self.route_mow.id}")
        self.assertEqual(r1.status_code, status.HTTP_200_OK)
        self.assertEqual(r1.data["most_frequent_aircraft_type"]["aircraft_type_name"], "Boeing 737-800")
        self.assertEqual(r1.data["most_frequent_aircraft_type"]["flights_count"], 2)

        # 2. Маршруты с рейсами, заполненными менее чем на 50% (LED-AER 33.3%, LED-KZN 35.7%)
        r2 = self.client.get("/api/analytics/underfilled-routes/?percent=50")
        self.assertEqual(r2.status_code, status.HTTP_200_OK)
        self.assertEqual(r2.data["routes_count"], 2)

        # 3. Наличие свободных мест на рейсах NW-101 (есть) и NW-103 (нет)
        f_free = Flight.objects.get(flight_number="NW-101")
        f_full = Flight.objects.get(flight_number="NW-103")
        r3_free = self.client.get(f"/api/analytics/flight-seats/{f_free.id}/")
        r3_full = self.client.get(f"/api/analytics/flight-seats/{f_full.id}/")
        self.assertEqual(r3_free.status_code, status.HTTP_200_OK)
        self.assertTrue(r3_free.data["has_available_seats"])
        self.assertEqual(r3_free.data["available_seats"], 19)
        self.assertFalse(r3_full.data["has_available_seats"])
        self.assertEqual(r3_full.data["available_seats"], 0)

        # 4. Количество самолётов в ремонте (2: RA-73002 и RA-89100)
        r4 = self.client.get("/api/analytics/aircrafts-in-repair/")
        self.assertEqual(r4.status_code, status.HTTP_200_OK)
        self.assertEqual(r4.data["in_repair_count"], 2)

        # 5. Количество работников компании-авиаперевозчика
        r5 = self.client.get(f"/api/analytics/airline-employees-count/?airline_id={self.owner_airline.id}")
        self.assertEqual(r5.status_code, status.HTTP_200_OK)
        self.assertEqual(r5.data["airlines"][0]["active_employees_count"], 4)
        self.assertEqual(r5.data["airlines"][0]["fired_employees_count"], 1)
        self.assertEqual(r5.data["airlines"][0]["total_employees_count"], 5)

        # 6. Отчёт о бортах компании-владельца по маркам
        r6 = self.client.get("/api/analytics/owner-fleet-report/")
        self.assertEqual(r6.status_code, status.HTTP_200_OK)
        self.assertEqual(r6.data["total_aircrafts"], 4)
        self.assertEqual(r6.data["total_in_repair"], 1)
        self.assertEqual(len(r6.data["fleet_by_type"]), 3)

    def test_flight_tickets_validation_and_schema(self):
        login_resp = self.client.post(
            "/auth/token/login/",
            {"username": "admin", "password": "admin123"},
            format="json",
        )
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {login_resp.data['auth_token']}")

        flight = Flight.objects.get(flight_number="NW-101")
        bad_resp = self.client.patch(
            f"/api/flights/{flight.id}/",
            {"tickets_sold": 9999},
            format="json",
        )
        self.assertEqual(bad_resp.status_code, status.HTTP_400_BAD_REQUEST)

        schema_resp = self.client.get("/api/schema/")
        self.assertEqual(schema_resp.status_code, status.HTTP_200_OK)
