from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase


class DemoTests(APITestCase):
    fixtures = ["demo"]

    def test_workflow(self):
        self.assertEqual(self.client.get("/api/clubs/").status_code, 401)
        get_user_model().objects.create_superuser("guide", "demo@example.org", "local-test-password")
        token = self.client.post("/auth/token/login/", {"username":"guide", "password":"local-test-password"}).data["auth_token"]
        self.client.credentials(HTTP_AUTHORIZATION="Token " + token)
        self.assertEqual(self.client.get("/auth/users/me/").data["username"], "guide")
        self.assertEqual(len(self.client.get("/api/ascents/1/").data["members"]), 2)
        self.assertEqual(len(self.client.get("/api/clubs/1/").data["climbers"]), 1)
        base = "/api/analytics/"
        period = {"start":"2026-06-02", "end":"2026-06-12"}
        for endpoint in ("climbers", "groups"):
            self.assertEqual(len(self.client.get(base+endpoint+"/", period).json()), 2)
        self.assertEqual(self.client.get(base+"report/", period).data["total_participations"], 3)
        self.assertEqual(self.client.get(base+"groups/").status_code, 400)
        self.assertEqual(self.client.get(base+"unvisited/").data[0]["name"], "Казбек")
        self.assertEqual(max(r["visitors"] for r in self.client.get(base+"visitors/").data), 2)
        self.assertEqual(sorted(r["count"] for r in self.client.get(base+"counts/").data), [0,0,1,2])
        self.assertEqual(self.client.get("/api/warriors/1/").data["skills"][0]["name"], "Ориентирование")
