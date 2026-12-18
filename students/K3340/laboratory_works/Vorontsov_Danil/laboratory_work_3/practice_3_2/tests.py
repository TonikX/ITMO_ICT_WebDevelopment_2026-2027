from rest_framework.test import APITestCase


class Practice32Tests(APITestCase):
    def test_create_and_list_skills_and_write_warrior(self):
        base = "/practice-3-2/"
        profession = self.client.post(
            base + "professions/", {"title": "Следопыт"}, format="json"
        )
        skill = self.client.post(
            base + "skills/", {"title": "Ориентирование"}, format="json"
        )
        self.assertEqual(profession.status_code, 201)
        self.assertEqual(skill.status_code, 201)
        self.assertEqual(self.client.get(base + "skills/").data[0]["title"], "Ориентирование")
        warrior = self.client.post(base + "warriors/", {
            "name": "Ирвин", "race": "human", "level": 4,
            "profession": profession.data["id"], "skills": [{"skill": skill.data["id"], "level": 2}],
        }, format="json")
        self.assertEqual(warrior.status_code, 201, warrior.data)
        detail = base + f"warriors/{warrior.data['id']}/"
        self.assertEqual(self.client.get(base + "warriors/").data[0]["profession"]["title"], "Следопыт")
        self.assertEqual(self.client.get(base + "warriors/skills/").data[0]["skills"][0]["level"], 2)
        self.assertEqual(self.client.get(detail).data["skills"][0]["skill"]["title"], "Ориентирование")
        change = self.client.patch(detail, {"level": 5}, format="json")
        self.assertEqual(change.data["level"], 5)
        self.assertEqual(len(change.data["skills"]), 1)
        self.assertEqual(self.client.patch(detail, {"skills": []}, format="json").data["skills"], [])
        self.assertEqual(self.client.delete(detail).status_code, 204)
        self.assertEqual(self.client.get(detail).status_code, 404)
