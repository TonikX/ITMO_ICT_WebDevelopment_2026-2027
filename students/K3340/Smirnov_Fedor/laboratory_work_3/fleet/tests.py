from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase


class DispatcherAPITests(APITestCase):
    fixtures = ["fleet_demo"]

    def setUp(self):
        self.user = get_user_model().objects.create_user("dispatcher", password="Example123!", is_staff=True)
        self.client.force_authenticate(self.user)

    def test_registration_login_profile_logout(self):
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get("/api/drivers/").status_code, 401)
        account = {"username": "reader", "password": "Registration123!"}
        self.assertEqual(self.client.post("/auth/users/", account).status_code, 201)
        token = self.client.post("/auth/token/login/", account).data["auth_token"]
        self.client.credentials(HTTP_AUTHORIZATION="Token " + token)
        self.assertEqual(self.client.get("/auth/users/me/").data["username"], "reader")
        self.assertEqual(self.client.get("/api/drivers/").status_code, 403)
        self.assertEqual(self.client.post("/auth/token/logout/").status_code, 204)
        self.assertEqual(self.client.get("/auth/users/me/").status_code, 401)

    def test_collections_and_nested_details(self):
        for resource in ["classes", "rates", "bus-types", "buses", "routes", "drivers", "shifts", "absences"]:
            self.assertEqual(self.client.get(f"/api/{resource}/").status_code, 200, resource)
            self.assertEqual(self.client.get(f"/api/{resource}/1/").status_code, 200, resource)
        self.assertEqual(len(self.client.get("/api/bus-types/1/").data["buses"]), 2)
        nested = self.client.get("/api/routes/1/").data["scheduled_buses"]
        self.assertEqual({row["bus_id"] for row in nested}, {1, 2, 3})
        self.assertEqual(self.client.get("/api/drivers/1/").data["salary"], "85000.00")

    def test_crud_and_protection(self):
        path = "/api/bus-types/"
        item = self.client.post(path, {"name": "Учебный", "capacity": 40}, format="json")
        self.assertEqual(item.status_code, 201)
        url = f"{path}{item.data['bus_type_id']}/"
        self.assertEqual(self.client.put(url, {"name": "Новый", "capacity": 50}, format="json").status_code, 200)
        self.assertEqual(self.client.patch(url, {"capacity": 45}, format="json").data["capacity"], 45)
        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(self.client.delete("/api/bus-types/1/").status_code, 409)
        self.assertEqual(self.client.delete("/api/shifts/4/").status_code, 409)

    def test_dispatcher_queries(self):
        self.assertEqual(len(self.client.get("/api/reports/route-hours/").json()), 2)
        self.assertEqual(self.client.get("/api/reports/route-duration/").data["total_duration_minutes"], 75)
        self.assertEqual(self.client.get("/api/reports/absences/?date=2026-12-08").data[0]["reason"], "breakdown")
        self.assertEqual(self.client.get("/api/reports/absences/?date=2026-12-09").data[0]["reason"], "no_driver")
        self.assertEqual(self.client.get("/api/reports/absences/").status_code, 400)
        self.assertEqual(self.client.get("/api/reports/fleet/?date=bad").status_code, 400)
        self.assertEqual(self.client.get("/api/reports/fleet/?date=2026-12-07").data["total_duration_minutes"], 75)
        self.assertEqual([row["drivers"] for row in self.client.get("/api/reports/driver-classes/").data], [1, 1, 1])

    def test_plan_and_record_replacements(self):
        shift = {"date": "2026-12-10", "shift_number": 1, "route": 1, "planned_driver": 1, "planned_bus": 1}
        created = self.client.post("/api/shifts/", shift, format="json")
        self.assertEqual(created.status_code, 201, created.data)
        self.assertEqual(created.data["result"], "planned")
        url = f"/api/shifts/{created.data['schedule_id']}/"
        self.assertEqual(self.client.post("/api/shifts/", shift).status_code, 400)
        self.assertEqual(self.client.patch(url, {"result": "operated"}, format="json").status_code, 400)
        changed = self.client.patch(url, {"result": "operated", "actual_driver": 3, "actual_bus": 2}, format="json")
        self.assertEqual(changed.status_code, 200, changed.data)
        self.assertEqual(changed.data["planned_driver"], 1)
        self.assertEqual(changed.data["planned_bus"], 1)
        self.assertEqual(self.client.patch(url, {"result": "cancelled"}, format="json").status_code, 400)
        self.assertEqual(self.client.get("/api/drivers/1/").data["bus"], 1)

    def test_absence_with_replacement_driver(self):
        url = "/api/shifts/7/"
        self.client.patch(url, {"result": "operated", "actual_bus": 2, "actual_driver": 2}, format="json")
        self.assertEqual(self.client.get("/api/reports/absences/?date=2026-12-09").data, [])
        self.assertEqual(self.client.get("/api/absences/2/").data["driver"], 3)

    def test_invalid_partial_updates(self):
        for url, data in [
            ("routes/1", {"closes_at": "04:00"}), ("absences/2", {"driver": None}),
            ("buses/1", {"retired_on": "2026-12-08"}), ("shifts/1", {"date": "2000-01-01"}),
            ("drivers/1", {"issued_on": "1998-01-01"}), ("drivers/1", {"passport_series": "12a4"}),
        ]:
            with self.subTest(url=url):
                self.assertEqual(self.client.patch(f"/api/{url}/", data, format="json").status_code, 400)

    def test_route_schedule_loaded_in_one_batch(self):
        self.client.patch("/api/shifts/2/", {"actual_driver": 1}, format="json")
        with self.assertNumQueries(3):
            response = self.client.get("/api/routes/1/drivers/")
        self.assertEqual(response.status_code, 200)
        shifts = {driver["employee_number"]: [row["schedule_id"] for row in driver["shifts"]] for driver in response.data}
        self.assertEqual(shifts, {1: [1, 2, 6], 2: [2, 5], 3: [7]})
