from rest_framework.test import APITestCase


class WarriorAPITests(APITestCase):
    def test_create_and_list(self):
        origin = "http://localhost:5173"
        created = self.client.post("/warrior/create1", {"name": "Учебный воин", "race": "s"},
                                   format="json", HTTP_ORIGIN=origin)
        self.assertEqual(created.status_code, 201)
        self.assertEqual(created["Access-Control-Allow-Origin"], origin)
        listed = self.client.get("/warriors/list/")
        self.assertEqual(listed.status_code, 200)
        self.assertEqual(listed.data["results"], [created.data])

    def test_rejects_empty_name_and_unknown_race(self):
        response = self.client.post("/warrior/create1", {"name": " ", "race": "x"}, format="json")
        self.assertEqual(response.status_code, 400)
        self.assertIn("name", response.data)
        self.assertIn("race", response.data)
