from rest_framework.test import APITestCase

from .models import Profession, Skill, SkillOfWarrior, Warrior


class WarriorTests(APITestCase):
    def setUp(self):
        self.profession = Profession.objects.create(title="Backend", description="API")
        self.skill = Skill.objects.create(title="Python")
        self.data = {
            "name": "Ярослав", "race": "d", "level": 10,
            "profession": self.profession.pk,
            "skill": [{"id": self.skill.pk, "level": 5}],
        }
        response = self.client.post("/war/warriors/create/", self.data, format="json")
        self.assertEqual(response.status_code, 201, response.data)
        self.url = f"/war/warriors/{response.data['id']}/"

    def test_lists_and_detail(self):
        Warrior.objects.create(name="Анна", race="s")
        professions = self.client.get("/war/warriors/professions/").json()
        skills = self.client.get("/war/warriors/skills/").json()
        self.assertEqual(len(professions), 2)
        self.assertEqual(len(skills), 2)
        detail = self.client.get(self.url).json()
        self.assertEqual(detail["race"], "developer")
        self.assertEqual(detail["profession"], {"title": "Backend", "description": "API"})
        self.assertEqual(detail["skill"], [{"id": self.skill.pk, "title": "Python", "level": 5}])
        self.assertIn(detail["profession"], [w["profession"] for w in professions])
        self.assertIn(detail["skill"], [w["skill"] for w in skills])

    def test_update(self):
        response = self.client.patch(self.url, {"level": 11}, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["level"], 11)
        self.assertEqual(response.data["skill"][0]["level"], 5)
        self.data["skill"][0]["level"] = 8
        response = self.client.put(self.url, self.data, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["skill"][0]["level"], 8)
        self.client.patch(self.url, {"skill": []}, format="json")
        self.assertFalse(SkillOfWarrior.objects.exists())
        self.assertTrue(Skill.objects.exists())

    def test_invalid_skills(self):
        item = self.data["skill"][0]
        for skills in [[item, item], [{"id": 999, "level": 1}], [{"id": self.skill.pk}], [{}]]:
            response = self.client.patch(self.url, {"skill": skills}, format="json")
            self.assertEqual(response.status_code, 400)
        self.assertEqual(SkillOfWarrior.objects.get().level, 5)

    def test_delete(self):
        self.assertEqual(self.client.delete(self.url).status_code, 204)
        self.assertEqual(self.client.get(self.url).status_code, 404)
        self.assertFalse(SkillOfWarrior.objects.exists())
        self.assertTrue(Skill.objects.exists())
        self.assertTrue(Profession.objects.exists())

    def test_browser(self):
        for url in [self.url, "/war/warriors/create/"]:
            response = self.client.get(url, HTTP_ACCEPT="text/html")
            self.assertContains(response, "Raw data", status_code=200 if url == self.url else 405)
