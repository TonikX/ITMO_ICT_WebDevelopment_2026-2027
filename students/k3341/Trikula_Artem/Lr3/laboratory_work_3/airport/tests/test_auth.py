"""Проверки регистрации и токенной аутентификации аэропорта"""

from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase


class AirportAuthTests(APITestCase):
    """Проверяет жизненный цикл учётных записей и токенов"""

    users_url = "/api/airport/auth/users/"
    profile_url = "/api/airport/auth/users/me/"
    login_url = "/api/airport/auth/token/login/"
    logout_url = "/api/airport/auth/token/logout/"
    password = "Maple-river!73-moon"

    def test_registration_validates_and_hashes_password(self):
        """Проверяет регистрацию, хеширование пароля и отказ при дубликате имени или слабом пароле"""
        credentials = {"username": "airport_user", "password": self.password}
        response = self.client.post(self.users_url, credentials)
        self.assertEqual(response.status_code, 201, response.data)
        user = get_user_model().objects.get(username=credentials["username"])
        self.assertEqual(response.data["id"], user.pk)
        self.assertNotIn("password", response.data)
        self.assertNotIn(user.password, response.data.values())
        self.assertNotEqual(user.password, self.password)
        self.assertTrue(user.check_password(self.password))

        duplicate = self.client.post(self.users_url, credentials)
        self.assertEqual(duplicate.status_code, 400)
        self.assertIn("username", duplicate.data)
        weak = self.client.post(
            self.users_url, {"username": "weak_user", "password": "123456"}
        )
        self.assertEqual(weak.status_code, 400)
        self.assertIn("password", weak.data)
        self.assertEqual(get_user_model().objects.count(), 1)

    def test_login_profile_isolation_and_token_revocation(self):
        """Проверяет вход, разделение профилей двух пользователей и отзыв токена"""
        self.assertEqual(self.client.get(self.profile_url).status_code, 401)
        self.client.credentials(HTTP_AUTHORIZATION="Token unknown")
        self.assertEqual(self.client.get(self.profile_url).status_code, 401)
        self.client.credentials()

        tokens = []
        for username in ("first_user", "second_user"):
            user = get_user_model().objects.create_user(
                username=username, password=self.password
            )
            wrong = self.client.post(
                self.login_url, {"username": username, "password": "incorrect"}
            )
            self.assertEqual(wrong.status_code, 400)
            self.assertNotIn("auth_token", wrong.data)
            login = self.client.post(
                self.login_url, {"username": username, "password": self.password}
            )
            self.assertEqual(login.status_code, 200, login.data)
            token = login.data["auth_token"]
            tokens.append(token)
            self.client.credentials(HTTP_AUTHORIZATION=f"Token {token}")
            profile = self.client.get(self.profile_url)
            self.assertEqual(profile.status_code, 200)
            self.assertEqual(profile.data["id"], user.pk)
            self.assertEqual(profile.data["username"], username)
            self.assertNotIn("password", profile.data)
            self.assertNotIn(user.password, profile.data.values())
            self.client.credentials()

        self.assertNotEqual(*tokens)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {tokens[0]}")
        self.assertEqual(self.client.post(self.logout_url).status_code, 204)
        self.assertEqual(self.client.get(self.profile_url).status_code, 401)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {tokens[1]}")
        self.assertEqual(self.client.get(self.profile_url).status_code, 200)

    def test_airport_api_accepts_anonymous_requests_and_recognizes_tokens(self):
        """Проверяет анонимный доступ и распознавание токена в API аэропорта"""
        companies_url = "/api/airport/companies/"
        self.assertEqual(self.client.get(companies_url).status_code, 200)
        analytics = self.client.get("/api/airport/analytics/aircraft-under-repair/")
        self.assertEqual(analytics.status_code, 200)

        user = get_user_model().objects.create_user(
            username="airport_reader", password=self.password
        )
        login = self.client.post(
            self.login_url, {"username": user.username, "password": self.password}
        )
        self.assertEqual(login.status_code, 200, login.data)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {login.data['auth_token']}")
        response = self.client.get(companies_url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.wsgi_request.user, user)
