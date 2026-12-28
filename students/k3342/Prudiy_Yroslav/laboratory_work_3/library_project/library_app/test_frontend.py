from rest_framework.test import APITestCase


class VueClientTests(APITestCase):
    def test_preflight(self):
        for origin in ("http://localhost:5173", "http://127.0.0.1:5173"):
            response = self.client.options(
                "/api/books/", HTTP_ORIGIN=origin,
                HTTP_ACCESS_CONTROL_REQUEST_METHOD="POST",
                HTTP_ACCESS_CONTROL_REQUEST_HEADERS="authorization,content-type",
            )
            self.assertEqual(response["Access-Control-Allow-Origin"], origin)
            self.assertIn("authorization", response["Access-Control-Allow-Headers"])
            self.assertIn("POST", response["Access-Control-Allow-Methods"])
        response = self.client.get("/api/books/", HTTP_ORIGIN="https://example.org")
        self.assertNotIn("Access-Control-Allow-Origin", response)
        self.assertEqual(response.status_code, 401)

    def test_account(self):
        credentials = {"username": "worker", "password": "Sample-password_592!"}
        origin = "http://localhost:5173"
        created = self.client.post("/auth/users/", credentials, format="json", HTTP_ORIGIN=origin)
        self.assertEqual(created.status_code, 201)
        self.assertEqual(created["Access-Control-Allow-Origin"], origin)
        token = self.client.post("/auth/token/login/", credentials, format="json").data["auth_token"]
        self.client.credentials(HTTP_AUTHORIZATION="Token " + token)
        me = "/auth/users/me/"
        updated = self.client.patch(me, {"email": "worker@example.org"}, format="json")
        self.assertEqual(updated.data["email"], "worker@example.org")
        for field, new in (("username", "assistant2"), ("password", "Second-password_734!")):
            result = self.client.post(
                "/auth/users/set_" + field + "/",
                {"current_password": credentials["password"], "new_" + field: new},
                format="json",
            )
            self.assertEqual(result.status_code, 204, result.data)
            credentials[field] = new
        self.assertEqual(self.client.post("/auth/token/logout/").status_code, 204)
        self.client.credentials()
        self.assertEqual(self.client.post("/auth/token/login/", credentials, format="json").status_code, 200)
