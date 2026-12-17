from rest_framework.test import APITestCase

from .models import SkillOfWarrior


class WarriorTests(APITestCase):
    def test_skills(self):
        skill = self.client.post('/skills/', {'title': 'Отладка'})
        self.assertEqual(skill.status_code, 201)
        self.assertEqual(self.client.get('/skills/').data, [skill.data])
        self.assertEqual(self.client.post('/skills/', {'title': ''}).status_code, 400)

    def test_warrior(self):
        job = self.client.post('/professions/', {'title': 'Разработчик', 'description': 'Разработка API'})
        skill = self.client.post('/skills/', {'title': 'Python'})
        warrior = self.client.post(
            '/warriors/',
            {
                'name': 'Павел',
                'race': 'd',
                'level': 12,
                'profession': job.data['id'],
            },
        )
        self.assertEqual(warrior.status_code, 201)
        pk = warrior.data['id']
        ability = self.client.post('/abilities/', {'warrior': pk, 'skill': skill.data['id'], 'level': 5})
        self.assertEqual(ability.status_code, 201)
        self.assertEqual(self.client.get('/warriors/professions/').data[0]['profession'], job.data)
        self.assertEqual(self.client.get('/warriors/skills/').data[0]['skills'], [ability.data])

        url = f'/warriors/{pk}/'
        detail = self.client.get(url).data
        self.assertEqual(detail['profession'], job.data)
        self.assertEqual(detail['skills'][0]['title'], 'Python')
        self.assertEqual(self.client.patch(url, {'level': 13}).data['level'], 13)
        self.assertEqual(self.client.put(url, {'name': 'Иван', 'race': 's', 'level': 15}).status_code, 200)
        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertFalse(SkillOfWarrior.objects.exists())
        self.assertEqual(self.client.get(url).status_code, 404)
