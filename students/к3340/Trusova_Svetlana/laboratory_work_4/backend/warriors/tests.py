from rest_framework.test import APITestCase


class PracticeTests(APITestCase):
    def test_creation(self):
        data = {"name": "Анна", "race": "s"}
        response = self.client.post("/warrior/create1", data, format="json",
                                    HTTP_ORIGIN="http://127.0.0.1:5173")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response["Access-Control-Allow-Origin"], "http://127.0.0.1:5173")
        page = self.client.get("/warriors/list/").data
        self.assertEqual(page["count"], 1)
        self.assertEqual(page["results"][0]["name"], "Анна")
        data["race"] = "x"
        self.assertEqual(self.client.post("/warrior/create1", data, format="json").status_code, 400)
