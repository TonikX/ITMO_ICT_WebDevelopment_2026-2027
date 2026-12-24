from django.core.management import call_command
from django.utils import timezone
from rest_framework.test import APITestCase
from . import models as m


class ClinicTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_clinic")
        cls.user = m.User.objects.create_user(username="staff", role="staff")
        cls.visit = m.Appointment.objects.filter(payment=None).first()
        cls.doc = cls.visit.contract.doctor
        cls.day = timezone.localdate(cls.visit.visited_at)
        cls.line = cls.visit.appointment_services.first()

    def setUp(self):
        self.client.force_authenticate(self.user)

    def test_registration(self):
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get("/api/patients/").status_code, 401)
        credentials = dict(username="test123", password="demo12345")
        self.assertEqual(
            self.client.post(
                "/auth/users/", dict(**credentials, role="admin")
            ).status_code,
            201,
        )
        token = self.client.post("/auth/token/login/", credentials).data["auth_token"]
        self.client.credentials(HTTP_AUTHORIZATION="Token " + token)
        profile = self.client.patch(
            "/auth/users/me/", dict(email="test@example.org", role="admin")
        )
        self.assertEqual(profile.data["role"], "")
        self.assertEqual(
            self.client.get("/api/analytics/paid-patients/").status_code, 403
        )
        self.assertEqual(self.client.post("/auth/token/logout/").status_code, 204)

    def test_nested(self):
        doc = self.client.get(f"/api/doctors/{self.doc.pk}/").data
        self.assertEqual(len(doc["patients"]), 2)
        self.assertEqual(len(doc["contracts"]), 1)
        self.assertEqual(len(doc["schedules"]), 5)
        spec = self.client.get(
            f"/api/specializations/{self.visit.contract.specialty_id}/"
        ).data
        self.assertEqual(len(spec["contracts"]), 1)

    def query(self, name, **params):
        response = self.client.get(f"/api/analytics/{name}/", params)
        self.assertEqual(response.status_code, 200)
        return response.data

    def test_alphabet(self):
        rows = self.query(f"doctor/{self.doc.pk}/patients")["results"]
        self.assertTrue(rows[0]["patient_name"].startswith("Андреева"))

    def test_ent(self):
        visit = m.Appointment.objects.filter(
            contract__doctor=self.doc, payment__isnull=False
        ).get()
        visit.pk = None
        visit.save()
        self.assertEqual(len(self.query("ent-patients-birth-gt-1987")["results"]), 1)

    def test_hours(self):
        self.assertEqual(
            self.query("doctors-working-on-day", day=1)["working_doctors_count"], 1
        )
        url = f"/api/schedules/{self.doc.pk}-1/"
        self.assertEqual(self.client.patch(url, dict(ends_at="08:00")).status_code, 400)
        self.assertEqual(self.client.patch(url, dict(ends_at="16:00")).status_code, 200)

    def test_counts(self):
        self.assertEqual(self.query("appointments-by-date")[0]["appointments_count"], 2)

    def test_cost(self):
        self.assertEqual(
            self.query("revenue-by-day-and-doctor")[-1]["total_revenue"], 5000
        )

    def test_paid(self):
        self.assertEqual(self.query("paid-patients")["total_paid_patients"], 3)

    def test_report(self):
        report = self.query(
            "doctors-period-report", start_date=self.day, end_date=self.day
        )
        self.assertEqual(report["total_clinic_income"], 2500)
        self.assertEqual(sum(len(d["appointments"]) for d in report["results"]), 2)

    def test_overlap(self):
        data = self.client.get(f"/api/contracts/{self.visit.contract_id}/").data
        data["contract_number"] = "new"
        self.assertEqual(
            self.client.post("/api/contracts/", data, format="json").status_code, 400
        )

    def test_finances(self):
        url = f"/api/appointments/{self.visit.pk}/"
        self.client.patch(
            f"/api/services/{self.line.service_id}/", dict(current_price=900)
        )
        lines = dict(
            appointment_services=[
                dict(service=self.line.service_id, quantity=2, unit_price=1)
            ]
        )
        self.assertEqual(
            self.client.patch(url, lines, format="json").data["total_cost"], "5000.00"
        )
        pay = dict(appointment=self.visit.pk, method="cash")
        self.assertEqual(
            self.client.post(
                "/api/payments/", dict(**pay, paid_at="2020-01-01T10:00")
            ).status_code,
            400,
        )
        self.assertEqual(
            self.client.post(
                "/api/payments/", dict(**pay, expected_total=100)
            ).status_code,
            400,
        )
        self.assertEqual(self.client.post("/api/payments/", pay).status_code, 201)
        self.assertEqual(self.client.patch(url, lines, format="json").status_code, 400)
        self.assertEqual(self.client.delete(url).status_code, 400)
        self.assertEqual(
            self.client.delete(f"/api/payments/{self.visit.pk}/").status_code, 405
        )

    def test_create_visit(self):
        visit = self.visit
        url = "/api/appointments/"
        data = dict(
            patient=visit.patient_id,
            contract=visit.contract_id,
            cabinet=visit.cabinet_id,
            diagnosis=visit.diagnosis_id,
            visited_at=visit.visited_at.isoformat(),
            patient_condition="Стабильное",
            recommendations="Контроль",
            appointment_services=[
                dict(service=self.line.service_id, quantity=2, unit_price="0.01")
            ],
        )
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(response.data["total_cost"], "5000.00")
        self.assertEqual(len(self.client.get(url, {"paid": "true"}).data), 3)
        self.assertEqual(len(self.client.get(url).data), 7)
        data["visited_at"] = "2010-03-10T12:00"
        self.assertEqual(self.client.post(url, data, format="json").status_code, 400)
        data["visited_at"] = visit.visited_at.isoformat()
        m.MedicalService.objects.update(is_active=False)
        self.assertEqual(self.client.post(url, data, format="json").status_code, 400)

    def test_paid_visit_cannot_be_repriced_or_paid_twice(self):
        visit = m.Appointment.objects.filter(payment__isnull=False).first()
        url = f"/api/appointments/{visit.pk}/"
        before = self.client.get(url).data
        service = m.MedicalService.objects.exclude(appointments=visit).first()
        data = {"appointment_services": [{"service": service.pk, "quantity": 5}]}
        self.assertEqual(self.client.patch(url, data, format="json").status_code, 400)
        self.assertEqual(
            self.client.post(
                "/api/payments/", {"appointment": visit.pk, "method": "cash"}
            ).status_code,
            400,
        )
        self.assertEqual(self.client.get(url).data, before)

    def test_doctor_list(self):
        with self.assertNumQueries(1):
            response = self.client.get("/api/doctors/")
        self.assertEqual(len(response.data), 3)
        self.assertNotIn("patients", response.data[0])

    def test_all_rows_in_one_request(self):
        m.Department.objects.bulk_create(
            [m.Department(name=f"Отделение {n}") for n in range(25)]
        )
        rows = self.client.get("/api/departments/").json()
        self.assertIsInstance(rows, list)
        self.assertEqual(len(rows), m.Department.objects.count())

    def test_account_routes(self):
        for action in ("activation", "reset_password", "reset_username"):
            self.assertEqual(
                self.client.post(f"/auth/users/{action}/").status_code, 404
            )
        self.user.set_password("current123")
        self.user.save()
        response = self.client.post(
            "/auth/users/set_password/",
            {"current_password": "current123", "new_password": "replaced123"},
        )
        self.assertEqual(response.status_code, 204)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("replaced123"))

    def test_visit_filters(self):
        filters = {
            "date": self.day.isoformat(),
            "doctor": self.doc.pk,
            "patient": self.visit.patient_id,
            "paid": "false",
        }
        visits = self.client.get("/api/appointments/", filters).data
        self.assertEqual([row["id"] for row in visits], [self.visit.pk])
        filters["paid"] = "true"
        self.assertEqual(len(self.client.get("/api/appointments/", filters).data), 0)

    def test_contract_history(self):
        url = f"/api/contracts/{self.visit.contract_id}/"
        specialty = m.Specialization.objects.exclude(
            pk=self.visit.contract.specialty_id
        ).first()
        self.assertEqual(
            self.client.patch(url, {"specialty": specialty.pk}).status_code, 400
        )
        self.assertEqual(self.client.patch(url, {"terms": "Ставка"}).status_code, 200)

    def test_diagnosis_code(self):
        url = "/api/diagnoses/J03.9/"
        self.assertEqual(self.client.patch(url, {"name": "Тонзиллит"}).status_code, 200)
        self.assertEqual(self.client.patch(url, {"icd10_code": "J04"}).status_code, 400)
        self.assertEqual(self.client.delete(url).status_code, 400)
