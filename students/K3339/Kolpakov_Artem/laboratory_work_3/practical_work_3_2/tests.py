from django.contrib.auth.models import User
from rest_framework.test import APITestCase

from .models import Warrior


class WarriorPracticeTests(APITestCase):
    def setUp(self):
        self.client.force_authenticate(User.objects.create_user("student"))

    def test_skills_creation_nested_lists_edit_and_delete_warrior(self):
        skill = self.client.post("/practice/warriors/skills/", {"title": "Python"})
        self.assertEqual(skill.status_code, 201)
        self.assertEqual(self.client.get("/practice/warriors/skills/").data[0]["title"], "Python")
        profession = self.client.post("/practice/warriors/professions/", {
            "title": "Разработчик", "description": "Пишет программы",
        })
        self.assertEqual(profession.status_code, 201)
        warrior = self.client.post("/practice/warriors/", {
            "race": "d", "name": "Иван", "level": 10, "profession": profession.data["id"],
        })
        self.assertEqual(warrior.status_code, 201)
        link = self.client.post("/practice/warriors/skill-links/", {
            "warrior": warrior.data["id"], "skill": skill.data["id"], "level": 5,
        })
        self.assertEqual(link.status_code, 201)
        self.assertEqual(self.client.post("/practice/warriors/skill-links/", {
            "warrior": warrior.data["id"], "skill": skill.data["id"], "level": 5,
        }).status_code, 400)
        with_profession = self.client.get("/practice/warriors/with-professions/")
        self.assertEqual(with_profession.data["results"][0]["profession"]["title"], "Разработчик")
        with_skills = self.client.get("/practice/warriors/with-skills/")
        self.assertEqual(with_skills.data["results"][0]["skills"][0]["skill_info"]["title"], "Python")
        url = f"/practice/warriors/{warrior.data['id']}/"
        detail = self.client.get(url)
        self.assertEqual(detail.data["profession_info"]["title"], "Разработчик")
        self.assertEqual(detail.data["skills"][0]["level"], 5)
        self.assertEqual(self.client.patch(url, {"level": 15}).status_code, 200)
        self.assertEqual(Warrior.objects.get(pk=warrior.data["id"]).level, 15)
        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertFalse(Warrior.objects.exists())

    def test_invalid_race_and_anonymous_access(self):
        self.assertEqual(self.client.post("/practice/warriors/", {
            "name": "Иван", "race": "x", "level": 1,
        }).status_code, 400)
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get("/practice/warriors/skills/").status_code, 401)
