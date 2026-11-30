import secrets
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.db.models.deletion import ProtectedError
from django.test import RequestFactory, TestCase
from django.urls import reverse
from django.utils import timezone

from .forms import OwnerCreationForm
from .models import Car, DriverLicense, Owner, Ownership
from .views import owner_create


User = get_user_model()


class OwnerProfileTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='existing_owner',
            first_name='Учебный',
            last_name='Владелец',
        )
        self.owner = Owner.objects.create(
            user=self.user,
            passport_number='0000 000000',
            address='г. Тестовый, ул. Учебная, д. 1',
            nationality='тестовое значение',
        )
        self.password = secrets.token_urlsafe(24)
        self.data = {
            'username': 'new_owner',
            'last_name': 'Тестов',
            'first_name': 'Алексей',
            'birth_date': '1998-06-15',
            'passport_number': '0000 000001',
            'address': 'г. Тестовый, ул. Учебная, д. 2',
            'nationality': 'учебное значение',
            'password1': self.password,
            'password2': self.password,
        }

    def test_creation_form_fields(self):
        response = self.client.get(reverse('owner_create'))
        self.assertEqual(response.status_code, 200)
        form = response.context['form']
        self.assertIsInstance(form, OwnerCreationForm)
        self.assertEqual(list(form.fields), [
            'username', 'last_name', 'first_name', 'birth_date',
            'passport_number', 'address', 'nationality', 'password1', 'password2',
        ])
        for field in ('last_name', 'first_name', 'passport_number', 'address', 'nationality'):
            self.assertTrue(form.fields[field].required)
        self.assertFalse(form.fields['birth_date'].required)
        self.assertEqual(form.fields['birth_date'].widget.input_type, 'date')
        self.assertContains(response, 'csrfmiddlewaretoken')

    def test_user_and_profile_created_together(self):
        self.data['is_staff'] = 'on'
        self.data['is_superuser'] = 'on'
        response = self.client.post(reverse('owner_create'), self.data)
        self.assertRedirects(response, reverse('owner_list'))
        user = User.objects.get(username='new_owner')
        owner = user.owner_profile
        self.assertEqual(user.first_name, self.data['first_name'])
        self.assertEqual(user.last_name, self.data['last_name'])
        self.assertEqual(owner.birth_date.date().isoformat(), '1998-06-15')
        self.assertEqual(owner.passport_number, self.data['passport_number'])
        self.assertEqual(owner.address, self.data['address'])
        self.assertEqual(owner.nationality, self.data['nationality'])
        self.assertTrue(user.check_password(self.password))
        self.assertTrue(user.password != self.password)
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)
        self.assertFalse(owner.cars.exists())
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_invalid_forms_create_no_partial_records(self):
        invalid_values = [
            ('username', 'existing_owner'),
            ('username', 'invalid username'),
            ('username', 'x' * 151),
            ('password2', secrets.token_urlsafe(24)),
            ('last_name', ''),
            ('first_name', ''),
            ('passport_number', ''),
            ('address', ''),
            ('nationality', ''),
            ('last_name', 'x' * 151),
            ('first_name', 'x' * 151),
            ('passport_number', 'x' * 21),
            ('address', 'x' * 256),
            ('nationality', 'x' * 101),
            ('birth_date', 'invalid date'),
        ]
        user_count = User.objects.count()
        owner_count = Owner.objects.count()
        for field, value in invalid_values:
            with self.subTest(field=field, value=value):
                data = self.data.copy()
                data[field] = value
                response = self.client.post(reverse('owner_create'), data)
                self.assertEqual(response.status_code, 200)
                self.assertTrue(response.context['form'].errors)
                self.assertEqual(User.objects.count(), user_count)
                self.assertEqual(Owner.objects.count(), owner_count)

        data = self.data.copy()
        data['password1'] = self.password[:3]
        data['password2'] = data['password1']
        response = self.client.post(reverse('owner_create'), data)
        self.assertIn('password2', response.context['form'].errors)
        self.assertEqual(User.objects.count(), user_count)
        self.assertEqual(Owner.objects.count(), owner_count)

    def test_birth_date_can_be_empty(self):
        self.data['birth_date'] = ''
        response = self.client.post(reverse('owner_create'), self.data)
        self.assertRedirects(response, reverse('owner_list'))
        self.assertIsNone(User.objects.get(username='new_owner').owner_profile.birth_date)

    def test_profile_failure_rolls_back_user_creation(self):
        request = RequestFactory().post(reverse('owner_create'), self.data)
        with patch('project_first_app.views.Owner.objects.create', side_effect=IntegrityError('Test failure')):
            with self.assertRaises(IntegrityError):
                owner_create(request)
        self.assertFalse(User.objects.filter(username='new_owner').exists())
        self.assertEqual(Owner.objects.count(), 1)

    def test_private_fields_only_visible_to_owner_or_admin(self):
        url = reverse('owner_detail', kwargs={'owner_id': self.owner.pk})
        response = self.client.get(url)
        for value in (self.owner.passport_number, self.owner.address, self.owner.nationality):
            self.assertNotContains(response, value)

        other_user = User.objects.create_user(username='other_user')
        self.client.force_login(other_user)
        response = self.client.get(url)
        for value in (self.owner.passport_number, self.owner.address, self.owner.nationality):
            self.assertNotContains(response, value)

        administrator = User.objects.create_superuser(username='test_admin')
        for user in (self.user, administrator):
            self.client.force_login(user)
            response = self.client.get(url)
            for value in (self.owner.passport_number, self.owner.address, self.owner.nationality):
                self.assertContains(response, value)
            self.assertFalse(user.password in response.content.decode('utf-8'))

        response = self.client.get(reverse('owner_list'))
        self.assertContains(response, self.user.username)
        for value in (self.owner.passport_number, self.owner.address, self.owner.nationality):
            self.assertNotContains(response, value)

    def test_empty_profile_fields_and_missing_owner(self):
        self.owner.passport_number = ''
        self.owner.address = ''
        self.owner.nationality = ''
        self.owner.save()
        self.client.force_login(self.user)
        response = self.client.get(reverse('owner_detail', kwargs={'owner_id': self.owner.pk}))
        self.assertContains(response, 'Не указано', count=3)
        response = self.client.get(reverse('owner_detail', kwargs={'owner_id': 999999}))
        self.assertEqual(response.status_code, 404)

    def test_user_required_and_protected(self):
        with self.assertRaises(ProtectedError):
            self.user.delete()
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Owner.objects.create()
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Owner.objects.create(user=self.user)
        self.assertTrue(Owner.objects.filter(pk=self.owner.pk).exists())

    def test_admin_user_pages_and_profile_inline(self):
        administrator = User.objects.create_superuser(username='test_admin')
        self.client.force_login(administrator)
        response = self.client.get(reverse('admin:auth_user_change', args=[self.user.pk]))
        self.assertEqual(response.status_code, 200)
        formset = response.context['inline_admin_formsets'][0].formset
        self.assertEqual(formset.initial_form_count(), 1)
        for field in ('birth_date', 'passport_number', 'address', 'nationality'):
            self.assertIn(field, formset.forms[0].fields)

        for url in (
            reverse('admin:auth_user_change', args=[administrator.pk]),
            reverse('admin:auth_user_add'),
            reverse('admin:auth_user_password_change', args=[self.user.pk]),
            reverse('admin:auth_group_changelist'),
            reverse('admin:project_first_app_owner_add'),
        ):
            self.assertEqual(self.client.get(url).status_code, 200)
        self.assertFalse(Owner.objects.filter(user=administrator).exists())

    def test_car_crud_and_owner_relationships(self):
        data = {'plate_number': 'TEST', 'brand': 'Test', 'model': 'Temporary', 'color': 'Gray'}
        response = self.client.post(reverse('car_create'), data)
        self.assertRedirects(response, reverse('car_list'))
        car = Car.objects.get(plate_number='TEST')
        self.assertEqual(self.client.get(reverse('car_list')).status_code, 200)
        detail_url = reverse('car_detail', kwargs={'pk': car.pk})
        self.assertEqual(self.client.get(detail_url).status_code, 200)
        edit_url = reverse('car_update', kwargs={'pk': car.pk})
        response = self.client.get(edit_url)
        self.assertEqual(response.context['form'].initial['color'], 'Gray')
        data['color'] = 'Blue'
        self.assertRedirects(self.client.post(edit_url, data), detail_url)
        car.refresh_from_db()
        self.assertEqual(car.color, 'Blue')
        self.assertEqual(Car.objects.count(), 1)
        delete_url = reverse('car_delete', kwargs={'pk': car.pk})
        response = self.client.get(delete_url)
        self.assertContains(response, detail_url)
        self.assertTrue(Car.objects.filter(pk=car.pk).exists())
        self.assertRedirects(self.client.post(delete_url), reverse('car_list'))
        self.assertFalse(Car.objects.filter(pk=car.pk).exists())
        self.assertEqual(self.client.get(detail_url).status_code, 404)
        self.assertEqual(self.client.get(edit_url).status_code, 404)
        self.assertEqual(self.client.get(delete_url).status_code, 404)

        car = Car.objects.create(**data)
        ownership = Ownership.objects.create(owner=self.owner, car=car, start_date=timezone.now())
        license = DriverLicense.objects.create(
            owner=self.owner, license_number='TEST', license_type='B', issue_date=timezone.now()
        )
        self.assertEqual(self.owner.cars.get(), car)
        self.assertEqual(car.owners.get(), self.owner)
        self.assertIsNone(ownership.end_date)
        self.assertEqual(license.owner.user, self.user)
        self.assertEqual(str(self.owner), 'Владелец Учебный')
