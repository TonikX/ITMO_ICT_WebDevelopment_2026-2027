from django.core.management import call_command
from rest_framework.test import APITestCase

from .models import Warrior


class Practice32Tests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_warriors", verbosity=0)

    def test_skill_apiview_get_post(self):
        response = self.client.post("/practice/3-2/skills/", {"title": "SQL"}, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertIn("SQL", [s["title"] for s in self.client.get("/practice/3-2/skills/").data["skills"]])

    def test_warrior_nested_crud(self):
        warrior = Warrior.objects.order_by("id").last()
        url = f"/practice/3-2/warriors/{warrior.pk}/"
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["profession"]["title"], "Разработчик")
        self.assertEqual(len(response.data["skill"]), 3)
        self.assertEqual(len(response.data["masteries"]), 3)
        response = self.client.patch(url, {"level": 42, "skill_ids": []}, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["level"], 42)
        self.assertEqual(response.data["skill"], [])
        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_lists_include_professions_and_skills(self):
        professions = self.client.get("/practice/3-2/warriors/professions/").data["results"]
        skills = self.client.get("/practice/3-2/warriors/skills/").data["results"]
        self.assertIsInstance(professions[0]["profession"], dict)
        self.assertIsInstance(skills[0]["skill"][0], dict)

    def test_invalid_race_rejected(self):
        response = self.client.post(
            "/practice/3-2/warriors/", {"name": "Тест", "race": "x", "level": 1}, format="json"
        )
        self.assertEqual(response.status_code, 400)
