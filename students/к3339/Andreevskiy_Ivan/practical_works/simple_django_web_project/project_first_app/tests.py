from datetime import date
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from .models import CarOwner, Car, Ownership


class PracticeTests(TestCase):
    def setUp(self):
        self.staff = CarOwner.objects.create_user(username='staff', password='Test-password-395!', is_staff=True)
        self.owner = CarOwner.objects.create_user(username='owner', first_name='Иван', last_name='Иванов', passport_number='1234567890', home_address='Учебная 1', nationality='Учебная')
        self.car = Car.objects.create(registration_number='A001AA78', brand='Lada', model_name='Vesta')

    def test_owner_registration_and_password_hash(self):
        response = self.client.post(reverse('owner_create'), dict(username='new_owner', first_name='Пётр', last_name='Петров', passport_number='1111222222', home_address='Учебная 2', nationality='Учебная', password1='Unique-password-453!', password2='Unique-password-453!'))
        self.assertRedirects(response, reverse('owner_list'))
        owner = CarOwner.objects.get(username='new_owner')
        self.assertTrue(owner.check_password('Unique-password-453!'))
        self.assertEqual(owner.passport_number, '1111222222')
        self.assertFalse(owner.is_staff)

    def test_required_owner_fields(self):
        response = self.client.post(reverse('owner_create'), {'username': 'bad'})
        self.assertEqual(response.status_code, 200)
        self.assertIn('passport_number', response.context['form'].errors)
        self.assertFalse(CarOwner.objects.filter(username='bad').exists())

    def test_owner_detail_and_admin_fields(self):
        self.client.force_login(self.staff)
        response = self.client.get(self.owner.get_absolute_url())
        self.assertContains(response, '1234567890')
        self.assertContains(response, 'Учебная 1')
        self.assertEqual(self.client.get('/owner/99999/').status_code, 404)
        self.staff.is_superuser = True
        self.staff.save()
        for url in ['/admin/', '/admin/project_first_app/carowner/add/', f'/admin/project_first_app/carowner/{self.owner.pk}/change/']:
            self.assertEqual(self.client.get(url).status_code, 200)

    def test_car_crud_and_delete_confirmation(self):
        self.client.force_login(self.staff)
        data = dict(registration_number='B002BB78', brand='Toyota', model_name='Camry', color='Белый')
        self.assertEqual(self.client.post(reverse('car_create'), data).status_code, 302)
        car = Car.objects.get(registration_number=data['registration_number'])
        self.assertContains(self.client.get(reverse('car_list')), 'Toyota')
        self.assertContains(self.client.get(car.get_absolute_url()), 'Camry')
        self.assertEqual(self.client.post(reverse('car_update', args=[car.pk]), dict(data, color='Чёрный')).status_code, 302)
        car.refresh_from_db()
        self.assertEqual(car.color, 'Чёрный')
        self.assertEqual(self.client.get(reverse('car_delete', args=[car.pk])).status_code, 200)
        self.assertTrue(Car.objects.filter(pk=car.pk).exists())
        self.assertRedirects(self.client.post(reverse('car_delete', args=[car.pk])), reverse('car_list'))
        self.assertFalse(Car.objects.filter(pk=car.pk).exists())

    def test_non_staff_cannot_modify_cars_or_read_passport(self):
        self.client.force_login(self.owner)
        self.assertEqual(self.client.post(reverse('car_delete', args=[self.car.pk])).status_code, 403)
        self.assertRedirects(self.client.get(self.owner.get_absolute_url()), reverse('login') + '?next=' + self.owner.get_absolute_url())
        self.assertNotContains(self.client.get(reverse('owner_list')), '1234567890')

    def test_ownership_dates_and_many_to_many(self):
        item = Ownership.objects.create(owner=self.owner, car=self.car, start_date=date(2020,1,1), end_date=date(2021,1,1))
        self.assertIn(self.owner, self.car.owners.all())
        for start, end in [(date(2020,6,1), None), (date(2022,1,1), date(2021,1,1))]:
            with self.assertRaises(ValidationError):
                Ownership(owner=self.staff, car=self.car, start_date=start, end_date=end).full_clean()
        Ownership(owner=self.staff, car=self.car, start_date=item.end_date).full_clean()

    def test_seed_is_repeatable(self):
        from django.core.management import call_command
        from tempfile import TemporaryDirectory
        from pathlib import Path
        with TemporaryDirectory() as temp, self.settings(BASE_DIR=Path(temp)):
            call_command('seed_practices', verbosity=0)
            call_command('seed_practices', verbosity=0)
        self.assertEqual(CarOwner.objects.filter(username__startswith='practice_owner_').count(), 8)
        self.assertEqual(Ownership.objects.count(), 6)
