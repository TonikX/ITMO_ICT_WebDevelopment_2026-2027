from rest_framework.test import APITestCase

from .models import Skill, SkillOfWarrior


class ApiTests(APITestCase):
    def setUp(self):
        self.skill = self.client.post("/api/skills/", {"title": "SQL"}).data["id"]
        self.job = self.client.post("/api/professions/", {
            "title": "Аналитик", "description": "Анализ данных"}).data["id"]
        self.item = {"skill_id": self.skill, "level": 10}
        response = self.client.post("/api/warriors/", {
            "name": "Елена", "race": "s", "profession_id": self.job,
            "skills": [self.item]}, format="json")
        self.assertEqual(response.status_code, 201)
        self.url = f"/api/warriors/{response.data['id']}/"

    def test_lists(self):
        self.assertEqual(self.client.get("/api/skills/").data[0]["title"], "SQL")
        jobs = self.client.get("/api/warriors/professions/").data
        self.assertEqual(jobs[0]["profession"]["title"], "Аналитик")
        warriors = self.client.get("/api/warriors/skills/").data
        self.assertEqual(warriors[0]["skills"][0]["skill"]["title"], "SQL")

    def test_detail_update(self):
        detail = self.client.get(self.url).data
        self.assertEqual(detail["profession"]["id"], self.job)
        self.assertEqual(detail["skills"][0]["level"], 10)
        result = self.client.patch(self.url, {"name": "Анна"}, format="json")
        self.assertEqual(result.data["name"], "Анна")
        self.assertEqual(result.data["skills"], detail["skills"])
        result = self.client.put(self.url, {
            "race": "d", "name": "Анна", "skills": []}, format="json")
        self.assertEqual(result.data["skills"], [])

    def test_invalid_skills(self):
        for items in [[self.item, self.item], [{}], [{"level": 2}], [dict(self.item, level=-1)]]:
            result = self.client.patch(self.url, {"skills": items}, format="json")
            self.assertEqual(result.status_code, 400)
        self.assertEqual(SkillOfWarrior.objects.get().level, 10)

    def test_delete(self):
        self.assertEqual(self.client.delete(self.url).status_code, 204)
        self.assertEqual(self.client.get(self.url).status_code, 404)
        self.assertFalse(SkillOfWarrior.objects.exists())
        self.assertTrue(Skill.objects.exists())
