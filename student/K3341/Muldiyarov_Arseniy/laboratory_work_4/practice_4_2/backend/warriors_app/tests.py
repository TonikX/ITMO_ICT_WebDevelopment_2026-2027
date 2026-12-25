from rest_framework.test import APITestCase


class PracticeTests(APITestCase):
    def test_create_and_list(self):
        self.assertEqual(self.client.get('/warriors/list/').data['results'], [])
        response = self.client.post('/warrior/create1', {'name': 'Мира', 'race': 's'})
        self.assertEqual(response.status_code, 201)
        rows = self.client.get('/warriors/list/').data['results']
        self.assertEqual(rows[0]['name'], 'Мира')

    def test_validation(self):
        response = self.client.post('/warrior/create1', {'name': '', 'race': 'x'})
        self.assertEqual(response.status_code, 400)

    def test_preflight(self):
        response = self.client.options('/warrior/create1', HTTP_ORIGIN='http://localhost:5173',
                                       HTTP_ACCESS_CONTROL_REQUEST_METHOD='POST',
                                       HTTP_ACCESS_CONTROL_REQUEST_HEADERS='content-type')
        self.assertEqual(response['Access-Control-Allow-Origin'], 'http://localhost:5173')
        self.assertIn('content-type', response['Access-Control-Allow-Headers'])
        response = self.client.get('/warriors/list/', HTTP_ORIGIN='https://example.org')
        self.assertNotIn('Access-Control-Allow-Origin', response)
