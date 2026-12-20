from secrets import token_urlsafe

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APITestCase

from .models import Profession, Skill, SkillOfWarrior, Warrior


class WarriorApiTests(APITestCase):
    def setUp(self):
        self.staff = get_user_model().objects.create_superuser(
            username="demo-api-staff", password=token_urlsafe(28),
            first_name="Учебный", last_name="Администратор",
        )
        self.profession = Profession.objects.create(title="Тестировщик", description="Учебная роль")
        self.skill = Skill.objects.create(title="Проверка формы")
        self.warrior = Warrior.objects.create(
            race="s", name="Учебный персонаж", level=2, profession=self.profession
        )
        SkillOfWarrior.objects.create(warrior=self.warrior, skill=self.skill, level=4)
        self.warrior_url = reverse("warrior-detail", args=[self.warrior.pk])

    def test_nested_list_and_detail_shapes(self):
        response = self.client.get(reverse("warrior-professions"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data[0]["profession"]["title"], self.profession.title)
        self.assertNotIn("skills", response.data[0])
        response = self.client.get(reverse("warrior-skills"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data[0]["skills"][0]["level"], 4)
        self.assertNotIn("profession", response.data[0])
        response = self.client.get(self.warrior_url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["profession"]["id"], self.profession.pk)
        self.assertEqual(response.data["skills"][0]["skill"]["title"], self.skill.title)
        self.assertEqual(self.client.get(reverse("warrior-detail", args=[999999])).status_code, 404)

    def test_create_edit_delete_and_invalid_data(self):
        self.client.force_login(self.staff)
        skills_url = reverse("skill-list")
        self.assertEqual(self.client.post(skills_url, {"title": "Чтение"}, format="json").status_code, 201)
        self.assertEqual(len(self.client.get(skills_url).data), 2)
        self.assertEqual(self.client.post(skills_url, {"title": "Чтение"}, format="json").status_code, 400)
        result = self.client.post(
            reverse("warrior-list"), {"name": "Второй пример", "race": "d"}, format="json"
        )
        self.assertEqual(result.status_code, 201)
        result = self.client.patch(
            self.warrior_url, {"level": 7, "profession_id": None}, format="json"
        )
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.data["level"], 7)
        self.assertIsNone(result.data["profession"])
        self.assertEqual(
            self.client.patch(self.warrior_url, {"level": -1}, format="json").status_code, 400
        )
        self.assertEqual(self.client.delete(self.warrior_url).status_code, 204)
        self.assertFalse(SkillOfWarrior.objects.filter(warrior=self.warrior).exists())

    def test_anonymous_and_ordinary_user_cannot_mutate(self):
        self.assertEqual(self.client.get(reverse("skill-list")).status_code, 200)
        denied = self.client.delete(self.warrior_url)
        self.assertIn(denied.status_code, (401, 403))
        reader = get_user_model().objects.create_user(
            username="demo-api-reader", first_name="Учебный", last_name="Читатель"
        )
        self.client.force_login(reader)
        self.assertEqual(self.client.patch(self.warrior_url, {"level": 0}, format="json").status_code, 403)
        self.assertEqual(Warrior.objects.get(pk=self.warrior.pk).level, 2)
