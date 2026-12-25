from django.test import TestCase
from django.core.management import call_command
from rest_framework.test import APIClient
from .models import Warrior
class PracticeTests(TestCase):
    def test_endpoints(self):
        call_command('seed_demo')
        c = APIClient()
        for url in ['/skills/','/warriors/professions/','/warriors/skills/']:
            self.assertEqual(c.get(url).status_code,200)
        self.assertEqual(c.post('/skills/',{'title':'Git'},format='json').status_code,201)
        pk = Warrior.objects.first().pk
        url = f'/warriors/{pk}/'
        self.assertIn('skills',c.get(url).data)
        self.assertEqual(c.patch(url,{'level':99},format='json').status_code,200)
        self.assertEqual(c.delete(url).status_code,204)
