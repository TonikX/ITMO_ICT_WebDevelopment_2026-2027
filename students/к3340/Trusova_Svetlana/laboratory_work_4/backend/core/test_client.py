from secrets import token_urlsafe

from django.contrib.auth.models import User
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase


class ClientTests(APITestCase):
    def setUp(self):
        self.password = token_urlsafe(24)
        self.user = User.objects.create_user(username="tester", password=self.password)
        self.token = Token.objects.create(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION="Token " + self.token.key)

    def test_profile_cannot_grant_role(self):
        response = self.client.patch("/auth/users/me/", {
            "first_name": "Ирина", "roles": ["dean"], "is_superuser": True,
        }, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["roles"], [])
        self.user.refresh_from_db()
        self.assertEqual(self.user.first_name, "Ирина")
        self.assertFalse(self.user.is_superuser)
        self.assertEqual(self.client.get("/api/students/").status_code, 403)

    def test_change_password(self):
        path = "/auth/users/set_password/"
        data = {"current_password": self.password + "x", "new_password": token_urlsafe(24)}
        self.assertEqual(self.client.post(path, data, format="json").status_code, 400)
        data["current_password"] = self.password
        self.assertEqual(self.client.post(path, data, format="json").status_code, 204)
        self.assertEqual(self.client.get("/auth/users/me/").status_code, 401)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(data["new_password"]))

    def test_preflight(self):
        for origin, allowed in [("http://127.0.0.1:5173", True),
                                ("http://localhost:5173", True),
                                ("http://localhost:9999", False)]:
            response = self.client.options("/auth/users/me/", HTTP_ORIGIN=origin,
                HTTP_ACCESS_CONTROL_REQUEST_METHOD="PATCH",
                HTTP_ACCESS_CONTROL_REQUEST_HEADERS="authorization,content-type")
            self.assertEqual(response.get("Access-Control-Allow-Origin"), origin if allowed else None)
            if allowed:
                self.assertIn("PATCH", response["Access-Control-Allow-Methods"])
