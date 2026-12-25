"""The interactive API contract must describe executable requests."""

from django.test import SimpleTestCase, override_settings
from drf_spectacular.validation import validate_schema
from rest_framework.test import APIClient


@override_settings(ALLOWED_HOSTS=["testserver"])
class SchemaTests(SimpleTestCase):
    def test_schema_auth_requests_reports_and_local_swagger(self):
        client = APIClient()
        response = client.get("/api/schema/", HTTP_ACCEPT="application/vnd.oai.openapi+json")
        self.assertEqual(response.status_code, 200)
        schema = response.json()
        validate_schema(schema)
        paths = schema["paths"]
        login = paths["/auth/token/login/"]["post"]
        self.assertIn(
            "auth_token",
            login["responses"]["200"]["content"]["application/json"]["schema"]["properties"],
        )
        self.assertIn("requestBody", paths["/api/bookings/"]["post"])
        self.assertNotIn("requestBody", paths["/api/bookings/{id}/cancel/"]["post"])
        for name in ["summary", "days", "tables", "clients"]:
            report = paths[f"/api/reports/{name}/"]["get"]
            self.assertEqual({p["name"] for p in report["parameters"]}, {"date_from", "date_to"})
            self.assertTrue(all(p["required"] for p in report["parameters"]))
        self.assertIn({}, paths["/api/tables/"]["get"]["security"])
        self.assertEqual(
            schema["components"]["securitySchemes"]["tokenAuth"]["name"], "Authorization"
        )
        page = client.get("/api/docs/")
        self.assertEqual(page.status_code, 200)
        self.assertContains(page, '"validatorUrl": null')
        self.assertContains(page, "/static/drf_spectacular_sidecar/")
