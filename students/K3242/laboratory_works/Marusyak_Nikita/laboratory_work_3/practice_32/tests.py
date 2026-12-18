from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase


class Practice32Tests(APITestCase):
    def test_all_endpoints(self):
        user = get_user_model().objects.create_user(username='student', password='Pass!2026abc')
        self.client.force_authenticate(user=user)
        root = '/practice/3.2/'
        skill = self.client.post(root+'skills/', {'title': 'Python'}, format='json')
        self.assertEqual(skill.status_code, 201)
        self.assertEqual(self.client.get(root+'skills/').data[0]['title'], 'Python')
        profession = self.client.post(root+'professions/', {'title': 'Developer', 'description': 'Development'}, format='json')
        self.assertEqual(profession.status_code, 201)
        warrior = self.client.post(root+'warriors/', {'name': 'Alex', 'race': 'd', 'level': 20, 'profession': profession.data['id']}, format='json')
        self.assertEqual(warrior.status_code, 201)
        pk = warrior.data['id']
        link = self.client.post(root+'warrior-skills/', {'warrior': pk, 'skill': skill.data['id'], 'level': 10}, format='json')
        self.assertEqual(link.status_code, 201)
        self.assertEqual(self.client.get(root+'warriors/professions/').data[0]['profession']['title'], 'Developer')
        self.assertEqual(self.client.get(root+'warriors/skills/').data[0]['skill'][0]['title'], 'Python')
        detail = self.client.get(root+f'warriors/{pk}/')
        self.assertEqual(detail.data['profession']['title'], 'Developer')
        self.assertEqual(detail.data['skill'][0]['title'], 'Python')
        self.assertEqual(detail.data['warrior_skills'][0]['level'], 10)
        self.assertEqual(self.client.patch(root+f'warriors/{pk}/', {'level': 21}, format='json').status_code, 200)
        self.assertEqual(self.client.get(root+f'warriors/{pk}/').data['level'], 21)
        self.assertEqual(self.client.delete(root+f'warriors/{pk}/').status_code, 204)
        self.assertEqual(self.client.get(root+f'warriors/{pk}/').status_code, 404)
