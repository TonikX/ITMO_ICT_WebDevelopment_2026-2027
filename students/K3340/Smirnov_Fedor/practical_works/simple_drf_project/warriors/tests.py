from django.urls import reverse
from rest_framework.test import APITestCase

from .models import Profession, Skill, SkillOfWarrior


class WarriorApiTests(APITestCase):
    fixtures = ["warriors_demo"]

    def test_create_and_list_skills(self):
        url = reverse("skill-list")
        created = self.client.post(url, {"title": "Плавание"}, format="json")
        self.assertEqual(created.status_code, 201)
        self.assertIn(created.json(), self.client.get(url).json())
        self.assertEqual(self.client.post(url, {"title": ""}, format="json").status_code, 400)

    def test_nested_lists_and_detail(self):
        with self.assertNumQueries(2):
            professions = self.client.get(reverse("warrior-list")).json()
        with self.assertNumQueries(2):
            skills = self.client.get(reverse("warrior-skills")).json()
        detail = self.client.get(reverse("warrior-detail", args=[1])).json()

        self.assertEqual([row["id"] for row in professions], [1, 2, 3])
        self.assertEqual([row["id"] for row in skills], [1, 2, 3])
        self.assertEqual(professions[0]["profession"]["title"], "Картограф")
        self.assertEqual(detail["profession"], professions[0]["profession"])
        self.assertEqual(detail["skills"], skills[0]["skills"])
        self.assertEqual(detail["skills"][1], {"id": 2, "title": "Первая помощь", "level": 3})
        self.assertEqual(skills[1]["skills"][0]["level"], 5)
        self.assertIsNone(professions[2]["profession"])
        self.assertEqual(skills[2]["skills"], [])

    def test_create_update_and_delete_warrior(self):
        payload = {"name": "Ян", "race": "s", "level": 2, "profession_id": 1,
                   "skills": [{"id": 2, "level": 1}]}
        created = self.client.post(reverse("warrior-list"), payload, format="json")
        self.assertEqual(created.status_code, 201)
        url = reverse("warrior-detail", args=[created.json()["id"]])

        patched = self.client.patch(url, {"level": 4}, format="json")
        self.assertEqual(patched.status_code, 200)
        self.assertEqual(patched.json()["level"], 4)
        self.assertEqual(patched.json()["skills"], created.json()["skills"])

        payload.update(name="Ярослав", profession_id=2, skills=[{"id": 3, "level": 2}])
        updated = self.client.put(url, payload, format="json")
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.json()["name"], "Ярослав")
        self.assertEqual(updated.json()["profession"]["title"], "Кузнец")
        self.assertEqual(updated.json()["skills"], [{"id": 3, "title": "Ковка", "level": 2}])

        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertFalse(SkillOfWarrior.objects.filter(warrior_id=created.json()["id"]).exists())
        self.assertTrue(Skill.objects.filter(pk=3).exists())
        self.assertTrue(Profession.objects.filter(pk=2).exists())

    def test_invalid_skills_leave_warrior_unchanged(self):
        url = reverse("warrior-detail", args=[1])
        original = self.client.get(url).json()
        for skills in ([{"id": 1}], [{"id": 999, "level": 1}],
                       [{"id": 1, "level": 2}, {"id": 1, "level": 3}]):
            with self.subTest(skills=skills):
                response = self.client.patch(url, {"level": 99, "skills": skills}, format="json")
                self.assertEqual(response.status_code, 400)
                self.assertEqual(self.client.get(url).json(), original)
        cleared = self.client.patch(url, {"skills": [], "profession_id": None}, format="json")
        self.assertEqual(cleared.status_code, 200)
        self.assertEqual(cleared.json()["skills"], [])
        self.assertIsNone(cleared.json()["profession"])
