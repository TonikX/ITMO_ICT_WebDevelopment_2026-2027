from io import StringIO

from django.core.management import call_command
from django.test import TestCase

from .models import Car, DrivingLicense, Owner, Ownership


class ORMPracticeTests(TestCase):
    def test_command_creates_required_data_and_prints_all_tasks(self):
        output = StringIO()
        call_command("practice_3_1", stdout=output)
        self.assertEqual(Owner.objects.count(), 7)
        self.assertEqual(Car.objects.count(), 6)
        self.assertEqual(DrivingLicense.objects.count(), 7)
        for owner in Owner.objects.all():
            self.assertIn(owner.cars.count(), [1, 2, 3])
        self.assertEqual(Ownership.objects.count(), 13)
        for title in ["1. Созданные владельцы", "2.5. Владение", "3.5. Владельцы"]:
            self.assertIn(title, output.getvalue())
        # Повторный запуск показывает те же данные и не создаёт дубликаты.
        call_command("practice_3_1", stdout=StringIO())
        self.assertEqual(Owner.objects.count(), 7)
        self.assertEqual(Ownership.objects.count(), 13)
