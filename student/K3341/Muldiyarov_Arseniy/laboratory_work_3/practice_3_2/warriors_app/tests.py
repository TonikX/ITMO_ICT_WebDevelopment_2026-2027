from rest_framework.test import APITestCase
from .models import Warrior, Skill, Profession, SkillOfWarrior


class WarriorAPITests(APITestCase):
    def setUp(self):
        self.profession = Profession.objects.create(title='Разработчик', description='Код')
        self.warrior = Warrior.objects.create(name='Олег', race='d', level=10, profession=self.profession)
        self.skill = Skill.objects.create(title='Python')
        SkillOfWarrior.objects.create(warrior=self.warrior, skill=self.skill, level=8)
        self.url = f'/api/warriors/{self.warrior.pk}/'

    def test_skills(self):
        self.assertEqual(self.client.get('/api/skills/').data[0]['title'], 'Python')
        self.assertEqual(self.client.post('/api/skills/', {'title': 'SQL'}).status_code, 201)

    def test_nested_professions(self):
        self.assertEqual(self.client.get('/api/warriors/professions/').data[0]['profession']['title'], 'Разработчик')

    def test_nested_skills(self):
        skills = self.client.get('/api/warriors/skills/').data[0]['skills']
        self.assertEqual(skills[0]['skill']['title'], 'Python')
        self.assertEqual(skills[0]['level'], 8)

    def test_detail_update_and_delete(self):
        data = self.client.get(self.url).data
        self.assertEqual(data['profession']['id'], self.profession.pk)
        self.assertEqual(data['skills'][0]['skill']['id'], self.skill.pk)
        self.assertEqual(self.client.patch(self.url, {'level': 11}).status_code, 200)
        self.assertEqual(self.client.put(self.url, {
            'name': 'Олег', 'race': 'd', 'level': 12, 'profession': self.profession.pk
        }).status_code, 200)
        self.warrior.refresh_from_db()
        self.assertEqual(self.warrior.level, 12)
        self.assertEqual(self.client.delete(self.url).status_code, 204)
        self.assertFalse(Warrior.objects.filter(pk=self.warrior.pk).exists())

    def test_create_warrior_and_skill_link(self):
        response = self.client.post('/api/warriors/', {'name': 'Анна', 'race': 's', 'level': 3})
        self.assertEqual(response.status_code, 201)
        warrior_id = response.data['id']
        data = {'warrior': warrior_id, 'skill': self.skill.pk, 'level': 2}
        response = self.client.post('/api/skill-links/', data)
        self.assertEqual(response.status_code, 201)
        self.assertEqual(self.client.post('/api/skill-links/', data).status_code, 400)
