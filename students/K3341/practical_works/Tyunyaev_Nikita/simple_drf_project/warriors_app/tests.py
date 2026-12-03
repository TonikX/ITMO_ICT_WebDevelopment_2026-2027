from rest_framework import status
from rest_framework.test import APITestCase

from warriors_app.models import Profession, Skill, SkillOfWarrior, Warrior


class Practice32APITestCase(APITestCase):
    def setUp(self):
        self.prof = Profession.objects.create(title="Backend", description="Django & DRF")
        self.skill = Skill.objects.create(title="Python")
        self.warrior = Warrior.objects.create(
            race="d", name="Никита Тюняев", level=50, profession=self.prof
        )
        SkillOfWarrior.objects.create(warrior=self.warrior, skill=self.skill, level=90)

    def test_skills_endpoints(self):
        resp_get = self.client.get("/war/skills/")
        self.assertEqual(resp_get.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resp_get.data["Skills"]), 1)

        resp_post = self.client.post("/war/skills/create/", {"title": "DRF"}, format="json")
        self.assertEqual(resp_post.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Skill.objects.count(), 2)

    def test_warrior_nested_endpoints(self):
        resp_prof = self.client.get("/war/warriors/professions/")
        self.assertEqual(resp_prof.status_code, status.HTTP_200_OK)
        self.assertEqual(resp_prof.data[0]["profession"]["title"], "Backend")

        resp_skills = self.client.get("/war/warriors/skills/")
        self.assertEqual(resp_skills.status_code, status.HTTP_200_OK)
        self.assertEqual(resp_skills.data[0]["skill"][0]["title"], "Python")

        resp_detail = self.client.get(f"/war/warriors/{self.warrior.id}/")
        self.assertEqual(resp_detail.status_code, status.HTTP_200_OK)
        self.assertEqual(resp_detail.data["profession"]["title"], "Backend")
        self.assertEqual(resp_detail.data["warrior_skill"][0]["level"], 90)

    def test_warrior_update_and_delete(self):
        resp_patch = self.client.patch(
            f"/war/warriors/{self.warrior.id}/update/", {"level": 80}, format="json"
        )
        self.assertEqual(resp_patch.status_code, status.HTTP_200_OK)
        self.warrior.refresh_from_db()
        self.assertEqual(self.warrior.level, 80)

        resp_del = self.client.delete(f"/war/warriors/{self.warrior.id}/delete/")
        self.assertEqual(resp_del.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Warrior.objects.count(), 0)
