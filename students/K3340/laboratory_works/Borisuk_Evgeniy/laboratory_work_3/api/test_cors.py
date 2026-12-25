"""Checks for the local frontend CORS policy."""

from django.test import SimpleTestCase


class CorsTests(SimpleTestCase):
    def test_allowed_origins_receive_preflight_headers(self):
        for origin in ("http://localhost:5173", "http://127.0.0.1:5173"):
            with self.subTest(origin=origin):
                response = self.client.options(
                    "/api/", HTTP_ORIGIN=origin,
                    HTTP_ACCESS_CONTROL_REQUEST_METHOD="POST",
                )
                self.assertEqual(response.headers.get("access-control-allow-origin"), origin)

    def test_other_origin_is_not_allowed(self):
        response = self.client.options(
            "/api/", HTTP_ORIGIN="http://example.com",
            HTTP_ACCESS_CONTROL_REQUEST_METHOD="POST",
        )
        self.assertNotIn("access-control-allow-origin", response.headers)
