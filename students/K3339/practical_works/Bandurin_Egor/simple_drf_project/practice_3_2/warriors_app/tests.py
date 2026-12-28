from io import StringIO

from django.core.management import call_command
from rest_framework.test import APITestCase

from .models import Profession, Skill, SkillOfWarrior, Warrior


class WarriorTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_demo", stdout=StringIO())
        cls.anna = Warrior.objects.get(name="Анна")
        cls.url = f"/war/warriors/{cls.anna.pk}/"
        cls.sql = Skill.objects.get(title="SQL")

    def test_seed_twice(self):
        call_command("seed_demo", stdout=StringIO())
        self.assertEqual(Warrior.objects.count(), 3)
        self.assertEqual(Profession.objects.count(), 2)
        self.assertEqual(Skill.objects.count(), 3)
        self.assertEqual(SkillOfWarrior.objects.count(), 4)

    def test_add_and_list_skills(self):
        url = "/war/skills/"
        response = self.client.post(url, {"title": "Django"}, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertIn(response.data, self.client.get(url).data)
        for title in ("Django", "  "):
            self.assertEqual(self.client.post(url, {"title": title}).status_code, 400)

    def test_warriors_with_professions(self):
        with self.assertNumQueries(1):
            response = self.client.get("/war/warriors/professions/")
        self.assertEqual(len(response.data), 3)
        self.assertEqual(response.data[0]["profession"]["description"], "Разработка API")
        self.assertIsNone(response.data[2]["profession"])

    def test_warriors_with_skills(self):
        with self.assertNumQueries(2):
            rows = self.client.get("/war/warriors/skills/").data
        self.assertEqual([row["name"] for row in rows], ["Анна", "Олег", "Ирина"])
        self.assertEqual(rows[0]["skills"][0]["id"], rows[1]["skills"][0]["id"])
        self.assertEqual([row["skills"][0]["level"] for row in rows[:2]], [8, 6])
        self.assertEqual(rows[2]["skills"], [])

    def test_warrior_detail_and_unknown_id(self):
        result = self.client.get(self.url).data
        self.assertEqual(result["profession"]["title"], "Бэкенд-разработчик")
        self.assertEqual([row["title"] for row in result["skills"]], ["Python", "Git"])
        self.assertEqual(self.client.get("/war/warriors/99999/").status_code, 404)

    def test_create_and_update(self):
        profession = self.client.post("/war/professions/", {"title": "Тестировщик", "description": "Проверка API"})
        self.assertEqual(profession.status_code, 201)
        data = {"name": "Павел", "race": "s", "level": 1, "profession_id": profession.data["id"],
                "skills": [{"skill": self.sql.pk, "level": 4}]}
        result = self.client.post("/war/warriors/", data, format="json")
        self.assertEqual(result.status_code, 201, result.data)
        self.assertEqual(result.data["profession"]["title"], "Тестировщик")
        url = f"/war/warriors/{result.data['id']}/"
        changed = self.client.patch(url, {"level": 2}, format="json")
        self.assertEqual(changed.data["level"], 2)
        self.assertEqual(changed.data["skills"][0]["level"], 4)
        updated = self.client.put(url, {**data, "skills": [], "profession_id": None}, format="json")
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.data["skills"], [])
        self.assertIsNone(updated.data["profession"])

    def test_invalid_changes_leave_warrior_intact(self):
        entry = {"skill": self.sql.pk, "level": 3}
        original = self.client.get(self.url).data
        for changes in ({"level": -1}, {"race": "?"}, {"skills": [entry, entry]},
                        {"skills": [{"skill": self.sql.pk}]}, {"skills": [{"level": 3}]},
                        {"skills": [{"skill": 9999, "level": 3}]}):
            with self.subTest(changes=changes):
                response = self.client.patch(self.url, {"name": "Ошибка", **changes}, format="json")
                self.assertEqual(response.status_code, 400, response.data)
                self.assertEqual(self.client.get(self.url).data, original)

    def test_delete_leaves_shared_skills(self):
        self.assertEqual(self.client.delete(self.url).status_code, 204)
        self.assertEqual(self.client.get(self.url).status_code, 404)
        self.assertEqual(Skill.objects.count(), 3)
        self.assertEqual(SkillOfWarrior.objects.count(), 2)
        self.assertEqual(Warrior.objects.get(name="Олег").skills.get(title="Python").title, "Python")
