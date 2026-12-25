from rest_framework import status
from rest_framework.test import APITestCase

from .models import Profession, Skill, SkillOfWarrior, Warrior


class WarriorAPITests(APITestCase):
    def setUp(self):
        self.profession = Profession.objects.create(
            title="Mage",
            description="Studies and practices magic.",
        )
        self.fire = Skill.objects.create(title="Fire magic")
        self.healing = Skill.objects.create(title="Healing")
        self.warrior = Warrior.objects.create(
            name="Ayla",
            race="s",
            level=12,
            profession=self.profession,
        )
        SkillOfWarrior.objects.create(
            warrior=self.warrior,
            skill=self.fire,
            level=8,
        )
        SkillOfWarrior.objects.create(
            warrior=self.warrior,
            skill=self.healing,
            level=5,
        )

    def test_lists_include_nested_profession_and_skills(self):
        profession_response = self.client.get("/war/warriors/professions/")
        skills_response = self.client.get("/war/warriors/skills/")

        self.assertEqual(profession_response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            profession_response.data["warriors"][0]["profession"]["title"],
            "Mage",
        )
        self.assertEqual(skills_response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            len(skills_response.data["warriors"][0]["skills"]),
            2,
        )
        self.assertEqual(
            {
                item["skill"]["title"]
                for item in skills_response.data["warriors"][0]["skills"]
            },
            {"Fire magic", "Healing"},
        )

    def test_detail_contains_profession_and_skills(self):
        response = self.client.get(f"/war/warriors/{self.warrior.pk}/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["profession"]["title"], "Mage")
        self.assertEqual(len(response.data["skills"]), 2)

    def test_put_and_patch_update_warrior_fields(self):
        response = self.client.put(
            f"/war/warriors/{self.warrior.pk}/",
            {
                "name": "Ayla the Wise",
                "race": "s",
                "level": 13,
                "profession": self.profession.pk,
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.warrior.refresh_from_db()
        self.assertEqual(self.warrior.name, "Ayla the Wise")
        self.assertEqual(self.warrior.level, 13)

        response = self.client.patch(
            f"/war/warriors/{self.warrior.pk}/",
            {"level": 14},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.warrior.refresh_from_db()
        self.assertEqual(self.warrior.level, 14)

    def test_delete_removes_warrior_and_skill_links(self):
        response = self.client.delete(f"/war/warriors/{self.warrior.pk}/")

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Warrior.objects.filter(pk=self.warrior.pk).exists())
        self.assertFalse(SkillOfWarrior.objects.filter(warrior=self.warrior).exists())
