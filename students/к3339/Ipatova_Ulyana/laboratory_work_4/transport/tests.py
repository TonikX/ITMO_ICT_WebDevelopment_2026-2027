from datetime import date, datetime, time, timedelta
from decimal import Decimal
from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase
from django.utils import timezone
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase, APIClient

from .models import (
    BusType, Bus, Route, PassportDriver, DriverClass, Driver,
    SalaryTariff, DriverAssignment, WorkShift,
)
from .serializers import (
    BusTypeSerializer, BusSerializer, RouteSerializer, PassportDriverSerializer,
    DriverClassSerializer, DriverSerializer, SalaryTariffSerializer,
    DriverAssignmentSerializer, WorkShiftSerializer,
    BusTypeDetailSerializer, DriverDetailSerializer,
)


class SerializerTests(TestCase):
    # Создаёт учебные записи только в отдельной тестовой базе Django.
    @classmethod
    def setUpTestData(cls):
        cls.bus_type = BusType.objects.create(type_name="ПАЗ", capacity=45)
        cls.bus = Bus.objects.create(
            registration_number="А101АА", bus_type=cls.bus_type,
            arrival_date="2020-01-01", write_off_date="2026-12-31",
        )
        cls.other_bus = Bus.objects.create(
            registration_number="А102АА", bus_type=cls.bus_type,
            arrival_date="2020-01-01",
        )
        cls.route = Route.objects.create(
            route_number=15, start_point="Вокзал", end_point="Центр",
            service_start_time=time(6, 0), service_end_time=time(23, 0),
            interval_minutes=15, duration_minutes=40,
        )
        cls.other_route = Route.objects.create(
            route_number=24, start_point="Центр", end_point="Аэропорт",
            service_start_time=time(5, 30), service_end_time=time(22, 30),
            interval_minutes=20, duration_minutes=55,
        )
        cls.driver_class = DriverClass.objects.create(class_name="1 класс")
        drivers = []
        for number in (1, 2):
            passport = PassportDriver.objects.create(
                passport_series="0000", passport_number=str(number),
                passport_issue_date="2015-01-01", passport_issued_by="Учебный пример",
            )
            driver = Driver.objects.create(
                last_name="Учебный", first_name="Водитель", birth_date="1990-01-01",
                passport=passport, driver_class=cls.driver_class,
                employment_date="2020-01-01", dismissal_date="2026-12-31",
            )
            drivers.append(driver)
        cls.driver = drivers[0]
        cls.other_driver = drivers[1]
        cls.free_passport = PassportDriver.objects.create(
            passport_series="0000", passport_number="3",
            passport_issue_date="2015-01-01", passport_issued_by="Учебный пример",
        )
        cls.user = User.objects.create_user(username="test_driver")
        cls.driver.user = cls.user
        cls.driver.save()
        cls.tariff = SalaryTariff.objects.create(
            driver_class=cls.driver_class, experience_from_month=0,
            experience_to_month=35, monthly_salary="65000.00",
        )
        cls.assignment = DriverAssignment.objects.create(
            driver=cls.driver, bus=cls.bus, route=cls.route,
            start_date="2026-01-01", end_date="2026-12-31",
        )
        DriverAssignment.objects.create(
            driver=cls.driver, bus=cls.bus, route=cls.route,
            start_date="2025-01-01", end_date="2025-12-31",
        )
        DriverAssignment.objects.create(
            driver=cls.driver, bus=cls.other_bus, route=cls.other_route,
            start_date="2024-01-01", end_date="2024-12-31",
        )
        cls.other_assignment = DriverAssignment.objects.create(
            driver=cls.other_driver, bus=cls.other_bus, route=cls.other_route,
            start_date="2026-01-01", end_date="2026-12-31",
        )
        cls.shift = WorkShift.objects.create(
            assignment=cls.assignment,
            planned_start_at=datetime.fromisoformat("2026-11-26T06:00:00+03:00"),
            planned_end_at=datetime.fromisoformat("2026-11-26T14:00:00+03:00"),
            status="completed", actual_driver=cls.driver, actual_bus=cls.bus,
        )
        for instance in (
            cls.bus, cls.other_bus, cls.driver, cls.other_driver,
            cls.assignment, cls.other_assignment,
        ):
            instance.refresh_from_db()

    # Проверяет создание и частичное обновление через все девять сериализаторов.
    def test_create_and_update_all_models(self):
        examples = [
            (BusTypeSerializer, {"type_name": "ЛиАЗ", "capacity": 100}, {"capacity": 90}),
            (BusSerializer, {
                "registration_number": "В201ВВ", "bus_type": self.bus_type.pk,
                "arrival_date": "2026-01-01",
            }, {"write_off_date": "2026-12-31"}),
            (RouteSerializer, {
                "route_number": 31, "start_point": "Парк", "end_point": "Центр",
                "service_start_time": "07:00", "service_end_time": "21:00",
                "interval_minutes": 10, "duration_minutes": 30,
            }, {"is_active": False}),
            (PassportDriverSerializer, {
                "passport_series": "0000", "passport_number": "4",
                "passport_issue_date": "2015-01-01", "passport_issued_by": "Учебный пример",
            }, {"passport_issued_by": "Другой учебный пример"}),
            (DriverClassSerializer, {"class_name": "2 класс"}, {"class_name": "3 класс"}),
            (DriverSerializer, {
                "last_name": "Новый", "first_name": "Водитель", "birth_date": "1995-01-01",
                "passport": self.free_passport.pk, "driver_class": self.driver_class.pk,
                "employment_date": "2026-01-01",
            }, {"middle_name": "Иванович"}),
            (SalaryTariffSerializer, {
                "driver_class": self.driver_class.pk, "experience_from_month": 36,
                "experience_to_month": None, "monthly_salary": "75000.00",
            }, {"monthly_salary": "76000.00"}),
            (DriverAssignmentSerializer, {
                "driver": self.other_driver.pk, "bus": self.other_bus.pk,
                "route": self.route.pk, "start_date": "2025-01-01", "end_date": "2025-06-30",
            }, {"end_date": "2025-12-31"}),
            (WorkShiftSerializer, {
                "assignment": self.assignment.pk,
                "planned_start_at": "2026-11-28T06:00:00+03:00",
                "planned_end_at": "2026-11-28T14:00:00+03:00",
            }, {"planned_end_at": "2026-11-28T15:00:00+03:00"}),
        ]
        for serializer_class, data, changes in examples:
            with self.subTest(serializer=serializer_class.__name__):
                serializer = serializer_class(data=data)
                self.assertTrue(serializer.is_valid(), serializer.errors)
                instance = serializer.save()
                self.assertIsNotNone(instance.pk)
                serializer = serializer_class(instance, data=changes, partial=True)
                self.assertTrue(serializer.is_valid(), serializer.errors)
                serializer.save()
                instance.refresh_from_db()
                for field, value in serializer.validated_data.items():
                    self.assertEqual(getattr(instance, field), value)
                primary_key = instance._meta.pk.name
                self.assertEqual(serializer_class(instance).data[primary_key], instance.pk)

    # Проверяет представление существующих объектов и автоматических первичных ключей.
    def test_existing_objects_and_primary_keys(self):
        examples = [
            (BusTypeSerializer, self.bus_type), (BusSerializer, self.bus),
            (RouteSerializer, self.route), (PassportDriverSerializer, self.driver.passport),
            (DriverClassSerializer, self.driver_class), (DriverSerializer, self.driver),
            (SalaryTariffSerializer, self.tariff),
            (DriverAssignmentSerializer, self.assignment), (WorkShiftSerializer, self.shift),
        ]
        for serializer_class, instance in examples:
            with self.subTest(serializer=serializer_class.__name__):
                serializer = serializer_class(instance)
                primary_key = instance._meta.pk.name
                self.assertTrue(serializer.fields[primary_key].read_only)
                self.assertFalse(serializer.fields[primary_key].required)
                self.assertEqual(serializer.data[primary_key], instance.pk)
        self.assertEqual(BusSerializer(self.bus).data["bus_type"], self.bus_type.pk)
        self.assertEqual(DriverSerializer(self.driver).data["passport"], self.driver.passport_id)

    # Проверяет запрет нулевых и отрицательных значений и допустимость единицы.
    def test_positive_values(self):
        examples = [
            (BusTypeSerializer, self.bus_type, "capacity"),
            (RouteSerializer, self.route, "interval_minutes"),
            (RouteSerializer, self.route, "duration_minutes"),
            (RouteSerializer, self.route, "route_number"),
            (SalaryTariffSerializer, self.tariff, "monthly_salary"),
        ]
        for serializer_class, instance, field in examples:
            for value in (0, -1, 1):
                with self.subTest(field=field, value=value):
                    serializer = serializer_class(instance, data={field: value}, partial=True)
                    self.assertEqual(serializer.is_valid(), value == 1, serializer.errors)

    # Проверяет обе стороны периода при PATCH, равные даты и очистку даты окончания.
    def test_date_periods_with_partial_updates(self):
        examples = [
            (BusSerializer, self.bus, "arrival_date", "write_off_date"),
            (DriverSerializer, self.driver, "employment_date", "dismissal_date"),
            (DriverAssignmentSerializer, self.assignment, "start_date", "end_date"),
        ]
        for serializer_class, instance, start_field, end_field in examples:
            cases = [
                ({start_field: "2027-01-01"}, False),
                ({end_field: "2019-01-01"}, False),
                ({start_field: "2026-12-31", end_field: "2026-12-31"}, True),
                ({end_field: None}, serializer_class != DriverAssignmentSerializer),
            ]
            for changes, expected in cases:
                with self.subTest(serializer=serializer_class.__name__, changes=changes):
                    serializer = serializer_class(instance, data=changes, partial=True)
                    self.assertEqual(serializer.is_valid(), expected, serializer.errors)

    # Проверяет границы тарифа, включая открытый диапазон и частичное обновление.
    def test_tariff_experience_range(self):
        cases = [
            ({"experience_from_month": 36}, False),
            ({"experience_from_month": 35}, True),
            ({"experience_to_month": None}, True),
            ({"experience_from_month": 10, "experience_to_month": 9}, False),
            ({"experience_from_month": 10, "experience_to_month": 10}, True),
        ]
        for changes, expected in cases:
            with self.subTest(changes=changes):
                serializer = SalaryTariffSerializer(self.tariff, data=changes, partial=True)
                self.assertEqual(serializer.is_valid(), expected, serializer.errors)

    # Проверяет порядок времени смены при изменении только одной из границ.
    def test_shift_times_with_partial_updates(self):
        cases = [
            ({"planned_end_at": "2026-11-26T06:00:00+03:00"}, False),
            ({"planned_end_at": "2026-11-26T05:00:00+03:00"}, False),
            ({"planned_start_at": "2026-11-26T15:00:00+03:00"}, False),
            ({"planned_end_at": "2026-11-26T15:00:00+03:00"}, True),
        ]
        for changes, expected in cases:
            with self.subTest(changes=changes):
                serializer = WorkShiftSerializer(self.shift, data=changes, partial=True)
                self.assertEqual(serializer.is_valid(), expected, serializer.errors)

    # Проверяет обязательные фактические данные выполненной смены при создании.
    def test_completed_shift_creation(self):
        for actual_driver in (None, self.driver.pk):
            for actual_bus in (None, self.bus.pk):
                with self.subTest(driver=actual_driver, bus=actual_bus):
                    serializer = WorkShiftSerializer(data={
                        "assignment": self.assignment.pk,
                        "planned_start_at": "2026-11-28T06:00:00+03:00",
                        "planned_end_at": "2026-11-28T14:00:00+03:00",
                        "status": "completed", "actual_driver": actual_driver,
                        "actual_bus": actual_bus,
                    })
                    expected = actual_driver is not None and actual_bus is not None
                    self.assertEqual(serializer.is_valid(), expected, serializer.errors)

    # Проверяет сохранённые фактические данные выполненной смены при PATCH.
    def test_completed_shift_partial_update(self):
        for field in ("actual_driver", "actual_bus"):
            with self.subTest(field=field):
                serializer = WorkShiftSerializer(self.shift, data={field: None}, partial=True)
                self.assertFalse(serializer.is_valid())
        serializer = WorkShiftSerializer(self.shift, data={"status": "completed"}, partial=True)
        self.assertTrue(serializer.is_valid(), serializer.errors)

    # Проверяет причину отмены и отсутствие обоих фактических участников.
    def test_cancelled_shift(self):
        cases = [
            ({"status": "cancelled"}, False),
            ({"status": "cancelled", "deviation_reason": "bus_breakdown"}, False),
            ({"status": "cancelled", "deviation_reason": "driver_absence",
              "actual_driver": None}, False),
            ({"status": "cancelled", "deviation_reason": "bus_breakdown",
              "actual_bus": None}, False),
            ({"status": "cancelled", "deviation_reason": "driver_absence",
              "actual_driver": None, "actual_bus": None}, True),
        ]
        for changes, expected in cases:
            with self.subTest(changes=changes):
                serializer = WorkShiftSerializer(self.shift, data=changes, partial=True)
                self.assertEqual(serializer.is_valid(), expected, serializer.errors)

    # Проверяет объяснение замены, в том числе после изменения самого назначения.
    def test_shift_replacements(self):
        for changes in (
            {"actual_driver": self.other_driver.pk},
            {"actual_bus": self.other_bus.pk},
            {"assignment": self.other_assignment.pk},
        ):
            with self.subTest(changes=changes):
                serializer = WorkShiftSerializer(self.shift, data=changes, partial=True)
                self.assertFalse(serializer.is_valid())
                self.assertIn("deviation_reason", serializer.errors)
                changes_with_reason = changes.copy()
                changes_with_reason["deviation_reason"] = "other"
                serializer = WorkShiftSerializer(self.shift, data=changes_with_reason, partial=True)
                self.assertTrue(serializer.is_valid(), serializer.errors)

    # Проверяет, что при PATCH нельзя стереть причину уже сохранённой замены.
    def test_replacement_reason_cannot_be_cleared(self):
        self.shift.actual_bus = self.other_bus
        self.shift.deviation_reason = "bus_breakdown"
        self.shift.save()
        serializer = WorkShiftSerializer(
            self.shift, data={"deviation_reason": ""}, partial=True,
        )
        self.assertFalse(serializer.is_valid())
        serializer = WorkShiftSerializer(
            self.shift, data={"planned_end_at": "2026-11-26T15:00:00+03:00"}, partial=True,
        )
        self.assertTrue(serializer.is_valid(), serializer.errors)

    # Проверяет вложенные автобусы через обратную связь buses.
    def test_nested_buses(self):
        data = BusTypeDetailSerializer(self.bus_type).data
        self.assertEqual(data["capacity"], 45)
        self.assertEqual(len(data["buses"]), 2)
        bus_ids = []
        for bus in data["buses"]:
            bus_ids.append(bus["bus_id"])
            self.assertEqual(bus["bus_type"], self.bus_type.pk)
            self.assertIn("arrival_date", bus)
            self.assertIn("write_off_date", bus)
        self.assertCountEqual(bus_ids, [self.bus.pk, self.other_bus.pk])

    # Проверяет уникальные маршруты водителя, включая исторические назначения.
    def test_nested_routes_without_duplicates(self):
        data = DriverDetailSerializer(self.driver).data
        self.assertEqual(len(data["routes"]), 2)
        route_ids = []
        for route in data["routes"]:
            route_ids.append(route["route_id"])
            self.assertIn("duration_minutes", route)
            self.assertIn("service_start_time", route)
        self.assertCountEqual(route_ids, [self.route.pk, self.other_route.pk])
        self.assertTrue(DriverDetailSerializer().fields["routes"].read_only)
        self.assertTrue(BusTypeDetailSerializer().fields["buses"].read_only)

    # Проверяет пустые вложенные списки при отсутствии связанных записей.
    def test_empty_nested_lists(self):
        bus_type = BusType.objects.create(type_name="Без автобусов", capacity=19)
        self.assertEqual(BusTypeDetailSerializer(bus_type).data["buses"], [])
        self.assertEqual(DriverDetailSerializer(self.other_driver).data["routes"][0]["route_id"], self.other_route.pk)
        DriverAssignment.objects.filter(driver=self.other_driver).delete()
        self.assertEqual(DriverDetailSerializer(self.other_driver).data["routes"], [])

    # Проверяет невозможность изменения учётной записи и маршрутов через водителя.
    def test_driver_user_and_routes_are_not_writable(self):
        for serializer_class in (DriverSerializer, DriverDetailSerializer):
            with self.subTest(serializer=serializer_class.__name__):
                serializer = serializer_class(
                    self.driver, data={"user": None, "routes": []}, partial=True,
                )
                self.assertTrue(serializer.is_valid(), serializer.errors)
                self.assertNotIn("user", serializer.validated_data)
                self.assertNotIn("routes", serializer.validated_data)
                serializer.save()
                self.driver.refresh_from_db()
                self.assertEqual(self.driver.user_id, self.user.pk)
                self.assertEqual(self.driver.assignments.count(), 3)

    # Проверяет стандартные ограничения DRF для ссылок, уникальности и статусов.
    def test_automatic_model_validation(self):
        cases = [
            (BusSerializer, self.bus, {"bus_type": 999999}),
            (BusSerializer, self.bus, {"registration_number": self.other_bus.registration_number}),
            (PassportDriverSerializer, self.free_passport, {
                "passport_series": self.driver.passport.passport_series,
                "passport_number": self.driver.passport.passport_number,
            }),
            (DriverSerializer, self.driver, {"passport": self.other_driver.passport_id}),
            (WorkShiftSerializer, self.shift, {"status": "unknown"}),
            (WorkShiftSerializer, self.shift, {"deviation_reason": "unknown"}),
        ]
        for serializer_class, instance, changes in cases:
            with self.subTest(serializer=serializer_class.__name__, changes=changes):
                serializer = serializer_class(instance, data=changes, partial=True)
                self.assertFalse(serializer.is_valid())

    # Проверяет будущие даты и порядок рождения и трудоустройства при PATCH.
    def test_birth_passport_and_employment_dates(self):
        today = timezone.localdate()
        tomorrow = today + timedelta(days=1)
        serializer = PassportDriverSerializer(
            self.free_passport, data={"passport_issue_date": today.isoformat()}, partial=True,
        )
        self.assertTrue(serializer.is_valid(), serializer.errors)
        serializer = PassportDriverSerializer(
            self.free_passport, data={"passport_issue_date": tomorrow.isoformat()}, partial=True,
        )
        self.assertFalse(serializer.is_valid())
        for changes in (
            {"birth_date": tomorrow.isoformat()}, {"birth_date": "2020-01-01"},
            {"employment_date": "1990-01-01"}, {"employment_date": "1989-12-31"},
        ):
            with self.subTest(changes=changes):
                serializer = DriverSerializer(self.driver, data=changes, partial=True)
                self.assertFalse(serializer.is_valid())

    # Проверяет включительные и открытые границы тарифов без требования непрерывности.
    def test_tariff_overlap_ranges(self):
        for lower, upper, expected in (
            (0, 35, False), (20, 40, False), (35, 59, False),
            (36, 59, True), (60, None, True), (30, None, False),
        ):
            with self.subTest(lower=lower, upper=upper):
                serializer = SalaryTariffSerializer(data={
                    "driver_class": self.driver_class.pk, "experience_from_month": lower,
                    "experience_to_month": upper, "monthly_salary": "70000.00",
                })
                self.assertEqual(serializer.is_valid(), expected, serializer.errors)
        SalaryTariff.objects.create(
            driver_class=self.driver_class, experience_from_month=60,
            experience_to_month=None, monthly_salary="90000.00",
        )
        serializer = SalaryTariffSerializer(data={
            "driver_class": self.driver_class.pk, "experience_from_month": 100,
            "experience_to_month": 120, "monthly_salary": "95000.00",
        })
        self.assertFalse(serializer.is_valid())

    # Проверяет разные классы, изменение границ и исключение редактируемого тарифа.
    def test_tariff_overlap_updates(self):
        other_class = DriverClass.objects.create(class_name="2 класс")
        tariff = SalaryTariff.objects.create(
            driver_class=other_class, experience_from_month=0,
            experience_to_month=35, monthly_salary="50000.00",
        )
        serializer = SalaryTariffSerializer(tariff, data={"monthly_salary": "51000.00"}, partial=True)
        self.assertTrue(serializer.is_valid(), serializer.errors)
        serializer = SalaryTariffSerializer(tariff, data={"driver_class": self.driver_class.pk}, partial=True)
        self.assertFalse(serializer.is_valid())
        SalaryTariff.objects.create(
            driver_class=self.driver_class, experience_from_month=36,
            experience_to_month=59, monthly_salary="75000.00",
        )
        for changes in ({"experience_to_month": 36}, {"experience_to_month": None}):
            serializer = SalaryTariffSerializer(self.tariff, data=changes, partial=True)
            self.assertFalse(serializer.is_valid())

    # Проверяет пересечения назначений и ограничения датами водителя и автобуса.
    def test_assignment_periods(self):
        for start, end, expected in (
            ("2019-01-01", "2019-12-31", False),
            ("2027-01-01", "2027-12-31", False),
            ("2026-02-01", "2026-03-01", False),
            ("2023-01-01", "2024-01-01", False),
            ("2023-01-01", "2023-12-31", True), ("2023-01-01", None, False),
        ):
            serializer = DriverAssignmentSerializer(data={
                "driver": self.driver.pk, "bus": self.bus.pk, "route": self.route.pk,
                "start_date": start, "end_date": end,
            })
            self.assertEqual(serializer.is_valid(), expected, serializer.errors)
        serializer = DriverAssignmentSerializer(
            self.other_assignment, data={"bus": self.bus.pk}, partial=True,
        )
        self.assertTrue(serializer.is_valid(), serializer.errors)
        self.other_bus.arrival_date = date(2025, 1, 1)
        self.other_bus.save()
        serializer = DriverAssignmentSerializer(data={
            "driver": self.other_driver.pk, "bus": self.other_bus.pk, "route": self.route.pk,
            "start_date": "2024-01-01", "end_date": "2024-12-31",
        })
        self.assertFalse(serializer.is_valid())

    # Проверяет бессрочное назначение и пересечение с его неограниченным окончанием.
    def test_open_assignments(self):
        for dismissal, write_off, expected in (
            (None, None, True), (date(2026, 12, 31), None, False),
            (None, date(2026, 12, 31), False),
        ):
            self.other_driver.dismissal_date = dismissal
            self.other_driver.save()
            self.other_bus.write_off_date = write_off
            self.other_bus.save()
            self.other_assignment.refresh_from_db()
            serializer = DriverAssignmentSerializer(
                self.other_assignment, data={"end_date": None}, partial=True,
            )
            self.assertEqual(serializer.is_valid(), expected, serializer.errors)
        self.other_driver.dismissal_date = None
        self.other_driver.save()
        self.other_bus.write_off_date = None
        self.other_bus.save()
        self.other_assignment.end_date = None
        self.other_assignment.save()
        serializer = DriverAssignmentSerializer(data={
            "driver": self.other_driver.pk, "bus": self.other_bus.pk, "route": self.route.pk,
            "start_date": "2027-01-01", "end_date": "2027-12-31",
        })
        self.assertFalse(serializer.is_valid())

    # Проверяет историческое назначение и закрытие назначения на неактивном маршруте.
    def test_historical_and_inactive_assignments(self):
        self.route.is_active = False
        self.route.save()
        self.driver.dismissal_date = date(2026, 11, 1)
        self.driver.save()
        self.bus.write_off_date = date(2026, 11, 1)
        self.bus.save()
        serializer = DriverAssignmentSerializer(data={
            "driver": self.driver.pk, "bus": self.bus.pk, "route": self.route.pk,
            "start_date": "2023-01-01", "end_date": "2023-12-31",
        })
        self.assertTrue(serializer.is_valid(), serializer.errors)
        serializer = DriverAssignmentSerializer(
            self.assignment, data={"end_date": "2026-11-01"}, partial=True,
        )
        self.assertTrue(serializer.is_valid(), serializer.errors)
        self.other_route.is_active = False
        self.other_route.save()
        self.other_driver.dismissal_date = None
        self.other_driver.save()
        tomorrow = timezone.localdate() + timedelta(days=1)
        for start in (timezone.localdate(), tomorrow):
            serializer = DriverAssignmentSerializer(data={
                "driver": self.other_driver.pk, "bus": self.other_bus.pk,
                "route": self.other_route.pk, "start_date": start.isoformat(),
            })
            self.assertFalse(serializer.is_valid())
            self.assertIn("неактивный", str(serializer.errors))

    # Проверяет даты смены по московскому времени, включая ночные и бессрочные назначения.
    def test_shift_assignment_dates(self):
        for start, end, expected in (
            ("2025-12-31T22:00:00+03:00", "2026-01-01T02:00:00+03:00", False),
            ("2026-12-31T20:00:00Z", "2026-12-31T20:59:00Z", True),
            ("2026-12-31T20:00:00Z", "2026-12-31T22:00:00Z", False),
            ("2026-11-27T22:00:00+03:00", "2026-11-28T02:00:00+03:00", True),
        ):
            serializer = WorkShiftSerializer(self.shift, data={
                "planned_start_at": start, "planned_end_at": end,
            }, partial=True)
            self.assertEqual(serializer.is_valid(), expected, serializer.errors)
        self.assignment.end_date = None
        self.assignment.save()
        self.shift.refresh_from_db()
        serializer = WorkShiftSerializer(self.shift, data={
            "status": "planned",
            "planned_start_at": "2027-01-01T06:00:00+03:00",
            "planned_end_at": "2027-01-01T14:00:00+03:00",
        }, partial=True)
        self.assertTrue(serializer.is_valid(), serializer.errors)

    # Проверяет занятость водителя и автобуса с учётом статуса сравниваемой смены.
    def test_shift_overlaps_by_status(self):
        for existing_status in ("planned", "completed"):
            self.shift.status = existing_status
            self.shift.save()
            for status in ("planned", "completed"):
                for driver, bus in (
                    (self.driver, self.other_bus), (self.other_driver, self.bus),
                ):
                    with self.subTest(existing=existing_status, status=status, driver=driver.pk, bus=bus.pk):
                        serializer = WorkShiftSerializer(data={
                            "assignment": self.assignment.pk, "status": status,
                            "planned_start_at": "2026-11-26T07:00:00+03:00",
                            "planned_end_at": "2026-11-26T13:00:00+03:00",
                            "actual_driver": driver.pk, "actual_bus": bus.pk, "deviation_reason": "other",
                        })
                        self.assertFalse(serializer.is_valid())
        self.shift.status = "cancelled"
        self.shift.actual_driver = None
        self.shift.actual_bus = None
        self.shift.deviation_reason = "driver_absence"
        self.shift.save()
        serializer = WorkShiftSerializer(data={
            "assignment": self.assignment.pk, "status": "planned",
            "planned_start_at": "2026-11-26T06:00:00+03:00",
            "planned_end_at": "2026-11-26T14:00:00+03:00",
        })
        self.assertTrue(serializer.is_valid(), serializer.errors)

    # Проверяет фактическую замену и соседние смены без пересечения.
    def test_replacement_and_adjacent_shifts(self):
        self.shift.actual_driver = self.other_driver
        self.shift.actual_bus = self.other_bus
        self.shift.deviation_reason = "other"
        self.shift.save()
        data = {
            "assignment": self.assignment.pk, "status": "completed",
            "planned_start_at": "2026-11-26T06:00:00+03:00",
            "planned_end_at": "2026-11-26T14:00:00+03:00",
            "actual_driver": self.driver.pk, "actual_bus": self.bus.pk,
        }
        serializer = WorkShiftSerializer(data=data)
        self.assertTrue(serializer.is_valid(), serializer.errors)
        data.update(actual_driver=self.other_driver.pk, actual_bus=self.other_bus.pk, deviation_reason="other")
        serializer = WorkShiftSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        data.update(planned_start_at="2026-11-26T14:00:00+03:00", planned_end_at="2026-11-26T21:00:00+03:00")
        serializer = WorkShiftSerializer(data=data)
        self.assertTrue(serializer.is_valid(), serializer.errors)
        self.shift.status = "planned"
        self.shift.save()
        data.update(planned_start_at="2026-11-26T06:00:00+03:00", planned_end_at="2026-11-26T14:00:00+03:00")
        serializer = WorkShiftSerializer(data=data)
        self.assertTrue(serializer.is_valid(), serializer.errors)

    # Проверяет полное обновление всех моделей без ложного сравнения с собой.
    def test_full_updates(self):
        for serializer_class, instance in (
            (BusTypeSerializer, self.bus_type), (BusSerializer, self.bus),
            (RouteSerializer, self.route), (PassportDriverSerializer, self.driver.passport),
            (DriverClassSerializer, self.driver_class), (DriverSerializer, self.driver),
            (SalaryTariffSerializer, self.tariff),
            (DriverAssignmentSerializer, self.assignment), (WorkShiftSerializer, self.shift),
        ):
            serializer = serializer_class(instance, data=dict(serializer_class(instance).data))
            self.assertTrue(serializer.is_valid(), serializer.errors)
            serializer.save()

    # Проверяет новые ограничения при создании и полном обновлении записей.
    def test_invalid_create_and_full_update(self):
        tomorrow = (timezone.localdate() + timedelta(days=1)).isoformat()
        for serializer_class, instance, changes in (
            (RouteSerializer, self.route, {"route_number": 0}),
            (PassportDriverSerializer, self.free_passport, {"passport_issue_date": tomorrow}),
            (DriverSerializer, self.driver, {"birth_date": tomorrow}),
            (DriverSerializer, self.driver, {"employment_date": "1990-01-01"}),
            (SalaryTariffSerializer, self.tariff, {"experience_from_month": 40}),
            (DriverAssignmentSerializer, self.assignment, {"start_date": "2019-01-01"}),
            (WorkShiftSerializer, self.shift, {"planned_end_at": "2027-01-02T14:00:00+03:00"}),
        ):
            with self.subTest(serializer=serializer_class.__name__, changes=changes):
                data = dict(serializer_class(instance).data)
                data.update(changes)
                serializer = serializer_class(instance, data=data)
                self.assertFalse(serializer.is_valid())
                if serializer_class == DriverSerializer:
                    data["passport"] = self.free_passport.pk
                serializer = serializer_class(data=data)
                self.assertFalse(serializer.is_valid())

    # Проверяет запрет перевода и возобновления назначения на неактивном маршруте.
    def test_inactive_route_on_put_and_patch(self):
        self.other_route.is_active = False
        self.other_route.save()
        for partial in (False, True):
            data = {"route": self.other_route.pk, "end_date": timezone.localdate().isoformat()}
            if not partial:
                full_data = dict(DriverAssignmentSerializer(self.assignment).data)
                full_data.update(data)
                data = full_data
            serializer = DriverAssignmentSerializer(self.assignment, data=data, partial=partial)
            self.assertFalse(serializer.is_valid())
            self.assertIn("неактивный", str(serializer.errors))
        historical = self.driver.assignments.get(start_date="2024-01-01")
        serializer = DriverAssignmentSerializer(
            historical, data=dict(DriverAssignmentSerializer(historical).data),
        )
        self.assertTrue(serializer.is_valid(), serializer.errors)
        for partial in (False, True):
            data = {"end_date": "2026-12-31"}
            if not partial:
                data = dict(DriverAssignmentSerializer(historical).data)
                data["end_date"] = "2026-12-31"
            serializer = DriverAssignmentSerializer(historical, data=data, partial=partial)
            self.assertFalse(serializer.is_valid())
            self.assertIn("неактивный", str(serializer.errors))

    # Проверяет возможность завершить назначение после деактивации его маршрута.
    def test_close_assignment_on_inactive_route(self):
        self.route.is_active = False
        self.route.save()
        for partial in (False, True):
            data = {"end_date": timezone.localdate().isoformat()}
            if not partial:
                data = dict(DriverAssignmentSerializer(self.assignment).data)
                data["end_date"] = timezone.localdate().isoformat()
            serializer = DriverAssignmentSerializer(self.assignment, data=data, partial=partial)
            self.assertTrue(serializer.is_valid(), serializer.errors)
        serializer.save()
        serializer = DriverAssignmentSerializer(
            self.assignment, data={"end_date": "2026-12-31"}, partial=True,
        )
        self.assertFalse(serializer.is_valid())

    # Проверяет даты фактических участников при создании, PUT и PATCH выполненной смены.
    def test_completed_shift_participant_dates(self):
        for participant, field, value, expected in (
            (self.other_driver, "employment_date", date(2026, 11, 27), False),
            (self.other_driver, "employment_date", date(2026, 11, 26), True),
            (self.other_driver, "dismissal_date", date(2026, 11, 25), False),
            (self.other_driver, "dismissal_date", date(2026, 11, 26), True),
            (self.other_driver, "dismissal_date", None, True),
            (self.other_bus, "arrival_date", date(2026, 11, 27), False),
            (self.other_bus, "arrival_date", date(2026, 11, 26), True),
            (self.other_bus, "write_off_date", date(2026, 11, 25), False),
            (self.other_bus, "write_off_date", date(2026, 11, 26), True),
            (self.other_bus, "write_off_date", None, True),
        ):
            with self.subTest(participant=participant._meta.model_name, field=field, value=value):
                original = getattr(participant, field)
                setattr(participant, field, value)
                participant.save(update_fields=[field])
                changes = {
                    "actual_driver": self.other_driver.pk, "actual_bus": self.other_bus.pk,
                    "deviation_reason": "other",
                }
                data = dict(WorkShiftSerializer(self.shift).data)
                data.update(changes)
                serializer = WorkShiftSerializer(data=data)
                self.assertEqual(serializer.is_valid(), expected, serializer.errors)
                serializer = WorkShiftSerializer(self.shift, data=data)
                self.assertEqual(serializer.is_valid(), expected, serializer.errors)
                serializer = WorkShiftSerializer(self.shift, data=changes, partial=True)
                self.assertEqual(serializer.is_valid(), expected, serializer.errors)
                setattr(participant, field, original)
                participant.save(update_fields=[field])

    # Проверяет окончание ночной смены по московской дате увольнения и списания.
    def test_completed_shift_participant_dates_in_project_timezone(self):
        self.other_driver.dismissal_date = date(2026, 11, 27)
        self.other_driver.save()
        self.other_bus.write_off_date = date(2026, 11, 27)
        self.other_bus.save()
        for end, expected in (
            ("2026-11-27T20:59:00Z", True), ("2026-11-27T21:01:00Z", False),
        ):
            serializer = WorkShiftSerializer(self.shift, data={
                "planned_start_at": "2026-11-27T19:00:00Z", "planned_end_at": end,
                "actual_driver": self.other_driver.pk, "actual_bus": self.other_bus.pk,
                "deviation_reason": "other",
            }, partial=True)
            self.assertEqual(serializer.is_valid(), expected, serializer.errors)


class TransportAPITests(APITestCase):
    # Создаёт независимые данные для проверки API в тестовой базе.
    @classmethod
    def setUpTestData(cls):
        cls.administrator = User.objects.create_user(username="dispatcher", is_staff=True)
        cls.regular_user = User.objects.create_user(username="regular")
        cls.bus_type = BusType.objects.create(type_name="ПАЗ", capacity=45)
        cls.bus = Bus.objects.create(
            registration_number="А101АА", bus_type=cls.bus_type, arrival_date="2020-01-01",
        )
        cls.other_bus = Bus.objects.create(
            registration_number="А102АА", bus_type=cls.bus_type, arrival_date="2020-01-01",
        )
        cls.route = Route.objects.create(
            route_number=15, start_point="Вокзал", end_point="Центр",
            service_start_time="06:00", service_end_time="23:00",
            interval_minutes=15, duration_minutes=40,
        )
        cls.other_route = Route.objects.create(
            route_number=24, start_point="Центр", end_point="Аэропорт",
            service_start_time="05:30", service_end_time="22:30",
            interval_minutes=20, duration_minutes=55,
        )
        cls.driver_class = DriverClass.objects.create(class_name="1 класс")
        cls.passport = PassportDriver.objects.create(
            passport_series="0000", passport_number="1",
            passport_issue_date="2015-01-01", passport_issued_by="Учебный пример",
        )
        cls.driver = Driver.objects.create(
            passport=cls.passport, driver_class=cls.driver_class,
            last_name="Первый", first_name="Водитель", birth_date="1990-01-01",
            employment_date="2020-01-01",
        )
        other_passport = PassportDriver.objects.create(
            passport_series="0000", passport_number="2",
            passport_issue_date="2015-01-01", passport_issued_by="Учебный пример",
        )
        cls.other_driver = Driver.objects.create(
            passport=other_passport, driver_class=cls.driver_class,
            last_name="Второй", first_name="Водитель", birth_date="1990-01-01",
            employment_date="2020-01-01",
        )
        cls.free_passport = PassportDriver.objects.create(
            passport_series="0000", passport_number="3",
            passport_issue_date="2015-01-01", passport_issued_by="Учебный пример",
        )
        cls.tariff = SalaryTariff.objects.create(
            driver_class=cls.driver_class, experience_from_month=0,
            experience_to_month=35, monthly_salary="65000.00",
        )
        cls.assignment = DriverAssignment.objects.create(
            driver=cls.driver, bus=cls.bus, route=cls.route, start_date="2026-01-01",
        )
        cls.shift = WorkShift.objects.create(
            assignment=cls.assignment, status="completed", actual_driver=cls.driver,
            actual_bus=cls.bus,
            planned_start_at=datetime.fromisoformat("2026-11-26T06:00:00+03:00"),
            planned_end_at=datetime.fromisoformat("2026-11-26T14:00:00+03:00"),
        )

    # Авторизует администратора для обычных API-проверок.
    def setUp(self):
        self.client.force_authenticate(user=self.administrator)

    # Проверяет все стандартные CRUD-операции и HTTP-коды для девяти ресурсов.
    def test_crud_for_all_resources(self):
        examples = [
            ("bus-types", {"type_name": "ЛиАЗ", "capacity": 100}, {"capacity": 90}, "bus_type_id"),
            ("buses", {
                "registration_number": "В201ВВ", "bus_type": self.bus_type.pk,
                "arrival_date": "2020-01-01",
            }, {"registration_number": "В202ВВ"}, "bus_id"),
            ("routes", {
                "route_number": 31, "start_point": "Парк", "end_point": "Центр",
                "service_start_time": "22:00", "service_end_time": "23:00",
                "interval_minutes": 10, "duration_minutes": 30,
            }, {"interval_minutes": 12}, "route_id"),
            ("passports", {
                "passport_series": "0000", "passport_number": "4",
                "passport_issue_date": "2015-01-01", "passport_issued_by": "Учебный пример",
            }, {"passport_issued_by": "Другой учебный пример"}, "passport_id"),
            ("driver-classes", {"class_name": "2 класс"}, {"class_name": "3 класс"}, "class_id"),
            ("drivers", {
                "last_name": "Новый", "first_name": "Водитель", "birth_date": "1995-01-01",
                "passport": self.free_passport.pk, "driver_class": self.driver_class.pk,
                "employment_date": "2020-01-01",
            }, {"middle_name": "Иванович"}, "driver_id"),
            ("salary-tariffs", {
                "driver_class": self.driver_class.pk, "experience_from_month": 36,
                "experience_to_month": None, "monthly_salary": "75000.00",
            }, {"monthly_salary": "76000.00"}, "tariff_id"),
            ("assignments", {
                "driver": self.other_driver.pk, "bus": self.bus.pk,
                "route": self.route.pk, "start_date": "2026-01-01",
            }, {"end_date": "2026-12-31"}, "assignment_id"),
            ("shifts", {
                "assignment": self.assignment.pk,
                "planned_start_at": "2026-11-28T06:00:00+03:00",
                "planned_end_at": "2026-11-28T14:00:00+03:00",
            }, {"planned_end_at": "2026-11-28T15:00:00+03:00"}, "shift_id"),
        ]
        for resource, data, changes, primary_key in examples:
            with self.subTest(resource=resource):
                list_url = f"/api/{resource}/"
                response = self.client.get(list_url)
                self.assertEqual(response.status_code, 200, response.data)
                response = self.client.post(list_url, {}, format="json")
                self.assertEqual(response.status_code, 400, response.data)
                response = self.client.post(list_url, data, format="json")
                self.assertEqual(response.status_code, 201, response.data)
                detail_url = f"{list_url}{response.data[primary_key]}/"
                self.assertEqual(self.client.get(detail_url).status_code, 200)
                response = self.client.put(detail_url, data, format="json")
                self.assertEqual(response.status_code, 200, response.data)
                response = self.client.patch(detail_url, changes, format="json")
                self.assertEqual(response.status_code, 200, response.data)
                response = self.client.delete(detail_url)
                self.assertEqual(response.status_code, 204)
                self.assertEqual(self.client.get(detail_url).status_code, 404)

    def test_route_service_period_on_create(self):
        data = {
            "route_number": 31, "start_point": "Вокзал", "end_point": "Парк",
            "service_start_time": "08:30", "service_end_time": "09:40",
            "interval_minutes": 10, "duration_minutes": 60,
        }
        response = self.client.post("/api/routes/", data, format="json")
        self.assertEqual(response.status_code, 201, response.data)
        response = self.client.post("/api/routes/", {**data, "route_number": 32, "duration_minutes": 70}, format="json")
        self.assertEqual(response.status_code, 201, response.data)

        for changes, error_field in (
            ({"duration_minutes": 75}, "duration_minutes"),
            ({"service_start_time": "08:30:01", "duration_minutes": 70}, "duration_minutes"),
            ({"service_start_time": "10:00", "service_end_time": "09:00"}, "service_end_time"),
            ({"service_end_time": "08:30"}, "service_end_time"),
        ):
            with self.subTest(changes=changes):
                response = self.client.post("/api/routes/", {**data, "route_number": 33, **changes}, format="json")
                self.assertEqual(response.status_code, 400, response.data)
                self.assertIn(error_field, response.data)

    def test_route_service_period_on_partial_update(self):
        url = f"/api/routes/{self.other_route.pk}/"
        response = self.client.patch(url, {"service_end_time": "06:35"}, format="json")
        self.assertEqual(response.status_code, 200, response.data)
        response = self.client.patch(url, {"duration_minutes": 65}, format="json")
        self.assertEqual(response.status_code, 200, response.data)

        for changes, error_field in (
            ({"duration_minutes": 66}, "duration_minutes"),
            ({"service_start_time": "05:31"}, "duration_minutes"),
            ({"service_end_time": "05:30"}, "service_end_time"),
        ):
            with self.subTest(changes=changes):
                response = self.client.patch(url, changes, format="json")
                self.assertEqual(response.status_code, 400, response.data)
                self.assertIn(error_field, response.data)

    def test_route_status_update_with_legacy_service_period(self):
        Route.objects.filter(pk=self.other_route.pk).update(
            service_start_time="08:30", service_end_time="09:40", duration_minutes=75,
        )
        url = f"/api/routes/{self.other_route.pk}/"
        for is_active in (False, True):
            with self.subTest(is_active=is_active):
                response = self.client.patch(url, {"is_active": is_active}, format="json")
                self.assertEqual(response.status_code, 200, response.data)
                self.assertEqual(response.data["is_active"], is_active)

        response = self.client.patch(url, {"is_active": False, "duration_minutes": 75}, format="json")
        self.assertEqual(response.status_code, 400, response.data)
        self.assertIn("duration_minutes", response.data)

    # Проверяет обработку PROTECT для всех моделей с зависимыми записями.
    def test_protected_deletions(self):
        for resource, instance in (
            ("bus-types", self.bus_type), ("buses", self.bus), ("routes", self.route),
            ("passports", self.passport), ("driver-classes", self.driver_class),
            ("drivers", self.driver), ("assignments", self.assignment),
        ):
            with self.subTest(resource=resource):
                response = self.client.delete(f"/api/{resource}/{instance.pk}/")
                self.assertEqual(response.status_code, 400, response.data)
                self.assertIn("Нельзя удалить", str(response.data))
                self.assertTrue(type(instance).objects.filter(pk=instance.pk).exists())

    # Проверяет авторизацию и доступ к паспортам только сотрудников администрации.
    def test_permissions(self):
        anonymous = APIClient()
        for resource in (
            "bus-types", "buses", "routes", "passports", "driver-classes",
            "drivers", "salary-tariffs", "assignments", "shifts",
        ):
            response = anonymous.get(f"/api/{resource}/")
            self.assertEqual(response.status_code, 401)
            response = anonymous.post(f"/api/{resource}/", {}, format="json")
            self.assertEqual(response.status_code, 401)
        self.client.force_authenticate(user=self.regular_user)
        self.assertEqual(self.client.get("/api/passports/").status_code, 403)
        self.assertEqual(self.client.get(f"/api/passports/{self.passport.pk}/").status_code, 403)
        self.assertEqual(self.client.get("/api/buses/").status_code, 403)

    # Проверяет вложенные ответы, уникальность маршрутов и доступность исторических данных.
    def test_nested_and_historical_data(self):
        old_bus = Bus.objects.create(
            registration_number="СТАРЫЙ", bus_type=self.bus_type,
            arrival_date="2010-01-01", write_off_date="2025-12-31",
        )
        self.other_route.is_active = False
        self.other_route.save()
        historical = DriverAssignment.objects.create(
            driver=self.driver, bus=old_bus, route=self.other_route,
            start_date="2024-01-01", end_date="2024-12-31",
        )
        DriverAssignment.objects.create(
            driver=self.driver, bus=old_bus, route=self.route,
            start_date="2025-01-01", end_date="2025-12-31",
        )
        self.other_driver.dismissal_date = date(2025, 12, 31)
        self.other_driver.save()
        response = self.client.get(f"/api/bus-types/{self.bus_type.pk}/")
        self.assertEqual(response.status_code, 200)
        bus_ids = []
        for bus in response.data["buses"]:
            bus_ids.append(bus["bus_id"])
        self.assertIn(old_bus.pk, bus_ids)
        response = self.client.get(f"/api/drivers/{self.driver.pk}/")
        self.assertEqual(response.status_code, 200)
        route_ids = []
        for route in response.data["routes"]:
            route_ids.append(route["route_id"])
        self.assertCountEqual(route_ids, [self.route.pk, self.other_route.pk])
        self.assertEqual(len(route_ids), 2)
        for resource, primary_key, instance in (
            ("buses", "bus_id", old_bus), ("drivers", "driver_id", self.other_driver),
            ("routes", "route_id", self.other_route), ("assignments", "assignment_id", historical),
        ):
            response = self.client.get(f"/api/{resource}/")
            identifiers = []
            for item in response.data:
                identifiers.append(item[primary_key])
            self.assertIn(instance.pk, identifiers)
        self.assertNotIn("buses", self.client.get("/api/bus-types/").data[0])
        self.assertNotIn("routes", self.client.get("/api/drivers/").data[0])

    # Проверяет списание и увольнение после предварительного завершения назначений.
    def test_write_off_and_dismissal(self):
        today = timezone.localdate()
        resources = [
            (f"/api/buses/{self.bus.pk}/", "write_off_date"),
            (f"/api/drivers/{self.driver.pk}/", "dismissal_date"),
        ]
        for url, field in resources:
            response = self.client.patch(url, {field: today.isoformat()}, format="json")
            self.assertEqual(response.status_code, 400, response.data)
        self.assignment.end_date = today + timedelta(days=1)
        self.assignment.save()
        for url, field in resources:
            response = self.client.patch(url, {field: today.isoformat()}, format="json")
            self.assertEqual(response.status_code, 400, response.data)
        response = self.client.patch(
            f"/api/assignments/{self.assignment.pk}/", {"end_date": today.isoformat()}, format="json",
        )
        self.assertEqual(response.status_code, 200, response.data)
        for url, field in resources:
            response = self.client.patch(url, {field: today.isoformat()}, format="json")
            self.assertEqual(response.status_code, 200, response.data)
            self.assertEqual(response.data[field], today.isoformat())

    # Проверяет смены фактических замен при списании автобуса и увольнении водителя.
    def test_retirement_with_replacement_shift(self):
        self.shift.actual_driver = self.other_driver
        self.shift.actual_bus = self.other_bus
        self.shift.deviation_reason = "other"
        self.shift.planned_start_at = datetime.fromisoformat("2026-11-27T06:00:00+03:00")
        self.shift.planned_end_at = datetime.fromisoformat("2026-11-27T14:00:00+03:00")
        self.shift.save()
        for resource, instance, field in (
            ("buses", self.other_bus, "write_off_date"),
            ("drivers", self.other_driver, "dismissal_date"),
        ):
            url = f"/api/{resource}/{instance.pk}/"
            response = self.client.patch(url, {field: "2026-11-26"}, format="json")
            self.assertEqual(response.status_code, 400, response.data)
            self.assertIn("смен", str(response.data))
            response = self.client.patch(url, {field: "2026-11-27"}, format="json")
            self.assertEqual(response.status_code, 200, response.data)

    # Проверяет закрытие маршрута с сохранением исторических назначений и смен.
    def test_route_closure(self):
        url = f"/api/routes/{self.route.pk}/"
        response = self.client.patch(url, {"is_active": False}, format="json")
        self.assertEqual(response.status_code, 400, response.data)
        yesterday = timezone.localdate() - timedelta(days=1)
        response = self.client.patch(
            f"/api/assignments/{self.assignment.pk}/", {"end_date": yesterday.isoformat()}, format="json",
        )
        self.assertEqual(response.status_code, 200, response.data)
        response = self.client.patch(url, {"is_active": False}, format="json")
        self.assertEqual(response.status_code, 200, response.data)
        self.assertFalse(response.data["is_active"])
        self.assertTrue(DriverAssignment.objects.filter(pk=self.assignment.pk).exists())
        self.assertTrue(WorkShift.objects.filter(pk=self.shift.pk).exists())

    # Проверяет будущую смену даже при ошибочно закрытом назначении в старых данных.
    def test_route_closure_with_future_planned_shift(self):
        tomorrow = timezone.now() + timedelta(days=1)
        WorkShift.objects.create(
            assignment=self.assignment, planned_start_at=tomorrow,
            planned_end_at=tomorrow + timedelta(hours=8), status="planned",
        )
        self.assignment.end_date = timezone.localdate() - timedelta(days=1)
        self.assignment.save()
        response = self.client.patch(
            f"/api/routes/{self.route.pk}/", {"is_active": False}, format="json",
        )
        self.assertEqual(response.status_code, 400, response.data)
        self.assertIn("смен", str(response.data))

    # Проверяет запрет изменения участников и сужения периода назначения со сменами.
    def test_assignment_updates_with_shifts(self):
        url = f"/api/assignments/{self.assignment.pk}/"
        for changes in (
            {"driver": self.other_driver.pk}, {"bus": self.other_bus.pk},
            {"route": self.other_route.pk}, {"start_date": "2026-11-27"},
            {"end_date": "2026-11-25"},
        ):
            response = self.client.patch(url, changes, format="json")
            self.assertEqual(response.status_code, 400, response.data)
        response = self.client.patch(url, {"end_date": "2026-11-26"}, format="json")
        self.assertEqual(response.status_code, 200, response.data)
        self.shift.status = "planned"
        self.shift.actual_driver = None
        self.shift.actual_bus = None
        self.shift.save()
        response = self.client.patch(url, {"bus": self.other_bus.pk}, format="json")
        self.assertEqual(response.status_code, 400, response.data)

    # Проверяет сохранение ошибок сериализаторов и запрет изменения учётной записи через API.
    def test_serializer_validation_through_api(self):
        response = self.client.patch(
            f"/api/routes/{self.route.pk}/", {"route_number": 0}, format="json",
        )
        self.assertEqual(response.status_code, 400)
        response = self.client.patch(
            f"/api/salary-tariffs/{self.tariff.pk}/", {"monthly_salary": "0.00"}, format="json",
        )
        self.assertEqual(response.status_code, 400)
        response = self.client.post("/api/shifts/", {
            "assignment": self.assignment.pk, "status": "completed",
            "planned_start_at": "2026-11-28T06:00:00+03:00",
            "planned_end_at": "2026-11-28T14:00:00+03:00",
        }, format="json")
        self.assertEqual(response.status_code, 400)
        response = self.client.patch(
            f"/api/drivers/{self.driver.pk}/", {"user": self.regular_user.pk}, format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.driver.refresh_from_db()
        self.assertIsNone(self.driver.user_id)


class AnalyticsAPITests(APITestCase):
    # Создаёт данные для пяти аналитических запросов только в тестовой базе.
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(username="analytics", is_staff=True)
        first_class = DriverClass.objects.create(class_name="1 класс")
        second_class = DriverClass.objects.create(class_name="2 класс")
        cls.empty_class = DriverClass.objects.create(class_name="3 класс")
        drivers = []
        for number, driver_class in ((1, first_class), (2, first_class), (3, second_class)):
            passport = PassportDriver.objects.create(
                passport_series="0000", passport_number=str(number),
                passport_issue_date="2015-01-01", passport_issued_by="Учебный пример",
            )
            drivers.append(Driver.objects.create(
                last_name=f"Водитель{number}", first_name="Учебный", birth_date="1990-01-01",
                employment_date="2020-01-01", passport=passport, driver_class=driver_class,
            ))
        cls.first_driver, cls.second_driver, cls.third_driver = drivers
        bus_type = BusType.objects.create(type_name="ПАЗ", capacity=45)
        other_type = BusType.objects.create(type_name="ЛиАЗ", capacity=100)
        buses = []
        for registration_number, current_type in (
            ("А101АА", bus_type), ("А102АА", bus_type), ("В201ВВ", other_type),
            ("В203ВВ", other_type), ("С302СС", bus_type),
        ):
            buses.append(Bus.objects.create(
                registration_number=registration_number, bus_type=current_type, arrival_date="2020-01-01",
            ))
        cls.first_bus, cls.second_bus, cls.third_bus, cls.reserve_bus, cls.unused_bus = buses
        cls.other_route = Route.objects.create(
            route_number=24, start_point="Центр", end_point="Аэропорт",
            service_start_time="05:30", service_end_time="22:30",
            interval_minutes=20, duration_minutes=55,
        )
        cls.route = Route.objects.create(
            route_number=15, start_point="Вокзал", end_point="Университет",
            service_start_time="06:00", service_end_time="23:00",
            interval_minutes=15, duration_minutes=40,
        )
        cls.empty_route = Route.objects.create(
            route_number=31, start_point="Парк", end_point="Центр",
            service_start_time="07:00", service_end_time="21:00",
            interval_minutes=10, duration_minutes=30,
        )
        Route.objects.create(
            route_number=40, start_point="Вокзал", end_point="Площадь",
            service_start_time="06:00", service_end_time="22:00",
            interval_minutes=25, duration_minutes=70, is_active=False,
        )
        cls.first_assignment = DriverAssignment.objects.create(
            driver=cls.first_driver, bus=cls.first_bus, route=cls.route, start_date="2026-01-01",
        )
        cls.second_assignment = DriverAssignment.objects.create(
            driver=cls.second_driver, bus=cls.second_bus, route=cls.route, start_date="2026-01-01",
        )
        cls.third_assignment = DriverAssignment.objects.create(
            driver=cls.third_driver, bus=cls.third_bus, route=cls.other_route, start_date="2026-01-01",
        )
        historical = DriverAssignment.objects.create(
            driver=cls.first_driver, bus=cls.reserve_bus, route=cls.other_route,
            start_date="2025-01-01", end_date="2025-12-31",
        )
        cls.historical_shift = WorkShift.objects.create(
            assignment=historical, status="completed", actual_driver=cls.first_driver, actual_bus=cls.reserve_bus,
            planned_start_at=datetime.fromisoformat("2025-10-20T08:00:00+03:00"),
            planned_end_at=datetime.fromisoformat("2025-10-20T16:00:00+03:00"),
        )
        for assignment in (cls.first_assignment, cls.second_assignment, cls.third_assignment):
            WorkShift.objects.create(
                assignment=assignment, status="completed", actual_driver=assignment.driver,
                actual_bus=assignment.bus,
                planned_start_at=datetime.fromisoformat("2026-11-25T06:00:00+03:00"),
                planned_end_at=datetime.fromisoformat("2026-11-25T14:00:00+03:00"),
            )
        cls.cancelled_shift = WorkShift.objects.create(
            assignment=cls.first_assignment, status="cancelled", deviation_reason="driver_absence",
            planned_start_at=datetime.fromisoformat("2026-11-26T06:00:00+03:00"),
            planned_end_at=datetime.fromisoformat("2026-11-26T14:00:00+03:00"),
        )
        cls.replacement_shift = WorkShift.objects.create(
            assignment=cls.second_assignment, status="completed", deviation_reason="bus_breakdown",
            actual_driver=cls.second_driver, actual_bus=cls.reserve_bus,
            planned_start_at=datetime.fromisoformat("2026-11-26T06:00:00+03:00"),
            planned_end_at=datetime.fromisoformat("2026-11-26T14:00:00+03:00"),
        )
        WorkShift.objects.create(
            assignment=cls.third_assignment, status="completed", deviation_reason="driver_absence",
            actual_driver=cls.first_driver, actual_bus=cls.third_bus,
            planned_start_at=datetime.fromisoformat("2026-11-26T14:00:00+03:00"),
            planned_end_at=datetime.fromisoformat("2026-11-26T22:00:00+03:00"),
        )
        cls.driver_replacement_shift = WorkShift.objects.create(
            assignment=cls.first_assignment, status="completed", deviation_reason="driver_absence",
            actual_driver=cls.third_driver, actual_bus=cls.first_bus,
            planned_start_at=datetime.fromisoformat("2026-11-27T06:00:00+03:00"),
            planned_end_at=datetime.fromisoformat("2026-11-27T14:00:00+03:00"),
        )
        cls.planned_shift = WorkShift.objects.create(
            assignment=cls.first_assignment, status="planned",
            planned_start_at=datetime.fromisoformat("2026-11-28T06:00:00+03:00"),
            planned_end_at=datetime.fromisoformat("2026-11-28T14:00:00+03:00"),
        )

    # Авторизует диспетчера для аналитических запросов.
    def setUp(self):
        self.client.force_authenticate(user=self.user)

    # Проверяет график, отмену смены и отображение замены автобуса.
    def test_schedule_for_selected_date(self):
        response = self.client.get(f"/api/routes/{self.route.pk}/drivers-schedule/?date=2026-11-26")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["route_number"], 15)
        drivers = {}
        for driver in response.data["drivers"]:
            self.assertEqual(set(driver), {"driver_id", "full_name", "shifts"})
            drivers[driver["driver_id"]] = driver
        self.assertEqual(len(response.data["drivers"]), len(drivers))
        self.assertEqual(set(drivers), {self.first_driver.pk, self.second_driver.pk})
        cancelled = drivers[self.first_driver.pk]["shifts"][0]
        self.assertEqual(cancelled["status"], "cancelled")
        self.assertEqual(cancelled["deviation_reason"], "driver_absence")
        self.assertIsNone(cancelled["actual_driver"])
        replacement = drivers[self.second_driver.pk]["shifts"][0]
        self.assertEqual(replacement["planned_bus"]["bus_id"], self.second_bus.pk)
        self.assertEqual(replacement["actual_bus"]["bus_id"], self.reserve_bus.pk)

    # Проверяет заменяющего водителя, отсутствие повторов и пустой график закреплённого водителя.
    def test_schedule_with_driver_replacement(self):
        response = self.client.get(f"/api/routes/{self.route.pk}/drivers-schedule/?date=2026-11-27")
        self.assertEqual(response.status_code, 200)
        drivers = {}
        for driver in response.data["drivers"]:
            drivers[driver["driver_id"]] = driver
        self.assertEqual(len(response.data["drivers"]), 3)
        self.assertEqual(drivers[self.second_driver.pk]["shifts"], [])
        for driver_id in (self.first_driver.pk, self.third_driver.pk):
            shift = drivers[driver_id]["shifts"][0]
            self.assertEqual(shift["planned_driver"]["driver_id"], self.first_driver.pk)
            self.assertEqual(shift["actual_driver"]["driver_id"], self.third_driver.pk)

    # Проверяет историческую дату, текущие назначения по умолчанию и пустой маршрут.
    def test_schedule_history_default_and_empty_route(self):
        self.other_route.is_active = False
        self.other_route.save()
        response = self.client.get(f"/api/routes/{self.other_route.pk}/drivers-schedule/?date=2025-10-20")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data["drivers"]), 1)
        self.assertEqual(response.data["drivers"][0]["driver_id"], self.first_driver.pk)
        response = self.client.get(f"/api/routes/{self.other_route.pk}/drivers-schedule/")
        for driver in response.data["drivers"]:
            for shift in driver["shifts"]:
                self.assertNotEqual(shift["shift_id"], self.historical_shift.pk)
        response = self.client.get(f"/api/routes/{self.route.pk}/drivers-schedule/")
        statuses = set()
        for driver in response.data["drivers"]:
            for shift in driver["shifts"]:
                statuses.add(shift["status"])
        self.assertEqual(statuses, {"planned", "completed", "cancelled"})
        response = self.client.get(f"/api/routes/{self.empty_route.pk}/drivers-schedule/")
        self.assertEqual(response.data["drivers"], [])
        self.assertEqual(self.client.get("/api/routes/999999/drivers-schedule/").status_code, 404)

    # Проверяет формат даты в обоих запросах и обязательность даты невыхода.
    def test_date_validation(self):
        for value in ("", "wrong", "2026-02-30", "20261126", "2026-1-01"):
            for url in ("/api/buses/not-on-line/", f"/api/routes/{self.route.pk}/drivers-schedule/"):
                response = self.client.get(url, {"date": value})
                self.assertEqual(response.status_code, 400, response.data)
                self.assertIn("date", response.data)
        self.assertEqual(self.client.get("/api/buses/not-on-line/").status_code, 400)

    # Проверяет сортировку времени обслуживания, сумму без повторов и отсутствие активных маршрутов.
    def test_service_hours_and_total_duration(self):
        response = self.client.get("/api/routes/service-hours/")
        self.assertEqual(response.status_code, 200)
        numbers = []
        for route in response.json():
            numbers.append(route["route_number"])
            if route["route_id"] == self.other_route.pk:
                self.assertEqual(route["service_start_time"], "05:30:00")
                self.assertEqual(route["service_end_time"], "22:30:00")
        self.assertEqual(numbers, [15, 24, 31])
        response = self.client.get("/api/routes/total-duration/")
        self.assertEqual(response.data, {"total_duration_minutes": 125})
        Route.objects.all().update(is_active=False)
        self.assertEqual(self.client.get("/api/routes/service-hours/").data, [])
        self.assertEqual(self.client.get("/api/routes/total-duration/").data, {"total_duration_minutes": 0})

    # Проверяет отмену, поломку с резервным автобусом и работу на автобусе с заменяющим водителем.
    def test_buses_not_on_line(self):
        response = self.client.get("/api/buses/not-on-line/?date=2026-11-26")
        self.assertEqual(response.status_code, 200)
        buses = {}
        for bus in response.data:
            buses[bus["bus_id"]] = bus
        self.assertEqual(set(buses), {self.first_bus.pk, self.second_bus.pk})
        self.assertEqual(buses[self.first_bus.pk]["reasons"], ["Отсутствие водителя"])
        self.assertEqual(buses[self.second_bus.pk]["reasons"], ["Неисправность автобуса"])
        self.assertEqual(buses[self.second_bus.pk]["bus_type"], "ПАЗ")
        self.assertEqual(self.client.get("/api/buses/not-on-line/?date=2026-11-25").data, [])

    # Проверяет, что фактическая работа в другой смене исключает автобус из невыходов за день.
    def test_bus_worked_in_another_shift(self):
        WorkShift.objects.create(
            assignment=self.first_assignment, status="completed",
            actual_driver=self.first_driver, actual_bus=self.first_bus,
            planned_start_at=datetime.fromisoformat("2026-11-26T16:00:00+03:00"),
            planned_end_at=datetime.fromisoformat("2026-11-26T20:00:00+03:00"),
        )
        response = self.client.get("/api/buses/not-on-line/?date=2026-11-26")
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["bus_id"], self.second_bus.pk)

    # Проверяет объединение разных причин и отсутствие повторов автобусов и причин.
    def test_not_on_line_multiple_reasons(self):
        for reason in ("bus_breakdown", "driver_absence"):
            WorkShift.objects.create(
                assignment=self.first_assignment, status="cancelled", deviation_reason=reason,
                planned_start_at=datetime.fromisoformat("2026-11-26T16:00:00+03:00"),
                planned_end_at=datetime.fromisoformat("2026-11-26T20:00:00+03:00"),
            )
        response = self.client.get("/api/buses/not-on-line/?date=2026-11-26")
        self.assertEqual(len(response.data), 2)
        for bus in response.data:
            if bus["bus_id"] == self.first_bus.pk:
                self.assertCountEqual(bus["reasons"], ["Отсутствие водителя", "Неисправность автобуса"])

    # Проверяет, что неизвестный результат и неподходящая причина не считаются невыходом.
    def test_planned_other_and_unconfirmed_breakdown(self):
        for status, reason in (("planned", "driver_absence"), ("cancelled", "other")):
            self.cancelled_shift.status = status
            self.cancelled_shift.deviation_reason = reason
            self.cancelled_shift.save()
            response = self.client.get("/api/buses/not-on-line/?date=2026-11-26")
            self.assertEqual(len(response.data), 1)
            self.assertEqual(response.data[0]["bus_id"], self.second_bus.pk)
        self.replacement_shift.deviation_reason = "driver_absence"
        self.replacement_shift.save()
        self.assertEqual(self.client.get("/api/buses/not-on-line/?date=2026-11-26").data, [])

    # Проверяет состояние автобуса на запрошенную дату, а не на текущую дату.
    def test_bus_availability_on_selected_date(self):
        for arrival, write_off, expected_count in (
            (date(2020, 1, 1), date(2026, 11, 25), 1),
            (date(2020, 1, 1), date(2026, 11, 26), 2),
            (date(2020, 1, 1), date(2026, 11, 27), 2),
            (date(2026, 11, 27), None, 1),
        ):
            self.first_bus.arrival_date = arrival
            self.first_bus.write_off_date = write_off
            self.first_bus.save()
            response = self.client.get("/api/buses/not-on-line/?date=2026-11-26")
            self.assertEqual(len(response.data), expected_count)

    # Проверяет ночные смены и исключение смен, закончившихся ровно в начале суток.
    def test_overnight_shifts(self):
        night = WorkShift.objects.create(
            assignment=self.first_assignment, status="cancelled", deviation_reason="bus_breakdown",
            planned_start_at=datetime.fromisoformat("2026-11-23T23:00:00+03:00"),
            planned_end_at=datetime.fromisoformat("2026-11-24T01:00:00+03:00"),
        )
        response = self.client.get("/api/buses/not-on-line/?date=2026-11-24")
        self.assertEqual(response.data[0]["bus_id"], self.first_bus.pk)
        response = self.client.get(f"/api/routes/{self.route.pk}/drivers-schedule/?date=2026-11-24")
        self.assertEqual(response.data["drivers"][0]["shifts"][0]["shift_id"], night.pk)
        worked = WorkShift.objects.create(
            assignment=self.first_assignment, status="completed", actual_driver=self.first_driver,
            actual_bus=self.first_bus,
            planned_start_at=datetime.fromisoformat("2026-11-23T23:30:00+03:00"),
            planned_end_at=datetime.fromisoformat("2026-11-24T01:30:00+03:00"),
        )
        self.assertEqual(self.client.get("/api/buses/not-on-line/?date=2026-11-24").data, [])
        worked.planned_end_at = datetime.fromisoformat("2026-11-24T00:00:00+03:00")
        worked.save()
        self.assertEqual(len(self.client.get("/api/buses/not-on-line/?date=2026-11-24").data), 1)
        night.planned_end_at = datetime.fromisoformat("2026-11-24T00:00:00+03:00")
        night.save()
        self.assertEqual(self.client.get("/api/buses/not-on-line/?date=2026-11-24").data, [])

    # Проверяет даты работы сотрудников, отсутствие повторов из-за назначений и нулевые классы.
    def test_driver_count(self):
        today = timezone.localdate()
        for number, employment, dismissal in (
            (10, today, today), (11, today + timedelta(days=1), None),
            (12, date(2020, 1, 1), today - timedelta(days=1)),
            (13, date(2020, 1, 1), today + timedelta(days=1)),
        ):
            passport = PassportDriver.objects.create(
                passport_series="0000", passport_number=str(number),
                passport_issue_date="2015-01-01", passport_issued_by="Учебный пример",
            )
            Driver.objects.create(
                last_name="Дополнительный", first_name="Водитель", birth_date="1990-01-01",
                employment_date=employment, dismissal_date=dismissal, passport=passport,
                driver_class=self.first_driver.driver_class,
            )
        response = self.client.get("/api/driver-classes/driver-count/")
        self.assertEqual(response.status_code, 200)
        counts = {}
        for driver_class in response.data:
            counts[driver_class["class_id"]] = driver_class["driver_count"]
        self.assertEqual(counts[self.first_driver.driver_class_id], 4)
        self.assertEqual(counts[self.third_driver.driver_class_id], 1)
        self.assertEqual(counts[self.empty_class.pk], 0)

    # Проверяет защиту всех пяти действий и запрет изменения данных через них.
    def test_analytics_permissions_and_get_only(self):
        anonymous = APIClient()
        for url in (
            f"/api/routes/{self.route.pk}/drivers-schedule/", "/api/routes/service-hours/",
            "/api/routes/total-duration/", "/api/buses/not-on-line/?date=2026-11-26",
            "/api/driver-classes/driver-count/",
        ):
            self.assertEqual(anonymous.get(url).status_code, 401)
            self.assertEqual(self.client.post(url, {}, format="json").status_code, 405)


class DriverCalculationTests(APITestCase):
    # Создаёт тарифы и водителя для расчётов на фиксированную дату.
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(username="calculations", is_staff=True)
        cls.driver_class = DriverClass.objects.create(class_name="1 класс")
        cls.other_class = DriverClass.objects.create(class_name="2 класс")
        cls.empty_class = DriverClass.objects.create(class_name="Без тарифов")
        for lower, upper, salary in ((0, 35, "65000.00"), (36, 59, "75000.00"), (60, None, "90000.00")):
            SalaryTariff.objects.create(
                driver_class=cls.driver_class, experience_from_month=lower,
                experience_to_month=upper, monthly_salary=salary,
            )
        cls.other_tariff = SalaryTariff.objects.create(
            driver_class=cls.other_class, experience_from_month=0,
            experience_to_month=None, monthly_salary="50000.00",
        )
        passport = PassportDriver.objects.create(
            passport_series="0000", passport_number="1", passport_issue_date="2015-01-01",
            passport_issued_by="Учебный пример",
        )
        cls.free_passport = PassportDriver.objects.create(
            passport_series="0000", passport_number="2", passport_issue_date="2015-01-01",
            passport_issued_by="Учебный пример",
        )
        cls.driver = Driver.objects.create(
            last_name="Учебный", first_name="Водитель", birth_date=date(1990, 1, 1),
            employment_date=date(2024, 1, 15), experience_months_before_employment=24,
            passport=passport, driver_class=cls.driver_class,
        )
        bus_type = BusType.objects.create(type_name="ПАЗ", capacity=45)
        bus = Bus.objects.create(
            registration_number="А101АА", bus_type=bus_type, arrival_date="2020-01-01",
        )
        cls.route = Route.objects.create(
            route_number=15, start_point="Вокзал", end_point="Центр",
            service_start_time="06:00", service_end_time="23:00",
            interval_minutes=15, duration_minutes=40,
        )
        DriverAssignment.objects.create(
            driver=cls.driver, bus=bus, route=cls.route, start_date="2024-01-15",
        )

    # Авторизует пользователя для проверки существующих endpoints водителей.
    def setUp(self):
        self.client.force_authenticate(user=self.user)

    # Проверяет полные месяцы, предыдущий стаж, будущие даты и неполные месяцы.
    def test_total_experience_on_fixed_dates(self):
        for employment, previous, dismissal, calculation_date, expected in (
            (date(2024, 1, 15), 0, None, date(2025, 3, 10), 13),
            (date(2024, 1, 15), 24, None, date(2025, 3, 10), 37),
            (date(2024, 1, 15), 24, date(2024, 12, 14), date(2025, 3, 10), 34),
            (date(2024, 1, 15), 24, date(2026, 1, 1), date(2025, 3, 10), 37),
            (date(2025, 4, 15), 24, None, date(2025, 3, 10), 24),
            (date(2025, 2, 15), 0, None, date(2025, 3, 14), 0),
            (date(2025, 2, 15), 0, None, date(2025, 3, 15), 1),
            (date(2025, 3, 10), 24, None, date(2025, 3, 10), 24),
            (date(2024, 1, 15), 24, None, date(2023, 12, 31), 24),
            (date(2024, 1, 31), 0, None, date(2024, 2, 29), 0),
            (date(2024, 1, 31), 0, None, date(2024, 3, 31), 2),
        ):
            with self.subTest(employment=employment, previous=previous, dismissal=dismissal, date=calculation_date):
                driver = Driver(
                    employment_date=employment, experience_months_before_employment=previous,
                    dismissal_date=dismissal,
                )
                result = driver.calculate_total_experience(calculation_date)
                self.assertEqual(result, expected)
                self.assertIsInstance(result, int)

    # Проверяет текущую дату по умолчанию и остановку накопления стажа после увольнения.
    def test_experience_default_date_and_dismissal(self):
        with patch("transport.models.timezone.localdate", return_value=date(2025, 3, 10)):
            self.assertEqual(self.driver.calculate_total_experience(), 37)
            self.driver.dismissal_date = date(2026, 1, 1)
            self.assertEqual(self.driver.calculate_total_experience(), 37)
            self.driver.dismissal_date = date(2024, 12, 15)
            self.assertEqual(self.driver.calculate_total_experience(), 35)
        self.assertEqual(self.driver.calculate_total_experience(date(2024, 11, 15)), 34)
        self.assertEqual(self.driver.calculate_total_experience(date(2024, 12, 15)), 35)
        self.assertEqual(self.driver.calculate_total_experience(date(2030, 1, 1)), 35)

    # Проверяет включительные границы и переход между тарифами с сохранением Decimal.
    def test_salary_boundaries(self):
        self.driver.employment_date = date(2025, 3, 10)
        for experience, expected in (
            (0, "65000.00"), (35, "65000.00"), (36, "75000.00"),
            (59, "75000.00"), (60, "90000.00"), (1200, "90000.00"),
        ):
            self.driver.experience_months_before_employment = experience
            salary = self.driver.calculate_monthly_salary(date(2025, 3, 10))
            self.assertEqual(salary, Decimal(expected))
            self.assertIsInstance(salary, Decimal)
        self.driver.employment_date = date(2025, 2, 15)
        self.driver.experience_months_before_employment = 35
        self.assertEqual(self.driver.calculate_monthly_salary(date(2025, 3, 14)), Decimal("65000.00"))
        self.assertEqual(self.driver.calculate_monthly_salary(date(2025, 3, 15)), Decimal("75000.00"))

    # Проверяет смену класса, изменение суммы тарифа и отсутствие подходящего диапазона.
    def test_salary_changes_and_missing_tariff(self):
        calculation_date = date(2025, 3, 10)
        self.assertEqual(self.driver.calculate_monthly_salary(calculation_date), Decimal("75000.00"))
        self.driver.driver_class = self.other_class
        self.driver.save()
        self.assertEqual(self.driver.calculate_monthly_salary(calculation_date), Decimal("50000.00"))
        self.other_tariff.monthly_salary = Decimal("51000.50")
        self.other_tariff.save()
        self.assertEqual(self.driver.calculate_monthly_salary(calculation_date), Decimal("51000.50"))
        self.driver.driver_class = self.empty_class
        self.driver.save()
        count_before = SalaryTariff.objects.count()
        self.assertIsNone(self.driver.calculate_monthly_salary(calculation_date))
        self.assertEqual(SalaryTariff.objects.count(), count_before)
        SalaryTariff.objects.create(
            driver_class=self.empty_class, experience_from_month=0,
            experience_to_month=10, monthly_salary="30000.00",
        )
        self.assertIsNone(self.driver.calculate_monthly_salary(calculation_date))

    # Проверяет вычисляемые поля списка и детализации, включая вложенные маршруты.
    def test_calculated_fields_in_api(self):
        with patch("transport.models.timezone.localdate", return_value=date(2025, 3, 10)):
            response = self.client.get("/api/drivers/")
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.data[0]["total_experience_months"], 37)
            self.assertEqual(response.data[0]["monthly_salary"], "75000.00")
            response = self.client.get(f"/api/drivers/{self.driver.pk}/")
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.data["total_experience_months"], 37)
            self.assertEqual(response.data["monthly_salary"], "75000.00")
            self.assertEqual(response.data["routes"][0]["route_id"], self.route.pk)
        self.assertTrue(DriverSerializer().fields["total_experience_months"].read_only)
        self.assertTrue(DriverSerializer().fields["monthly_salary"].read_only)

    # Проверяет невозможность записи вычисляемых полей через POST, PUT и PATCH.
    def test_calculated_fields_are_read_only(self):
        data = {
            "last_name": "Новый", "first_name": "Водитель", "birth_date": "1995-01-01",
            "employment_date": "2024-01-15", "experience_months_before_employment": 24,
            "passport": self.free_passport.pk, "driver_class": self.driver_class.pk,
            "total_experience_months": 9999, "monthly_salary": "1.00",
        }
        with patch("transport.models.timezone.localdate", return_value=date(2025, 3, 10)):
            response = self.client.post("/api/drivers/", data, format="json")
            self.assertEqual(response.status_code, 201, response.data)
            self.assertEqual(response.data["total_experience_months"], 37)
            self.assertEqual(response.data["monthly_salary"], "75000.00")
            url = f"/api/drivers/{response.data['driver_id']}/"
            response = self.client.put(url, data, format="json")
            self.assertEqual(response.status_code, 200, response.data)
            self.assertEqual(response.data["total_experience_months"], 37)
            self.assertEqual(response.data["monthly_salary"], "75000.00")
            response = self.client.patch(url, {
                "total_experience_months": 9999, "monthly_salary": "1.00",
            }, format="json")
            self.assertEqual(response.status_code, 200, response.data)
            self.assertEqual(response.data["total_experience_months"], 37)
            self.assertEqual(response.data["monthly_salary"], "75000.00")

    # Проверяет null для отсутствующего тарифа и сохранение прежней проверки дат водителя.
    def test_api_missing_salary_and_existing_validation(self):
        self.driver.driver_class = self.empty_class
        self.driver.save()
        with patch("transport.models.timezone.localdate", return_value=date(2025, 3, 10)):
            response = self.client.get(f"/api/drivers/{self.driver.pk}/")
            self.assertEqual(response.status_code, 200)
            self.assertIsNone(response.json()["monthly_salary"])
            response = self.client.patch(
                f"/api/drivers/{self.driver.pk}/", {"birth_date": "2025-03-11"}, format="json",
            )
            self.assertEqual(response.status_code, 400)


class ParkReportTests(APITestCase):
    # Создаёт парк с общим маршрутом двух типов, резервом и водителем без назначения.
    @classmethod
    def setUpTestData(cls):
        cls.report_date = date(2026, 11, 28)
        cls.user = User.objects.create_user(username="park_report", is_staff=True)
        cls.first_type = BusType.objects.create(type_name="ПАЗ", capacity=45)
        cls.second_type = BusType.objects.create(type_name="ЛиАЗ", capacity=100)
        cls.empty_type = BusType.objects.create(type_name="Пустой тип", capacity=19)
        cls.reserve_type = BusType.objects.create(type_name="Резервный тип", capacity=30)
        cls.first_bus = Bus.objects.create(
            registration_number="А101АА", bus_type=cls.first_type, arrival_date="2020-01-01",
        )
        cls.second_bus = Bus.objects.create(
            registration_number="В201ВВ", bus_type=cls.second_type, arrival_date="2020-01-01",
        )
        cls.reserve_bus = Bus.objects.create(
            registration_number="В203ВВ", bus_type=cls.second_type, arrival_date="2020-01-01",
        )
        Bus.objects.create(
            registration_number="РЕЗЕРВ", bus_type=cls.reserve_type, arrival_date="2020-01-01",
        )
        cls.old_bus = Bus.objects.create(
            registration_number="СТАРЫЙ", bus_type=cls.first_type,
            arrival_date="2010-01-01", write_off_date="2026-11-27",
        )
        cls.future_bus = Bus.objects.create(
            registration_number="БУДУЩИЙ", bus_type=cls.second_type, arrival_date="2026-11-29",
        )
        driver_class = DriverClass.objects.create(class_name="1 класс")
        drivers = []
        for number, birth, employment, previous, dismissal in (
            (1, date(1986, 11, 29), date(2024, 11, 28), 24, None),
            (2, date(1986, 11, 28), date(2025, 11, 28), 12, None),
            (3, date(1986, 11, 27), date(2026, 10, 29), 0, None),
            (4, date(1996, 11, 28), date(2026, 11, 28), 6, None),
            (5, date(1986, 1, 1), date(2024, 11, 28), 24, None),
            (6, date(1980, 1, 1), date(2020, 1, 1), 0, date(2026, 11, 27)),
            (7, date(1990, 1, 1), date(2026, 11, 29), 0, None),
        ):
            passport = PassportDriver.objects.create(
                passport_series="0000", passport_number=str(number),
                passport_issue_date="2015-01-01", passport_issued_by="Учебный пример",
            )
            drivers.append(Driver.objects.create(
                last_name=f"Водитель{number}", first_name="Учебный", birth_date=birth,
                employment_date=employment, dismissal_date=dismissal,
                experience_months_before_employment=previous, passport=passport, driver_class=driver_class,
            ))
        cls.first_driver, cls.second_driver, cls.third_driver, cls.free_driver = drivers[:4]
        cls.fifth_driver, cls.old_driver, cls.future_driver = drivers[4:]
        routes = []
        for number, duration, active in ((15, 40, True), (24, 40, True), (31, 30, True), (40, 70, False)):
            routes.append(Route.objects.create(
                route_number=number, start_point="Вокзал", end_point="Центр",
                service_start_time="06:00", service_end_time="23:00",
                interval_minutes=15, duration_minutes=duration, is_active=active,
            ))
        cls.first_route, cls.second_route, cls.empty_route, cls.inactive_route = routes
        cls.first_assignment = DriverAssignment.objects.create(
            driver=cls.first_driver, bus=cls.first_bus, route=cls.first_route, start_date="2026-01-01",
        )
        DriverAssignment.objects.create(
            driver=cls.second_driver, bus=cls.first_bus, route=cls.first_route, start_date="2026-01-01",
        )
        cls.third_assignment = DriverAssignment.objects.create(
            driver=cls.third_driver, bus=cls.second_bus, route=cls.first_route, start_date="2026-10-29",
        )
        cls.fifth_assignment = DriverAssignment.objects.create(
            driver=cls.fifth_driver, bus=cls.first_bus, route=cls.second_route, start_date="2026-01-01",
        )
        DriverAssignment.objects.create(
            driver=cls.first_driver, bus=cls.reserve_bus, route=cls.empty_route,
            start_date="2025-01-01", end_date="2025-12-31",
        )
        DriverAssignment.objects.create(
            driver=cls.free_driver, bus=cls.reserve_bus, route=cls.empty_route, start_date="2027-01-01",
        )

    # Авторизует диспетчера для получения отчёта.
    def setUp(self):
        self.client.force_authenticate(user=self.user)

    # Получает отчёт на фиксированную дату и проверяет однократное получение текущей даты.
    def get_report(self):
        with patch("transport.views.timezone.localdate", return_value=self.report_date) as current_date:
            response = self.client.get("/api/bus-types/park-report/")
            self.assertEqual(response.status_code, 200, response.data)
            current_date.assert_called_once()
        return response.json()

    # Проверяет общую статистику с резервом, свободным водителем и одинаковыми длительностями маршрутов.
    def test_summary(self):
        report = self.get_report()
        self.assertEqual(set(report), {"report_date", "summary", "bus_types"})
        self.assertEqual(report["report_date"], "2026-11-28")
        self.assertEqual(report["summary"], {
            "total_bus_count": 4, "total_driver_count": 5,
            "total_route_count": 3, "total_duration_minutes": 110,
            "average_driver_age_years": 37.8, "average_driver_experience_months": 25.2,
        })

    # Проверяет общий маршрут разных типов, уникальные списки и состав разрешённых полей.
    def test_type_groups_and_nested_lists(self):
        report = self.get_report()
        groups = {}
        for group in report["bus_types"]:
            groups[group["bus_type_id"]] = group
        self.assertEqual(len(groups), 4)
        first = groups[self.first_type.pk]
        second = groups[self.second_type.pk]
        self.assertEqual((first["bus_count"], first["driver_count"], first["route_count"]), (1, 3, 2))
        self.assertEqual(first["total_duration_minutes"], 80)
        self.assertEqual(first["average_driver_age_years"], 39.67)
        self.assertEqual(first["average_driver_experience_months"], 40.0)
        self.assertEqual((second["bus_count"], second["driver_count"], second["route_count"]), (2, 1, 1))
        self.assertEqual(second["total_duration_minutes"], 40)
        self.assertEqual(second["routes"][0]["buses"], [{
            "bus_id": self.second_bus.pk, "registration_number": self.second_bus.registration_number,
        }])
        self.assertEqual(second["routes"][0]["drivers"][0]["driver_id"], self.third_driver.pk)
        self.assertEqual(len(first["routes"][0]["buses"]), 1)
        self.assertEqual(len(first["routes"][0]["drivers"]), 2)
        for group in report["bus_types"]:
            for route in group["routes"]:
                self.assertEqual(set(route), {
                    "route_id", "route_number", "start_point", "end_point", "service_start_time",
                    "service_end_time", "interval_minutes", "duration_minutes", "is_active", "buses", "drivers",
                })
                self.assertNotEqual(route["route_id"], self.empty_route.pk)
                for bus in route["buses"]:
                    self.assertEqual(set(bus), {"bus_id", "registration_number"})
                for driver in route["drivers"]:
                    self.assertEqual(set(driver), {"driver_id", "full_name", "driver_class", "total_experience_months"})
        for bus_type, expected_bus_count in ((self.empty_type, 0), (self.reserve_type, 1)):
            group = groups[bus_type.pk]
            self.assertEqual(group["bus_count"], expected_bus_count)
            self.assertEqual(group["routes"], [])
            self.assertEqual(group["driver_count"], 0)
            self.assertEqual(group["route_count"], 0)
            self.assertEqual(group["total_duration_minutes"], 0)
            self.assertIsNone(group["average_driver_age_years"])
            self.assertIsNone(group["average_driver_experience_months"])

    # Проверяет устранение повторных связей внутри маршрута и всей группы типа.
    def test_repeated_assignments_do_not_duplicate_statistics(self):
        for route in (self.first_route, self.second_route):
            DriverAssignment.objects.create(
                driver=self.first_driver, bus=self.first_bus, route=route, start_date="2026-01-01",
            )
        report = self.get_report()
        first = report["bus_types"][0]
        self.assertEqual(first["driver_count"], 3)
        self.assertEqual(first["route_count"], 2)
        self.assertEqual(first["total_duration_minutes"], 80)
        self.assertEqual(first["average_driver_age_years"], 39.67)
        self.assertEqual(len(first["routes"][0]["buses"]), 1)
        self.assertEqual(len(first["routes"][0]["drivers"]), 2)
        self.assertEqual(report["summary"]["total_duration_minutes"], 110)

    # Проверяет исключение назначений с недействующими участниками и неактивным маршрутом.
    def test_assignments_require_current_participants_and_route(self):
        expected = self.get_report()
        for driver, bus, route in (
            (self.first_driver, self.old_bus, self.empty_route),
            (self.first_driver, self.future_bus, self.empty_route),
            (self.old_driver, self.first_bus, self.empty_route),
            (self.future_driver, self.first_bus, self.empty_route),
            (self.free_driver, self.reserve_bus, self.inactive_route),
        ):
            DriverAssignment.objects.create(
                driver=driver, bus=bus, route=route, start_date="2026-11-28",
            )
        self.assertEqual(self.get_report(), expected)

    # Проверяет включительность дат поступления, увольнения, списания и периода назначения.
    def test_inclusive_date_boundaries(self):
        self.future_bus.arrival_date = self.report_date
        self.future_bus.write_off_date = self.report_date
        self.future_bus.save()
        self.future_driver.employment_date = self.report_date
        self.future_driver.dismissal_date = self.report_date
        self.future_driver.save()
        self.third_assignment.start_date = self.report_date
        self.third_assignment.save()
        self.fifth_assignment.end_date = self.report_date
        self.fifth_assignment.save()
        report = self.get_report()
        self.assertEqual(report["summary"]["total_bus_count"], 5)
        self.assertEqual(report["summary"]["total_driver_count"], 6)
        self.assertEqual(report["bus_types"][0]["route_count"], 2)
        self.assertEqual(report["bus_types"][1]["route_count"], 1)

    # Проверяет null для средних при отсутствии работающих водителей.
    def test_no_working_drivers(self):
        Driver.objects.all().update(dismissal_date=self.report_date - timedelta(days=1))
        report = self.get_report()
        self.assertEqual(report["summary"]["total_driver_count"], 0)
        self.assertEqual(report["summary"]["total_route_count"], 3)
        self.assertEqual(report["summary"]["total_duration_minutes"], 110)
        self.assertIsNone(report["summary"]["average_driver_age_years"])
        self.assertIsNone(report["summary"]["average_driver_experience_months"])
        for group in report["bus_types"]:
            self.assertEqual(group["driver_count"], 0)
            self.assertEqual(group["routes"], [])
            self.assertIsNone(group["average_driver_age_years"])
            self.assertIsNone(group["average_driver_experience_months"])

    # Проверяет нулевые группы при отсутствии действующих автобусов.
    def test_no_current_buses(self):
        Bus.objects.all().update(write_off_date=self.report_date - timedelta(days=1))
        report = self.get_report()
        self.assertEqual(report["summary"]["total_bus_count"], 0)
        self.assertEqual(report["summary"]["total_driver_count"], 5)
        self.assertEqual(report["summary"]["total_route_count"], 3)
        for group in report["bus_types"]:
            self.assertEqual(group["bus_count"], 0)
            self.assertEqual(group["routes"], [])
            self.assertEqual(group["driver_count"], 0)
            self.assertIsNone(group["average_driver_age_years"])

    # Проверяет нулевую длительность при отсутствии активных маршрутов.
    def test_no_active_routes(self):
        Route.objects.all().update(is_active=False)
        report = self.get_report()
        self.assertEqual(report["summary"]["total_route_count"], 0)
        self.assertEqual(report["summary"]["total_duration_minutes"], 0)
        self.assertEqual(report["summary"]["total_bus_count"], 4)
        self.assertEqual(report["summary"]["total_driver_count"], 5)
        for group in report["bus_types"]:
            self.assertEqual(group["routes"], [])
            self.assertEqual(group["total_duration_minutes"], 0)

    # Проверяет использование существующего метода стажа и независимость отчёта от замен в сменах.
    def test_experience_method_and_shift_independence(self):
        expected = self.get_report()
        WorkShift.objects.create(
            assignment=self.first_assignment, status="completed", deviation_reason="other",
            actual_driver=self.third_driver, actual_bus=self.reserve_bus,
            planned_start_at=datetime.fromisoformat("2026-11-28T06:00:00+03:00"),
            planned_end_at=datetime.fromisoformat("2026-11-28T14:00:00+03:00"),
        )
        self.assertEqual(self.get_report(), expected)
        with patch("transport.models.Driver.calculate_total_experience", return_value=123):
            report = self.get_report()
        self.assertEqual(report["summary"]["average_driver_experience_months"], 123.0)
        self.assertEqual(report["bus_types"][0]["average_driver_experience_months"], 123.0)
        self.assertEqual(report["bus_types"][0]["routes"][0]["drivers"][0]["total_experience_months"], 123)

    # Проверяет сохранение обязательной авторизации и доступность только GET.
    def test_report_permissions_and_get_only(self):
        anonymous = APIClient()
        self.assertEqual(anonymous.get("/api/bus-types/park-report/").status_code, 401)
        self.assertEqual(self.client.post("/api/bus-types/park-report/", {}, format="json").status_code, 405)


class AuthenticationTests(APITestCase):
    # Создаёт пользователей и служебные записи только в отдельной тестовой базе.
    @classmethod
    def setUpTestData(cls):
        cls.test_password = "StudyAuth-9027-Example!"
        cls.regular_user = User.objects.create_user(
            username="auth_regular", password=cls.test_password, email="regular@example.com",
        )
        cls.staff_user = User.objects.create_user(
            username="auth_staff", password=cls.test_password, is_staff=True,
        )
        cls.other_user = User.objects.create_user(username="auth_other", password=cls.test_password)
        cls.bus_type = BusType.objects.create(type_name="ПАЗ", capacity=45)
        cls.bus = Bus.objects.create(
            registration_number="А101АА", bus_type=cls.bus_type, arrival_date="2020-01-01",
        )
        cls.route = Route.objects.create(
            route_number=15, start_point="Вокзал", end_point="Центр",
            service_start_time="06:00", service_end_time="23:00",
            interval_minutes=15, duration_minutes=40,
        )
        cls.driver_class = DriverClass.objects.create(class_name="1 класс")
        cls.passport = PassportDriver.objects.create(
            passport_series="0000", passport_number="1",
            passport_issue_date="2015-01-01", passport_issued_by="Учебный пример",
        )
        cls.free_passport = PassportDriver.objects.create(
            passport_series="0000", passport_number="2",
            passport_issue_date="2015-01-01", passport_issued_by="Учебный пример",
        )
        cls.driver = Driver.objects.create(
            last_name="Учебный", first_name="Водитель", birth_date="1990-01-01",
            employment_date="2020-01-01", passport=cls.passport,
            driver_class=cls.driver_class, user=cls.regular_user,
        )
        cls.tariff = SalaryTariff.objects.create(
            driver_class=cls.driver_class, experience_from_month=0,
            experience_to_month=None, monthly_salary="65000.00",
        )
        cls.assignment = DriverAssignment.objects.create(
            driver=cls.driver, bus=cls.bus, route=cls.route, start_date="2026-01-01",
        )
        cls.shift = WorkShift.objects.create(
            assignment=cls.assignment, status="completed", actual_driver=cls.driver, actual_bus=cls.bus,
            planned_start_at=datetime.fromisoformat("2026-11-26T06:00:00+03:00"),
            planned_end_at=datetime.fromisoformat("2026-11-26T14:00:00+03:00"),
        )
        cls.resources = [
            ("bus-types", cls.bus_type.pk), ("buses", cls.bus.pk), ("routes", cls.route.pk),
            ("passports", cls.passport.pk), ("driver-classes", cls.driver_class.pk),
            ("drivers", cls.driver.pk), ("salary-tariffs", cls.tariff.pk),
            ("assignments", cls.assignment.pk), ("shifts", cls.shift.pk),
        ]
        cls.analytics = [
            f"/api/routes/{cls.route.pk}/drivers-schedule/", "/api/routes/service-hours/",
            "/api/routes/total-duration/", "/api/buses/not-on-line/?date=2026-11-26",
            "/api/driver-classes/driver-count/", "/api/bus-types/park-report/",
        ]

    # Получает настоящий токен через Djoser и передаёт его в стандартном заголовке.
    def obtain_token(self, user):
        self.client.credentials()
        response = self.client.post("/auth/token/login/", {
            "username": user.username, "password": self.test_password,
        }, format="json")
        self.assertEqual(response.status_code, 200)
        token = response.data["auth_token"]
        self.assertTrue(Token.objects.filter(user=user, key=token).exists())
        self.client.credentials(HTTP_AUTHORIZATION="Token " + token)
        return token

    # Проверяет публичную регистрацию, хеш пароля, запрет повышения прав и отсутствие автосоздания водителя.
    def test_registration(self):
        driver_count = Driver.objects.count()
        data = {
            "username": "new_registered", "email": "new@example.com", "password": self.test_password,
            "is_staff": True, "is_superuser": True,
        }
        response = self.client.post("/auth/users/", data, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertNotIn("password", response.data)
        user = User.objects.get(username="new_registered")
        self.assertNotEqual(user.password, self.test_password)
        self.assertTrue(user.check_password(self.test_password))
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)
        self.assertEqual(Driver.objects.count(), driver_count)
        self.driver.refresh_from_db()
        self.assertEqual(self.driver.user_id, self.regular_user.pk)
        response = self.client.post("/auth/users/", data, format="json")
        self.assertEqual(response.status_code, 400)
        self.obtain_token(user)
        self.assertEqual(self.client.get("/auth/users/me/").data["id"], user.pk)

    # Проверяет обязательные данные и стандартную проверку слабого пароля.
    def test_invalid_registration(self):
        for data in ({}, {"username": "weak_user", "password": "123"}, {"username": "no_password"}):
            response = self.client.post("/auth/users/", data, format="json")
            self.assertEqual(response.status_code, 400)
        self.assertFalse(User.objects.filter(username="weak_user").exists())
        self.assertFalse(User.objects.filter(username="no_password").exists())

    # Проверяет отказ в выдаче токена при неверном логине или пароле.
    def test_invalid_login(self):
        for username, password in (
            (self.regular_user.username, "wrong-password"), ("missing_user", self.test_password),
        ):
            response = self.client.post("/auth/token/login/", {
                "username": username, "password": password,
            }, format="json")
            self.assertEqual(response.status_code, 400)
            self.assertNotIn("auth_token", response.data)
        self.assertFalse(Token.objects.filter(user=self.regular_user).exists())

    # Проверяет данные владельца токена и отказ без действительной аутентификации.
    def test_current_user_authentication(self):
        self.assertEqual(self.client.get("/auth/users/me/").status_code, 401)
        self.client.credentials(HTTP_AUTHORIZATION="Token invalid-test-value")
        self.assertEqual(self.client.get("/auth/users/me/").status_code, 401)
        self.obtain_token(self.regular_user)
        response = self.client.get("/auth/users/me/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["id"], self.regular_user.pk)
        self.assertEqual(response.data["username"], self.regular_user.username)
        self.assertNotIn("password", response.data)

    # Проверяет скрытие чужих учётных записей и запрет их изменения и удаления.
    def test_other_user_accounts_are_protected(self):
        self.obtain_token(self.regular_user)
        response = self.client.get("/auth/users/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["id"], self.regular_user.pk)
        url = f"/auth/users/{self.other_user.pk}/"
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(self.client.patch(url, {"email": "changed@example.com"}, format="json").status_code, 404)
        self.assertEqual(self.client.put(url, {
            "username": "changed", "email": "changed@example.com",
        }, format="json").status_code, 404)
        self.assertIn(self.client.delete(url, {"current_password": self.test_password}, format="json").status_code, (403, 404))
        self.other_user.refresh_from_db()
        self.assertEqual(self.other_user.username, "auth_other")
        self.assertEqual(self.other_user.email, "")

    # Проверяет невозможность назначить себе права через собственную учётную запись Djoser.
    def test_cannot_promote_own_account(self):
        self.obtain_token(self.regular_user)
        for url in ("/auth/users/me/", f"/auth/users/{self.regular_user.pk}/"):
            for method in ("patch", "put"):
                data = {"is_staff": True, "is_superuser": True}
                if method == "put":
                    data["username"] = self.regular_user.username
                    data["email"] = self.regular_user.email
                    response = self.client.put(url, data, format="json")
                else:
                    response = self.client.patch(url, data, format="json")
                self.assertEqual(response.status_code, 200)
                self.regular_user.refresh_from_db()
                self.assertFalse(self.regular_user.is_staff)
                self.assertFalse(self.regular_user.is_superuser)

    # Проверяет удаление токена, отказ после выхода и повторный вход без браузерной сессии.
    def test_logout_and_login_again(self):
        old_token = self.obtain_token(self.regular_user)
        response = self.client.post("/auth/token/logout/", {}, format="json")
        self.assertEqual(response.status_code, 204)
        self.assertFalse(Token.objects.filter(key=old_token).exists())
        self.assertEqual(self.client.get("/auth/users/me/").status_code, 401)
        self.assertEqual(self.client.get("/api/buses/").status_code, 401)
        new_token = self.obtain_token(self.regular_user)
        self.assertNotEqual(new_token, old_token)
        self.assertEqual(self.client.get("/auth/users/me/").status_code, 200)
        self.assertEqual(self.client.get("/api/buses/").status_code, 403)

    # Проверяет все служебные ресурсы и аналитику без аутентификации.
    def test_anonymous_access_denied(self):
        for resource, identifier in self.resources:
            list_url = f"/api/{resource}/"
            detail_url = f"{list_url}{identifier}/"
            self.assertEqual(self.client.get(list_url).status_code, 401)
            self.assertEqual(self.client.get(detail_url).status_code, 401)
            self.assertEqual(self.client.post(list_url, {}, format="json").status_code, 401)
            self.assertEqual(self.client.put(detail_url, {}, format="json").status_code, 401)
            self.assertEqual(self.client.patch(detail_url, {}, format="json").status_code, 401)
            self.assertEqual(self.client.delete(detail_url).status_code, 401)
        for url in self.analytics:
            self.assertEqual(self.client.get(url).status_code, 401)

    # Проверяет запрет всех CRUD-действий и аналитики для обычного владельца действительного токена.
    def test_regular_user_access_denied(self):
        self.obtain_token(self.regular_user)
        for resource, identifier in self.resources:
            list_url = f"/api/{resource}/"
            detail_url = f"{list_url}{identifier}/"
            self.assertEqual(self.client.get(list_url).status_code, 403)
            self.assertEqual(self.client.get(detail_url).status_code, 403)
            self.assertEqual(self.client.post(list_url, {}, format="json").status_code, 403)
            self.assertEqual(self.client.put(detail_url, {}, format="json").status_code, 403)
            self.assertEqual(self.client.patch(detail_url, {}, format="json").status_code, 403)
            self.assertEqual(self.client.delete(detail_url).status_code, 403)
        for url in self.analytics:
            self.assertEqual(self.client.get(url).status_code, 403)

    # Проверяет доступ сотрудника по настоящему токену ко всем ресурсам, вложенным ответам и аналитике.
    def test_staff_token_access(self):
        self.obtain_token(self.staff_user)
        for resource, identifier in self.resources:
            self.assertEqual(self.client.get(f"/api/{resource}/").status_code, 200)
            self.assertEqual(self.client.get(f"/api/{resource}/{identifier}/").status_code, 200)
        for url in self.analytics:
            self.assertEqual(self.client.get(url).status_code, 200)
        response = self.client.get(f"/api/drivers/{self.driver.pk}/")
        self.assertIn("routes", response.data)
        self.assertIn("monthly_salary", response.data)
        self.assertIn("total_experience_months", response.data)
        response = self.client.get(f"/api/bus-types/{self.bus_type.pk}/")
        self.assertIn("buses", response.data)

    # Проверяет запись по токену сотрудника, PROTECT и неизменяемую привязку водителя к пользователю.
    def test_staff_writes_and_driver_user(self):
        self.obtain_token(self.staff_user)
        response = self.client.post("/api/bus-types/", {"type_name": "ЛиАЗ", "capacity": 100}, format="json")
        self.assertEqual(response.status_code, 201)
        url = f"/api/bus-types/{response.data['bus_type_id']}/"
        self.assertEqual(self.client.put(url, {"type_name": "ЛиАЗ", "capacity": 90}, format="json").status_code, 200)
        self.assertEqual(self.client.patch(url, {"capacity": 80}, format="json").status_code, 200)
        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertEqual(self.client.delete(f"/api/bus-types/{self.bus_type.pk}/").status_code, 400)
        self.assertEqual(self.client.patch(f"/api/routes/{self.route.pk}/", {"route_number": 0}, format="json").status_code, 400)
        url = f"/api/drivers/{self.driver.pk}/"
        response = self.client.get(url)
        data = dict(response.data)
        data["user"] = self.other_user.pk
        self.assertEqual(self.client.put(url, data, format="json").status_code, 200)
        self.assertEqual(self.client.patch(url, {"user": self.other_user.pk}, format="json").status_code, 200)
        self.driver.refresh_from_db()
        self.assertEqual(self.driver.user_id, self.regular_user.pk)
        response = self.client.post("/api/drivers/", {
            "last_name": "Новый", "first_name": "Водитель", "birth_date": "1995-01-01",
            "employment_date": "2020-01-01", "passport": self.free_passport.pk,
            "driver_class": self.driver_class.pk, "user": self.other_user.pk,
        }, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertIsNone(response.data["user"])

    # Проверяет SessionAuthentication через реальный вход в существующую административную панель.
    def test_staff_session_authentication(self):
        response = self.client.post("/admin/login/", {
            "username": self.staff_user.username, "password": self.test_password, "next": "/api/buses/",
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.client.get("/api/buses/").status_code, 200)
