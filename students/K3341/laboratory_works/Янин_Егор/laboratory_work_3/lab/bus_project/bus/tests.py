# type: ignore
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import (
    Bus,
    BusType,
    Driver,
    DriverClass,
    Route,
    SalaryRate,
    WorkSchedule,
)
from .models import User


class BusViewsTestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='test-user',
            password='test-password',
            role=User.Role.DISPATCHER,
        )
        self.client.force_authenticate(user=self.user) 

        self.bus_type = BusType.objects.create(type_name='Большой', capacity=80)
        self.active_bus = Bus.objects.create(
            registration_number='А123ВС 77',
            bus_type=self.bus_type,
            is_active=True,
        )
        self.inactive_bus = Bus.objects.create(
            registration_number='В456КМ 99',
            bus_type=self.bus_type,
            is_active=False,
        )

    def test_bus_list_creates_and_lists_only_active_buses(self):
        response = self.client.get(reverse('bus:bus-list'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['registration_number'], 'А123ВС 77')

        response = self.client.post(
            reverse('bus:bus-list'),
            {'registration_number': 'А789ВН 78', 'bus_type': self.bus_type.id},
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Bus.objects.filter(registration_number='А789ВН 78').exists())

    def test_bus_list_rejects_invalid_registration_number(self):
        response = self.client.post(
            reverse('bus:bus-list'),
            {'registration_number': 'invalid', 'bus_type': self.bus_type.id},
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('registration_number', response.data)

    def test_all_bus_list_includes_inactive_buses(self):
        response = self.client.get(reverse('bus:bus-list-all'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_bus_detail_updates_active_bus(self):
        url = reverse('bus:bus-detail', kwargs={'id': self.active_bus.id})

        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['registration_number'], 'А123ВС 77')

        response = self.client.patch(url, {'registration_number': 'А321ВН 50'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.active_bus.refresh_from_db()
        self.assertEqual(self.active_bus.registration_number, 'А321ВН 50')

    def test_bus_delete_performs_soft_delete(self):
        response = self.client.delete(
            reverse('bus:bus-delete', kwargs={'id': self.active_bus.id})
        )
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

        self.active_bus.refresh_from_db()
        self.assertFalse(self.active_bus.is_active)


class BusTypeViewsTestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='bus-type-user', password='test')
        self.client.force_authenticate(user=self.user)
        self.bus_type = BusType.objects.create(type_name='Средний', capacity=50)

    def test_bus_type_list_and_create(self):
        response = self.client.get(reverse('bus:bus-type-list'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        response = self.client.post(
            reverse('bus:bus-type-list'),
            {'type_name': 'Малый', 'capacity': 25},
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(BusType.objects.filter(type_name='Малый').exists())

    def test_bus_type_detail_updates_type(self):
        url = reverse('bus:bus-type-detail', kwargs={'id': self.bus_type.id})
        response = self.client.patch(url, {'capacity': 55}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.bus_type.refresh_from_db()
        self.assertEqual(self.bus_type.capacity, 55)


class RouteViewsTestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='route-user', password='test')
        self.client.force_authenticate(user=self.user)
        self.active_route = Route.objects.create(
            route_number='10',
            start_point='Площадь',
            end_point='Вокзал',
            movement_start='06:00',
            movement_end='23:00',
            interval_minutes=15,
            duration_minutes=40,
            is_active=True,
        )
        self.inactive_route = Route.objects.create(
            route_number='11',
            start_point='Север',
            end_point='Юг',
            movement_start='07:00',
            movement_end='22:00',
            interval_minutes=20,
            duration_minutes=50,
            is_active=False,
        )

    def test_route_list_and_create(self):
        response = self.client.get(reverse('bus:route-list'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

        response = self.client.post(
            reverse('bus:route-list'),
            {
                'route_number': '12',
                'start_point': 'Улица Мира',
                'end_point': 'Центр',
                'movement_start': '05:30',
                'movement_end': '23:30',
                'interval_minutes': 10,
                'duration_minutes': 35,
            },
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Route.objects.filter(route_number='12').exists())

    def test_all_route_list_includes_inactive_routes(self):
        response = self.client.get(reverse('bus:route-list-all'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_route_detail_updates_active_route(self):
        url = reverse('bus:route-detail', kwargs={'id': self.active_route.id})
        response = self.client.patch(url, {'interval_minutes': 12}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.active_route.refresh_from_db()
        self.assertEqual(self.active_route.interval_minutes, 12)

    def test_route_delete_performs_soft_delete(self):
        response = self.client.delete(
            reverse('bus:route-delete', kwargs={'id': self.active_route.id})
        )
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.active_route.refresh_from_db()
        self.assertFalse(self.active_route.is_active)


class DriverViewsTestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='driver-admin', password='test')
        self.client.force_authenticate(user=self.user)
        self.driver_class = DriverClass.objects.create(name='I класс')
        self.driver_user = User.objects.create_user(
            username='ivanov',
            password='test',
            role=User.Role.DRIVER,
        )
        self.active_driver = Driver.objects.create(
            user=self.driver_user,
            name='Иван',
            surname='Иванов',
            patronymic='Иванович',
            birth_date='1990-01-02',
            phone='+79991234567',
            passport_series='1234',
            passport_number='567890',
            passport_issued_by='ОВД',
            passport_issue_date='2010-01-02',
            hire_date='2020-01-02',
            salary='50000.00',
            is_active=True,
            driver_class=self.driver_class,
        )

    def test_driver_list_create_and_all_list(self):
        response = self.client.get(reverse('bus:driver-list'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

        new_user = User.objects.create_user(username='petrov', password='test')
        payload = {
            'user': new_user.id,
            'name': 'Петр',
            'surname': 'Петров',
            'patronymic': '',
            'birth_date': '1992-05-10',
            'phone': '+79990000000',
            'passport_series': '4321',
            'passport_number': '098765',
            'passport_issued_by': 'ОВД №2',
            'passport_issue_date': '2012-05-10',
            'hire_date': '2021-05-10',
            'salary': '45000.00',
            'driver_class': self.driver_class.id,
        }
        response = self.client.post(reverse('bus:driver-list'), payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Driver.objects.filter(surname='Петров').exists())

    def test_driver_create_rejects_invalid_passport_and_phone(self):
        new_user = User.objects.create_user(username='bad-driver', password='test')
        payload = {
            'user': new_user.id,
            'name': 'Тест',
            'surname': 'Тестов',
            'birth_date': '1990-01-01',
            'phone': '123',
            'passport_series': '12',
            'passport_number': '123',
            'passport_issued_by': 'ОВД',
            'passport_issue_date': '2010-01-01',
            'hire_date': '2020-01-01',
            'salary': '40000.00',
            'driver_class': self.driver_class.id,
        }
        response = self.client.post(reverse('bus:driver-list'), payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('phone', response.data)
        self.assertIn('passport_series', response.data)
        self.assertIn('passport_number', response.data)

    def test_driver_detail_updates_driver(self):
        url = reverse('bus:driver-detail', kwargs={'id': self.active_driver.id})
        response = self.client.patch(url, {'phone': '+79991112233'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.active_driver.refresh_from_db()
        self.assertEqual(self.active_driver.phone, '+79991112233')

    def test_driver_delete_performs_soft_delete(self):
        response = self.client.delete(
            reverse('bus:driver-delete', kwargs={'id': self.active_driver.id})
        )
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.active_driver.refresh_from_db()
        self.assertFalse(self.active_driver.is_active)


class DriverClassAndSalaryViewsTestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='salary-user', password='test')
        self.client.force_authenticate(user=self.user)
        self.driver_class = DriverClass.objects.create(name='II класс')

    def test_driver_class_list_and_create(self):
        response = self.client.get(reverse('bus:driver-class-list'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        response = self.client.post(
            reverse('bus:driver-class-list'),
            {'name': 'III класс'},
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_salary_rate_crud_and_range_validation(self):
        list_url = reverse('bus:salary-rate-list')
        response = self.client.post(
            list_url,
            {
                'driver_class': self.driver_class.id,
                'experience_from': 1,
                'experience_to': 5,
                'salary_amount': '50000.00',
            },
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        rate_id = response.data['id']

        detail_url = reverse('bus:salary-rate-detail', kwargs={'id': rate_id})
        response = self.client.patch(detail_url, {'salary_amount': '55000.00'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        response = self.client.patch(
            detail_url,
            {'experience_from': 10, 'experience_to': 5},
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        response = self.client.delete(detail_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(SalaryRate.objects.filter(id=rate_id).exists())


class WorkScheduleViewsTestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='schedule-user', password='test')
        self.client.force_authenticate(user=self.user)

        self.bus_type = BusType.objects.create(type_name='Экспресс', capacity=60)
        self.bus = Bus.objects.create(
            registration_number='К111АВ 77',
            bus_type=self.bus_type,
            is_active=True,
        )
        self.route = Route.objects.create(
            route_number='21',
            start_point='А',
            end_point='Б',
            movement_start='06:00',
            movement_end='23:00',
            interval_minutes=15,
            duration_minutes=30,
            is_active=True,
        )
        self.driver_class = DriverClass.objects.create(name='IV класс')
        self.driver_user = User.objects.create_user(username='schedule-driver', password='test')
        self.driver = Driver.objects.create(
            user=self.driver_user,
            name='Сергей',
            surname='Сергеев',
            birth_date='1985-01-01',
            phone='+79998887766',
            passport_series='1111',
            passport_number='222222',
            passport_issued_by='ОВД',
            passport_issue_date='2005-01-01',
            hire_date='2010-01-01',
            salary='60000.00',
            is_active=True,
            driver_class=self.driver_class,
        )

    def test_schedule_create_and_crud(self):
        response = self.client.post(
            reverse('bus:schedule-list'),
            {
                'driver': self.driver.id,
                'route': self.route.id,
                'bus': self.bus.id,
                'work_date': '2026-12-01',
                'shift_start': '08:00',
                'shift_end': '12:00',
                'note': 'Первая смена',
            },
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        schedule_id = response.data['id']

        detail_url = reverse('bus:schedule-detail', kwargs={'id': schedule_id})
        response = self.client.patch(detail_url, {'note': 'Обновленная смена'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        response = self.client.delete(detail_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(WorkSchedule.objects.filter(id=schedule_id).exists())

    def test_schedule_rejects_overlapping_assignment(self):
        WorkSchedule.objects.create(
            driver=self.driver,
            route=self.route,
            bus=self.bus,
            work_date='2026-12-01',
            shift_start='08:00',
            shift_end='12:00',
        )

        response = self.client.post(
            reverse('bus:schedule-list'),
            {
                'driver': self.driver.id,
                'route': self.route.id,
                'bus': self.bus.id,
                'work_date': '2026-12-01',
                'shift_start': '11:00',
                'shift_end': '15:00',
            },
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_schedule_rejects_inactive_bus(self):
        self.bus.is_active = False
        self.bus.save(update_fields=('is_active',))

        response = self.client.post(
            reverse('bus:schedule-list'),
            {
                'driver': self.driver.id,
                'route': self.route.id,
                'bus': self.bus.id,
                'work_date': '2026-12-02',
                'shift_start': '12:00',
                'shift_end': '16:00',
            },
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('bus', response.data)

    def test_schedule_rejects_shift_end_before_start(self):
        response = self.client.post(
            reverse('bus:schedule-list'),
            {
                'driver': self.driver.id,
                'route': self.route.id,
                'bus': self.bus.id,
                'work_date': '2026-12-02',
                'shift_start': '12:00',
                'shift_end': '10:00',
            },
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('shift_end', response.data)
