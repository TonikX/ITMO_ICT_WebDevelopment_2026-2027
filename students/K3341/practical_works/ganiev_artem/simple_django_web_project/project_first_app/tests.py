import json
from datetime import date
from io import StringIO
from secrets import token_urlsafe
from urllib.error import HTTPError
from urllib.request import build_opener, ProxyHandler

from django.contrib import admin
from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.test import Client, LiveServerTestCase, TestCase
from django.urls import reverse

from .models import Car, DriverLicense, Owner, Ownership


def owner_form(number):
    password = token_urlsafe(28)
    return {
        "username": f"demo-owner-{number}",
        "first_name": f"Пример {number}",
        "last_name": "Учебный",
        "birth_date": "2000-01-15",
        "passport_number": f"DEMO-PASSPORT-{number}",
        "home_address": f"Учебный адрес {number}",
        "nationality": "Учебный пример",
        "password1": password,
        "password2": password,
    }


def car_form(number):
    return {
        "registration_number": f"DEMO-CAR-{number}",
        "make": "Toyota",
        "model": "Yaris",
        "color": "белый",
    }


class PracticeTwoTests(TestCase):
    def setUp(self):
        self.staff_password = token_urlsafe(28)
        self.staff = Owner.objects.create_superuser(
            username="demo-staff", password=self.staff_password,
            first_name="Учебный", last_name="Администратор",
        )

    def test_admin_creation_and_dated_ownerships(self):
        self.assertEqual(
            self.client.post(
                reverse("admin:login"),
                {"username": self.staff.username, "password": self.staff_password},
            ).status_code,
            302,
        )
        for model in (Car, DriverLicense, Owner, Ownership):
            self.assertTrue(admin.site.is_registered(model))
        self.assertContains(
            self.client.get(reverse("admin:project_first_app_owner_add")),
            "passport_number",
        )
        for number in (1, 2):
            response = self.client.post(
                reverse("admin:project_first_app_owner_add"), owner_form(number)
            )
            self.assertEqual(response.status_code, 302)
        for number in (1, 2, 3, 4):
            response = self.client.post(
                reverse("admin:project_first_app_car_add"), car_form(number)
            )
            self.assertEqual(response.status_code, 302)
        cars = list(Car.objects.order_by("registration_number"))
        first = Owner.objects.get(username="demo-owner-1")
        second = Owner.objects.get(username="demo-owner-2")
        for owner, selected_cars, year in ((first, cars[:3], 2021), (second, cars[1:], 2022)):
            for car in selected_cars:
                response = self.client.post(
                    reverse("admin:project_first_app_ownership_add"),
                    {"owner": owner.pk, "car": car.pk,
                     "start_date": f"{year}-01-01", "end_date": f"{year}-12-31"},
                )
                self.assertEqual(response.status_code, 302)
        self.assertEqual(first.cars.count(), 3)
        self.assertEqual(second.cars.count(), 3)
        self.assertEqual(Car.objects.count(), 4)
        overlap = Ownership(owner=second, car=cars[1], start_date=date(2021, 7, 1))
        with self.assertRaisesMessage(ValidationError, "Период пересекается"):
            overlap.full_clean()
        response = self.client.get(reverse("owner-detail", args=[first.pk]))
        self.assertContains(response, "DEMO-CAR-1")
        self.assertNotContains(response, first.passport_number)
        self.assertEqual(
            self.client.get(reverse("owner-detail", args=[999999])).status_code, 404
        )

    def test_forms_and_car_views(self):
        self.client.force_login(self.staff)
        for number in (1, 2, 3):
            form = owner_form(number)
            Owner.objects.create_user(
                username=form["username"], first_name=form["first_name"], last_name=form["last_name"]
            )
            Car.objects.create(**car_form(number))
        for number in (4, 5, 6):
            form = owner_form(number)
            response = self.client.post(reverse("owner-create"), form)
            owner = Owner.objects.get(username=form["username"])
            self.assertRedirects(response, reverse("owner-detail", args=[owner.pk]))
            self.assertTrue(owner.check_password(form["password1"]))
            self.assertEqual(owner.passport_number, form["passport_number"])
            self.assertEqual(owner.home_address, form["home_address"])
            self.assertEqual(owner.nationality, form["nationality"])
            response = self.client.post(reverse("car-create"), car_form(number))
            car = Car.objects.get(registration_number=f"DEMO-CAR-{number}")
            self.assertRedirects(response, reverse("car-detail", args=[car.pk]))
        self.assertEqual(Owner.objects.filter(is_staff=False).count(), 6)
        self.assertEqual(Car.objects.count(), 6)
        self.assertContains(self.client.get(reverse("owner-list")), "Пример 6")
        self.assertContains(self.client.get(reverse("car-list")), "DEMO-CAR-6")
        self.assertEqual(
            self.client.post(reverse("car-create"), car_form(6)).status_code, 200
        )
        self.assertEqual(Car.objects.count(), 6)
        car = Car.objects.get(registration_number="DEMO-CAR-6")
        changes = {**car_form(6), "color": "<b>синий</b>"}
        self.assertRedirects(
            self.client.post(reverse("car-update", args=[car.pk]), changes),
            reverse("car-detail", args=[car.pk]),
        )
        detail = self.client.get(reverse("car-detail", args=[car.pk]))
        self.assertContains(detail, "&lt;b&gt;синий&lt;/b&gt;")
        self.assertContains(self.client.get(reverse("car-delete", args=[car.pk])), "Удаление")
        self.assertTrue(Car.objects.filter(pk=car.pk).exists())
        self.assertRedirects(
            self.client.post(reverse("car-delete", args=[car.pk])),
            reverse("car-list"),
        )
        self.assertFalse(Car.objects.filter(pk=car.pk).exists())

    def test_restricted_routes_and_csrf(self):
        owner = Owner.objects.create_user(username="only-reader", first_name="Учебный", last_name="Читатель")
        self.assertEqual(self.client.get(reverse("owner-detail", args=[owner.pk])).status_code, 302)
        self.client.force_login(owner)
        self.assertEqual(self.client.post(reverse("car-create"), car_form(1)).status_code, 403)
        self.assertEqual(self.client.get(reverse("owner-list")).status_code, 302)
        guarded = Client(enforce_csrf_checks=True)
        guarded.force_login(self.staff)
        self.assertEqual(guarded.post(reverse("car-create"), car_form(1)).status_code, 403)
        self.assertFalse(Car.objects.exists())


class PracticeThirtyOneTests(TestCase):
    def test_orm_tasks_and_repeat_run(self):
        for _ in range(2):
            output = StringIO()
            call_command("practice31", stdout=output)
        result = json.loads(output.getvalue())
        self.assertEqual(Owner.objects.count(), 7)
        self.assertEqual(Car.objects.count(), 6)
        self.assertEqual(DriverLicense.objects.count(), 7)
        self.assertEqual(Ownership.objects.count(), 12)
        self.assertEqual(result["toyota_cars"], ["Corolla", "Yaris"])
        self.assertEqual(result["oleg_drivers"], ["orm-owner-1", "orm-owner-5"])
        self.assertEqual(result["sample_license"]["number"], "ORM-DL-1")
        self.assertEqual(result["red_car_owners"], ["orm-owner-1", "orm-owner-2", "orm-owner-4", "orm-owner-6"])
        self.assertEqual(result["owners_since_2010"], ["orm-owner-1"])
        self.assertEqual(result["earliest_license"], "2010-01-15")
        self.assertEqual(result["latest_yaris_ownership_end"], "2015-11-30")
        self.assertEqual(sorted(total for _, total in result["cars_per_driver"]), [1, 1, 1, 2, 2, 2, 3])
        self.assertEqual(sum(row["total"] for row in result["cars_by_make"]), 6)
        self.assertEqual(len(result["owners_by_license_issued"]), 7)


class LoopbackTests(LiveServerTestCase):
    def test_real_http(self):
        Car.objects.create(**car_form(1))
        opener = build_opener(ProxyHandler({}))
        with opener.open(f"{self.live_server_url}/") as response:
            self.assertEqual(response.status, 200)
            self.assertIn("DEMO-CAR-1", response.read().decode("utf-8"))
        with opener.open(f"{self.live_server_url}/api/warriors/?format=json") as response:
            self.assertEqual(response.status, 200)
            self.assertEqual(json.load(response), [])
        with self.assertRaises(HTTPError) as error:
            opener.open(f"{self.live_server_url}/cars/999999/")
        self.assertEqual(error.exception.code, 404)
