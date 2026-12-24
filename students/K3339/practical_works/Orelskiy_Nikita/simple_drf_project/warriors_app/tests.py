from io import StringIO

from django.core.management import call_command
from rest_framework.test import APITestCase

from .models import Profession, Skill, SkillOfWarrior, Warrior


class WarriorTests(APITestCase):
    def setUp(self) -> None:
        self.profession = Profession.objects.create(
            title="Студент", description="Изучает Django"
        )
        self.skill = Skill.objects.create(title="Python")
        self.data = {
            "name": "Анна",
            "race": "s",
            "profession_id": self.profession.pk,
            "skills": [{"skill": self.skill.pk, "level": 3}],
        }
        response = self.client.post("/warrior/create1", self.data, format="json")
        self.assertEqual(response.status_code, 201)
        self.url = f"/warriors/{response.data['id']}/"

    def test_skills_view(self) -> None:
        response = self.client.post("/skills/", {"title": "HTML"}, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(
            [row["title"] for row in self.client.get("/skills/").data],
            ["HTML", "Python"],
        )
        self.assertEqual(
            self.client.post("/skills/", {"title": "HTML"}, format="json").status_code,
            400,
        )

    def test_nested_lists(self) -> None:
        self.assertEqual(
            self.client.get("/warriors/professions/").data[0]["profession"]["title"],
            "Студент",
        )
        self.assertEqual(
            self.client.get("/warriors/skills/").data[0]["skills"][0]["title"], "Python"
        )
        card = self.client.get(self.url).data
        self.assertEqual(card["profession"]["id"], self.profession.pk)
        self.assertEqual(card["skills"][0]["level"], 3)

    def test_patch_and_delete(self) -> None:
        changed = self.client.patch(self.url, {"level": 5}, format="json")
        self.assertEqual(changed.data["level"], 5)
        self.assertEqual(len(changed.data["skills"]), 1)
        result = self.client.patch(
            self.url, {"skills": [{"skill": self.skill.pk, "level": 4}]}, format="json"
        )
        self.assertEqual(result.data["skills"][0]["level"], 4)
        self.assertEqual(self.client.delete(self.url).status_code, 204)
        self.assertEqual(self.client.get(self.url).status_code, 404)
        self.assertFalse(SkillOfWarrior.objects.exists())
        self.assertTrue(Skill.objects.exists())

    def test_invalid_skills_do_not_change_card(self) -> None:
        for items in [
            self.data["skills"] * 2,
            [{"skill": self.skill.pk}],
            [{"level": 2}],
            [{"skill": self.skill.pk, "level": -1}],
        ]:
            result = self.client.patch(
                self.url, {"name": "Мария", "skills": items}, format="json"
            )
            self.assertEqual(result.status_code, 400)
            self.assertEqual(Warrior.objects.get().name, "Анна")

    def test_vue_form_and_pagination(self) -> None:
        for i in range(20):
            result = self.client.post(
                "/warrior/create1", {"name": f"Воин {i}", "race": "d"}, format="json"
            )
            self.assertEqual(result.status_code, 201)
        page = self.client.get("/warriors/list/").data
        self.assertEqual(page["count"], 21)
        self.assertEqual(len(page["results"]), 20)
        self.assertEqual(page["results"][0]["name"], "Воин 19")
        self.assertEqual(
            self.client.post(
                "/warrior/create1", {"name": " ", "race": "x"}, format="json"
            ).status_code,
            400,
        )

    def test_vue_origin(self) -> None:
        response = self.client.options(
            "/warrior/create1",
            HTTP_ORIGIN="http://127.0.0.1:5173",
            HTTP_ACCESS_CONTROL_REQUEST_METHOD="POST",
        )
        self.assertEqual(
            response["Access-Control-Allow-Origin"], "http://127.0.0.1:5173"
        )

    def test_repeat_initialization(self) -> None:
        for _ in range(2):
            call_command("seed_warriors", stdout=StringIO())
        self.assertEqual(Warrior.objects.count(), 4)
