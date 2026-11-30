from rest_framework.test import APITestCase


class WarriorApiTests(APITestCase):
    def post(self, path, data):
        response = self.client.post("/war/" + path, data, format="json")
        self.assertEqual(response.status_code, 201, response.data)
        return response.data

    def test_skills(self):
        bow = self.post("skills/create/", {"skill": {"title": "Лук"}})
        sword = self.post("skills/create/", {"title": "Меч"})
        response = self.client.get("/war/skills/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data, [bow, sword])

    def test_warrior_lifecycle(self):
        profession = self.post("profession/create/", {"title": "Следопыт", "description": "Ищет следы"})
        skill = self.post("skills/create/", {"title": "Лук"})
        base = {"race": "Эльф", "name": "Ива", "level": 3}
        warrior = self.post("warriors/create/", {
            **base, "profession_id": profession["id"], "skills": [{"skill_id": skill["id"], "level": 2}],
        })
        self.post("warriors/create/", {**base, "name": "Дуб"})
        url = f"/war/warriors/{warrior['id']}/"
        with self.assertNumQueries(1):
            professions = self.client.get("/war/warriors/professions/")
        self.assertEqual(professions.status_code, 200)
        self.assertEqual([w["profession"] for w in professions.data], [profession, None])
        with self.assertNumQueries(2):
            skills = self.client.get("/war/warriors/skills/")
        self.assertEqual(skills.status_code, 200)
        learned = [{"skill": skill, "level": 2}]
        self.assertEqual([w["skills"] for w in skills.data], [learned, []])
        detail = self.client.get(url)
        self.assertEqual(detail.status_code, 200)
        self.assertEqual(detail.data, {**base, "id": warrior["id"], "profession": profession, "skills": learned})
        patch = self.client.patch(url, {"level": 4}, format="json")
        self.assertEqual(patch.status_code, 200)
        self.assertEqual(patch.data["level"], 4)
        self.assertEqual(patch.data["skills"], learned)
        put = self.client.put(url, {**base, "name": "Ясень", "profession_id": None, "skills": []}, format="json")
        self.assertEqual(put.status_code, 200)
        self.assertEqual(self.client.get(url).data, {**base, "name": "Ясень", "id": warrior["id"], "profession": None, "skills": []})
        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertEqual(self.client.get(url).status_code, 404)
