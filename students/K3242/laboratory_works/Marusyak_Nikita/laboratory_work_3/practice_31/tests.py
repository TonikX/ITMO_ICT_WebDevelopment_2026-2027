from datetime import date
from io import StringIO
from django.core.management import call_command
from django.db.models import Count, Min, Max
from django.test import TestCase
from .models import CarOwner, Car, DriverLicense, Ownership


class Practice31Tests(TestCase):
    def test_all_three_tasks_and_repeat(self):
        output = StringIO()
        call_command('practice_31', stdout=output)
        call_command('practice_31', stdout=StringIO())
        self.assertEqual(CarOwner.objects.count(), 6)
        self.assertEqual(Car.objects.count(), 5)
        self.assertEqual(DriverLicense.objects.count(), 6)
        self.assertEqual(Ownership.objects.count(), 10)
        self.assertTrue(all(1 <= owner.cars.count() <= 3 for owner in CarOwner.objects.all()))
        self.assertEqual(Car.objects.filter(brand='Toyota').count(), 2)
        self.assertEqual(CarOwner.objects.filter(first_name='Олег').count(), 2)
        self.assertEqual(CarOwner.objects.filter(cars__color='красный').distinct().count(), 3)
        self.assertEqual(CarOwner.objects.filter(ownerships__start_date__year=2010).distinct().count(), 2)
        self.assertEqual(DriverLicense.objects.aggregate(v=Min('issue_date'))['v'], date(2008, 5, 15))
        self.assertEqual(Ownership.objects.filter(car__model='Camry').aggregate(v=Max('start_date'))['v'], date(2016, 8, 15))
        self.assertEqual(CarOwner.objects.annotate(n=Count('cars', distinct=True)).get(first_name='Максим').n, 3)
        for n in range(1, 4):
            self.assertIn(f'Задание {n}', output.getvalue())
