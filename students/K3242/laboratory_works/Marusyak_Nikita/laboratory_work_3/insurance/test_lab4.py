from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase


class Lab4Tests(APITestCase):

    def test_allowed_cors_origin(self):
        response = self.client.options(
            '/api/contracts/',
            HTTP_ORIGIN='http://localhost:5173',
            HTTP_ACCESS_CONTROL_REQUEST_METHOD='POST',
            HTTP_ACCESS_CONTROL_REQUEST_HEADERS='authorization,content-type',
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response['Access-Control-Allow-Origin'],
            'http://localhost:5173',
        )
        self.assertIn(
            'authorization',
            response['Access-Control-Allow-Headers'],
        )

    def test_disallowed_cors_origin(self):
        response = self.client.options(
            '/api/contracts/',
            HTTP_ORIGIN='http://localhost:5000',
            HTTP_ACCESS_CONTROL_REQUEST_METHOD='POST',
        )

        self.assertFalse(
            response.has_header('Access-Control-Allow-Origin')
        )

    def test_permissions_without_authentication(self):
        response = self.client.get('/api/me/permissions/')
        self.assertEqual(response.status_code, 401)

    def test_regular_user_role(self):
        user = get_user_model().objects.create_user(
            username='lab4_user'
        )
        self.client.force_authenticate(user=user)

        response = self.client.get('/api/me/permissions/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['is_staff'], False)

    def test_director_role(self):
        user = get_user_model().objects.create_user(
            username='lab4_director',
            is_staff=True,
        )
        self.client.force_authenticate(user=user)

        response = self.client.get('/api/me/permissions/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['is_staff'], True)
