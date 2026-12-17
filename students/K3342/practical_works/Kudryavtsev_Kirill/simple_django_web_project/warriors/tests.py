from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient

from .models import Profession, Skill, Warrior, WarriorSkill


class WarriorApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.profession = Profession.objects.create(title='Разработчик')
        self.skill = Skill.objects.create(title='Python')
        self.warrior = Warrior.objects.create(name='Олег', race='d', level=20, profession=self.profession)
        WarriorSkill.objects.create(warrior=self.warrior, skill=self.skill, level=7)

    def test_skill_list_and_create(self):
        response = self.client.get(reverse('skill-list'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data[0]['title'], 'Python')
        response = self.client.post(reverse('skill-list'), {'title': 'SQL'})
        self.assertEqual(response.status_code, 201)
        self.assertTrue(Skill.objects.filter(title='SQL').exists())

    def test_nested_lists_and_detail(self):
        professions = self.client.get(reverse('warrior-professions'))
        self.assertEqual(professions.data[0]['profession']['title'], 'Разработчик')
        skills = self.client.get(reverse('warrior-skills'))
        self.assertEqual(skills.data[0]['skill_links'][0]['skill']['title'], 'Python')
        self.assertEqual(skills.data[0]['skill_links'][0]['level'], 7)
        detail = self.client.get(reverse('warrior-detail', args=[self.warrior.pk]))
        self.assertEqual(detail.data['profession_info']['title'], 'Разработчик')
        self.assertEqual(detail.data['skill_links'][0]['skill']['title'], 'Python')

    def test_warrior_create_edit_and_delete(self):
        response = self.client.post(reverse('warrior-list'), {
            'name': 'Анна', 'race': 's', 'level': 5, 'profession': self.profession.pk,
        })
        self.assertEqual(response.status_code, 201)
        pk = response.data['id']
        response = self.client.patch(reverse('warrior-detail', args=[pk]), {'level': 101})
        self.assertEqual(response.status_code, 400)
        response = self.client.patch(reverse('warrior-detail', args=[pk]), {'level': 8})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Warrior.objects.get(pk=pk).level, 8)
        response = self.client.delete(reverse('warrior-detail', args=[pk]))
        self.assertEqual(response.status_code, 204)
        self.assertFalse(Warrior.objects.filter(pk=pk).exists())
