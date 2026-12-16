# type: ignore
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import (
    Bus,
    BusLineStatus,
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
        self.assertEqual(response.data['bus_type'], self.bus_type.id)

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

    def test_bus_list_filters_and_rejects_invalid_filter_values(self):
        response = self.client.get(
            reverse('bus:bus-list'),
            {'bus_type': self.bus_type.id, 'search': 'А123'},
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)
        self.assertEqual(
            [bus['id'] for bus in response.data],
            [self.active_bus.id],
        )

        response = self.client.get(
            reverse('bus:bus-list-all'),
            {'is_active': 'false'},
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)
        self.assertEqual(
            [bus['id'] for bus in response.data],
            [self.inactive_bus.id],
        )

        response = self.client.get(
            reverse('bus:bus-list'),
            {'bus_type': 'not-an-id'},
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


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

    def test_bus_type_list_filters_by_search_and_capacity(self):
        response = self.client.get(
            reverse('bus:bus-type-list'),
            {'search': 'Средний', 'capacity_max': 55},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual([item['id'] for item in response.data], [self.bus_type.id])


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

    def test_route_list_filters_by_text_and_movement_time(self):
        response = self.client.get(
            reverse('bus:route-list'),
            {'start_point': 'Площадь', 'movement_start_after': '06:00'},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            [route['id'] for route in response.data],
            [self.active_route.id],
        )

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
        self.assertEqual(response.data['driver_class'], self.driver_class.id)
        self.assertEqual(response.data['user'], self.driver_user.id)
        self.assertEqual(response.data['routes'], [])
        self.active_driver.refresh_from_db()
        self.assertEqual(self.active_driver.phone, '+79991112233')

    def test_driver_delete_performs_soft_delete(self):
        response = self.client.delete(
            reverse('bus:driver-delete', kwargs={'id': self.active_driver.id})
        )
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.active_driver.refresh_from_db()
        self.assertFalse(self.active_driver.is_active)

    def test_driver_list_filters_by_class_and_search(self):
        response = self.client.get(
            reverse('bus:driver-list'),
            {'driver_class': self.driver_class.id, 'search': 'Иван'},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            [driver['id'] for driver in response.data],
            [self.active_driver.id],
        )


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

    def test_driver_class_list_supports_search(self):
        response = self.client.get(
            reverse('bus:driver-class-list'),
            {'search': 'II'},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual([item['id'] for item in response.data], [self.driver_class.id])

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
        self.assertEqual(response.data['driver_class'], self.driver_class.id)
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

    def test_salary_rate_list_filters_by_class_experience_and_salary(self):
        rate = SalaryRate.objects.create(
            driver_class=self.driver_class,
            experience_from=1,
            experience_to=5,
            salary_amount='50000.00',
        )

        response = self.client.get(
            reverse('bus:salary-rate-list'),
            {
                'driver_class': self.driver_class.id,
                'experience_from_min': 1,
                'salary_min': '45000.00',
            },
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual([item['id'] for item in response.data], [rate.id])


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
        self.assertEqual(response.data['driver'], self.driver.id)
        self.assertEqual(response.data['route'], self.route.id)
        self.assertEqual(response.data['bus'], self.bus.id)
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

    def test_schedule_list_filters_by_date_and_rejects_invalid_date(self):
        schedule = WorkSchedule.objects.create(
            driver=self.driver,
            route=self.route,
            bus=self.bus,
            work_date='2026-12-16',
            shift_start='08:00',
            shift_end='12:00',
        )

        response = self.client.get(
            reverse('bus:schedule-list'),
            {'work_date': '2026-12-16', 'route': self.route.id},
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual([item['id'] for item in response.data], [schedule.id])

        response = self.client.get(
            reverse('bus:schedule-list'),
            {'work_date': 'not-a-date'},
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class BusLineStatusViewsTestCase(APITestCase):
    def setUp(self):
        user = User.objects.create_user(username='line-status-user', password='test')
        self.client.force_authenticate(user=user)

        bus_type = BusType.objects.create(type_name='Городской', capacity=50)
        self.bus = Bus.objects.create(
            registration_number='А123ВС 77',
            bus_type=bus_type,
        )
        self.route = Route.objects.create(
            route_number='25',
            start_point='Площадь',
            end_point='Вокзал',
            movement_start='06:00',
            movement_end='23:00',
            interval_minutes=15,
            duration_minutes=35,
        )

    def test_status_list_create_update_and_filter(self):
        create_response = self.client.post(
            reverse('bus:line-status-list'),
            {
                'bus': self.bus.id,
                'route': self.route.id,
                'service_date': '2026-12-16',
                'status': 'not_departed',
                'reason': 'technical_failure',
                'description': 'Неисправность двигателя',
            },
            format='json',
        )
        self.assertEqual(create_response.status_code, status.HTTP_201_CREATED)
        status_id = create_response.data['id']

        update_response = self.client.patch(
            reverse('bus:line-status-detail', kwargs={'id': status_id}),
            {
                'status': 'departed',
                'reason': '',
                'actual_departure': '06:15',
            },
            format='json',
        )
        self.assertEqual(update_response.status_code, status.HTTP_200_OK)

        list_response = self.client.get(
            reverse('bus:line-status-list'),
            {
                'service_date': '2026-12-16',
                'status': 'departed',
                'bus': self.bus.id,
                'route': self.route.id,
            },
        )
        self.assertEqual(list_response.status_code, status.HTTP_200_OK)
        self.assertEqual([item['id'] for item in list_response.data], [status_id])

    def test_status_list_rejects_invalid_date(self):
        response = self.client.get(
            reverse('bus:line-status-list'),
            {'service_date': 'not-a-date'},
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class RouteDriversReportViewsTestCase(APITestCase):
    def setUp(self):
        dispatcher = User.objects.create_user(
            username='report-dispatcher',
            password='test',
            role=User.Role.DISPATCHER,
        )
        self.client.force_authenticate(user=dispatcher)

        self.driver_class = DriverClass.objects.create(name='Отчетный класс')
        self.bus_type = BusType.objects.create(type_name='Отчетный автобус', capacity=40)
        self.first_bus = Bus.objects.create(
            registration_number='Р777ТТ 77',
            bus_type=self.bus_type,
        )
        self.second_bus = Bus.objects.create(
            registration_number='С888УУ 78',
            bus_type=self.bus_type,
        )

        self.route = self._create_route('31', is_active=True)
        self.empty_route = self._create_route('32', is_active=True)
        self.inactive_route = self._create_route('33', is_active=False)

        self.first_driver = self._create_driver('report-driver-1', is_active=True)
        self.second_driver = self._create_driver('report-driver-2', is_active=True)
        self.inactive_driver = self._create_driver('report-driver-3', is_active=False)

        WorkSchedule.objects.create(
            driver=self.first_driver,
            route=self.route,
            bus=self.first_bus,
            work_date='2026-12-02',
            shift_start='06:00',
            shift_end='12:00',
        )
        WorkSchedule.objects.create(
            driver=self.first_driver,
            route=self.route,
            bus=self.second_bus,
            work_date='2026-12-01',
            shift_start='12:00',
            shift_end='18:00',
        )
        WorkSchedule.objects.create(
            driver=self.second_driver,
            route=self.route,
            bus=self.second_bus,
            work_date='2026-12-01',
            shift_start='06:00',
            shift_end='12:00',
        )
        WorkSchedule.objects.create(
            driver=self.inactive_driver,
            route=self.route,
            bus=self.first_bus,
            work_date='2026-12-01',
            shift_start='18:00',
            shift_end='22:00',
        )

    def test_driver_and_route_many_to_many_relation_uses_work_schedules(self):
        self.assertCountEqual(self.first_driver.routes.all().distinct(), [self.route])
        self.assertCountEqual(
            self.route.drivers.all().distinct(),
            [self.first_driver, self.second_driver, self.inactive_driver],
        )

    def _create_route(self, route_number, is_active):
        return Route.objects.create(
            route_number=route_number,
            start_point='Площадь',
            end_point='Вокзал',
            movement_start='06:00',
            movement_end='23:00',
            interval_minutes=15,
            duration_minutes=35,
            is_active=is_active,
        )

    def _create_driver(self, username, is_active):
        user = User.objects.create_user(username=username, password='test')
        return Driver.objects.create(
            user=user,
            name=username,
            surname='Тестовый',
            birth_date='1990-01-01',
            phone='+79990000123',
            passport_series='1234',
            passport_number='123456',
            passport_issued_by='ОВД',
            passport_issue_date='2010-01-01',
            hire_date='2020-01-01',
            salary='50000.00',
            is_active=is_active,
            driver_class=self.driver_class,
        )

    def test_report_groups_active_drivers_and_orders_their_schedules(self):
        response = self.client.get(
            reverse('bus:route-drivers-report', kwargs={'id': self.route.id})
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['route']['id'], self.route.id)
        drivers = {driver['id']: driver for driver in response.data['drivers']}
        self.assertEqual(set(drivers), {self.first_driver.id, self.second_driver.id})

        first_driver_schedules = drivers[self.first_driver.id]['schedules']
        self.assertEqual(
            drivers[self.first_driver.id]['routes'],
            [self.route.id],
        )
        self.assertEqual(
            [schedule['work_date'] for schedule in first_driver_schedules],
            ['2026-12-01', '2026-12-02'],
        )
        self.assertEqual(
            [schedule['bus']['registration_number'] for schedule in first_driver_schedules],
            [self.second_bus.registration_number, self.first_bus.registration_number],
        )
        self.assertEqual(len(drivers[self.second_driver.id]['schedules']), 1)

    def test_report_returns_no_drivers_for_active_route_without_schedules(self):
        response = self.client.get(
            reverse('bus:route-drivers-report', kwargs={'id': self.empty_route.id})
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['drivers'], [])

    def test_report_returns_not_found_for_inactive_or_missing_route(self):
        inactive_response = self.client.get(
            reverse('bus:route-drivers-report', kwargs={'id': self.inactive_route.id})
        )
        missing_response = self.client.get(
            reverse('bus:route-drivers-report', kwargs={'id': 999999})
        )

        self.assertEqual(inactive_response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(
            inactive_response.data,
            {'detail': 'Active route not found.'},
        )
        self.assertEqual(missing_response.status_code, status.HTTP_404_NOT_FOUND)


class RouteMovementReportViewsTestCase(APITestCase):
    def setUp(self):
        dispatcher = User.objects.create_user(
            username='movement-report-dispatcher',
            password='test',
            role=User.Role.DISPATCHER,
        )
        self.client.force_authenticate(user=dispatcher)

        self.first_route = self._create_route('30', '07:00', '22:00', is_active=True)
        self.second_route = self._create_route('10', '05:30', '23:30', is_active=True)
        self.inactive_route = self._create_route('01', '06:00', '21:00', is_active=False)

    def _create_route(self, route_number, movement_start, movement_end, is_active):
        return Route.objects.create(
            route_number=route_number,
            start_point='Площадь',
            end_point='Вокзал',
            movement_start=movement_start,
            movement_end=movement_end,
            interval_minutes=15,
            duration_minutes=35,
            is_active=is_active,
        )

    def test_report_returns_only_active_routes_ordered_by_route_number(self):
        response = self.client.get(reverse('bus:route-movement-report'))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response.data,
            [
                {
                    'id': self.second_route.id,
                    'route_number': '10',
                    'movement_start': '05:30:00',
                    'movement_end': '23:30:00',
                },
                {
                    'id': self.first_route.id,
                    'route_number': '30',
                    'movement_start': '07:00:00',
                    'movement_end': '22:00:00',
                },
            ],
        )

    def test_report_filters_routes_by_movement_start(self):
        response = self.client.get(
            reverse('bus:route-movement-report'),
            {'movement_start_after': '06:00'},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            [route['id'] for route in response.data],
            [self.first_route.id],
        )


class DriversByClassReportViewsTestCase(APITestCase):
    def setUp(self):
        dispatcher = User.objects.create_user(
            username='class-report-dispatcher',
            password='test',
            role=User.Role.DISPATCHER,
        )
        self.client.force_authenticate(user=dispatcher)

        self.first_class = DriverClass.objects.create(name='А класс')
        self.second_class = DriverClass.objects.create(name='Б класс')
        self.empty_class = DriverClass.objects.create(name='В класс')

        self._create_driver('class-report-driver-1', self.first_class, is_active=True)
        self._create_driver('class-report-driver-2', self.first_class, is_active=True)
        self._create_driver('class-report-driver-3', self.first_class, is_active=False)
        self._create_driver('class-report-driver-4', self.second_class, is_active=True)

    def _create_driver(self, username, driver_class, is_active):
        user = User.objects.create_user(username=username, password='test')
        return Driver.objects.create(
            user=user,
            name=username,
            surname='Тестовый',
            birth_date='1990-01-01',
            phone='+79990000123',
            passport_series='1234',
            passport_number='123456',
            passport_issued_by='ОВД',
            passport_issue_date='2010-01-01',
            hire_date='2020-01-01',
            salary='50000.00',
            is_active=is_active,
            driver_class=driver_class,
        )

    def test_report_counts_only_active_drivers_and_includes_empty_classes(self):
        response = self.client.get(reverse('bus:drivers-by-class-report'))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response.data,
            [
                {
                    'id': self.first_class.id,
                    'name': 'А класс',
                    'active_driver_count': 2,
                },
                {
                    'id': self.second_class.id,
                    'name': 'Б класс',
                    'active_driver_count': 1,
                },
                {
                    'id': self.empty_class.id,
                    'name': 'В класс',
                    'active_driver_count': 0,
                },
            ],
        )


class FleetByBusTypeReportViewsTestCase(APITestCase):
    def setUp(self):
        dispatcher = User.objects.create_user(
            username='fleet-report-dispatcher',
            password='test',
            role=User.Role.DISPATCHER,
        )
        self.client.force_authenticate(user=dispatcher)

        self.bus_type = BusType.objects.create(type_name='Городской', capacity=50)
        self.bus = Bus.objects.create(
            registration_number='А111АА 77',
            bus_type=self.bus_type,
            is_active=True,
        )
        self.route = Route.objects.create(
            route_number='41',
            start_point='Север',
            end_point='Юг',
            movement_start='06:00',
            movement_end='23:00',
            interval_minutes=10,
            duration_minutes=45,
            is_active=True,
        )
        driver_class = DriverClass.objects.create(name='Городской класс')
        driver_user = User.objects.create_user(username='fleet-report-driver', password='test')
        self.driver = Driver.objects.create(
            user=driver_user,
            name='Иван',
            surname='Иванов',
            birth_date='1990-01-01',
            phone='+79990000000',
            passport_series='1234',
            passport_number='123456',
            passport_issued_by='ОВД',
            passport_issue_date='2010-01-01',
            hire_date='2020-01-01',
            salary='50000.00',
            is_active=True,
            driver_class=driver_class,
        )
        WorkSchedule.objects.create(
            driver=self.driver,
            route=self.route,
            bus=self.bus,
            work_date='2026-12-01',
            shift_start='08:00',
            shift_end='12:00',
        )

    def test_report_groups_route_with_bus_and_driver(self):
        response = self.client.get(
            reverse('bus:buses-by-type-report'),
            {'search': 'Городской', 'capacity_min': 40},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        bus_type = response.data[0]
        self.assertEqual(bus_type['type_name'], 'Городской')
        self.assertEqual(len(bus_type['routes']), 1)

        route = bus_type['routes'][0]
        self.assertEqual(route['route_number'], '41')
        self.assertEqual(route['start_point'], 'Север')
        self.assertEqual(route['end_point'], 'Юг')
        self.assertEqual(route['movement_start'], '06:00:00')
        self.assertEqual(route['interval_minutes'], 10)
        self.assertEqual(len(route['buses']), 1)
        self.assertEqual(route['buses'][0]['registration_number'], 'А111АА 77')
        self.assertEqual(len(route['drivers']), 1)
        self.assertEqual(route['drivers'][0]['id'], self.driver.id)
