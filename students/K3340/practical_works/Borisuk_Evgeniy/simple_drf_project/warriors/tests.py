"""Exercise every required endpoint and nested relation from practice 3.2."""

from io import StringIO

from django.core.management import call_command
from django.urls import reverse
from rest_framework.test import APITestCase

from warriors.models import Profession, Skill, SkillOfWarrior, Warrior


class WarriorAPITests(APITestCase):
    """HTTP behavior and bounded SQL counts for nested collections."""

    @classmethod
    def setUpTestData(cls) -> None:
        call_command("seed_warriors", stdout=StringIO())
        cls.warrior = Warrior.objects.order_by("pk").first()

    def test_skills_can_be_created_and_listed_with_apiview(self) -> None:
        response = self.client.post(reverse("skills"), {"title": "Django"}, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertTrue(Skill.objects.filter(title="Django").exists())
        self.assertEqual(len(self.client.get(reverse("skills")).data), 3)

    def test_empty_skill_title_is_rejected(self) -> None:
        self.assertEqual(self.client.post(reverse("skills"), {"title": ""}).status_code, 400)

    def test_warriors_and_professions_are_returned_in_one_http_and_sql_query(self) -> None:
        with self.assertNumQueries(1):
            response = self.client.get(reverse("warrior-professions"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 3)
        self.assertEqual(set(response.data[0]["profession"]), {"id", "title", "description"})

    def test_skills_and_proficiency_are_nested_without_n_plus_one(self) -> None:
        with self.assertNumQueries(3):
            response = self.client.get(reverse("warrior-skills"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data[0]["skills"]), 2)
        self.assertEqual(response.data[0]["skills"][0]["skill"]["title"], "Python")
        self.assertEqual(response.data[0]["skills"][0]["level"], 10)

    def test_detail_returns_profession_and_skills(self) -> None:
        response = self.client.get(reverse("warrior-detail", args=[self.warrior.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["profession"]["title"], "Программист")
        self.assertEqual(len(response.data["skills"]), 2)

    def test_partial_update_changes_warrior_and_preserves_skills(self) -> None:
        url = reverse("warrior-detail", args=[self.warrior.pk])
        response = self.client.patch(url, {"level": 25}, format="json")
        self.assertEqual(response.status_code, 200)
        self.warrior.refresh_from_db()
        self.assertEqual(self.warrior.level, 25)
        self.assertEqual(self.warrior.skill.count(), 2)

    def test_put_can_change_profession_and_remove_optional_profession(self) -> None:
        url = reverse("warrior-detail", args=[self.warrior.pk])
        profession = Profession.objects.create(title="Архитектор", description="Проектирование")
        response = self.client.put(
            url,
            {"name": "Новое имя", "race": "d", "level": 30, "profession": profession.pk},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["profession"], profession.pk)
        self.assertEqual(
            self.client.patch(url, {"profession": None}, format="json").status_code, 200
        )
        self.assertIsNone(self.client.get(url).data["profession"])

    def test_invalid_warrior_update_returns_400(self) -> None:
        url = reverse("warrior-detail", args=[self.warrior.pk])
        for data in [{"race": "unknown"}, {"level": -1}, {"profession": 999999}, {"name": ""}]:
            with self.subTest(data=data):
                self.assertEqual(self.client.patch(url, data, format="json").status_code, 400)

    def test_deletion_removes_warrior_links_but_preserves_catalogs(self) -> None:
        response = self.client.delete(reverse("warrior-detail", args=[self.warrior.pk]))
        self.assertEqual(response.status_code, 204)
        self.assertFalse(SkillOfWarrior.objects.filter(warrior_id=self.warrior.pk).exists())
        self.assertEqual(Skill.objects.count(), 2)
        self.assertEqual(Profession.objects.count(), 2)

    def test_missing_warrior_returns_404(self) -> None:
        url = reverse("warrior-detail", args=[999999])
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(self.client.delete(url).status_code, 404)

    def test_seed_is_repeatable(self) -> None:
        call_command("seed_warriors", stdout=StringIO())
        self.assertEqual(Warrior.objects.count(), 3)
        self.assertEqual(SkillOfWarrior.objects.count(), 6)
