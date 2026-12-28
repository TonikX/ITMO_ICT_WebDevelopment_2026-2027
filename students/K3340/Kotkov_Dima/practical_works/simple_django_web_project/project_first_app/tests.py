from django.test import TestCase
from django.core.management import call_command
from django.core.exceptions import ValidationError
from .models import Owner, Car, Ownership


class PracticeTests(TestCase):
    def test_intervals(self):
        call_command("demo")
        self.assertEqual(Ownership.objects.count(), 8)
        self.assertContains(self.client.get("/owner/1"), "Анна")
        period = Ownership.objects.first()
        period.end = None
        with self.assertRaises(ValidationError):
            period.full_clean()

    def test_forms(self):
        for i in range(3):
            pwd = f"owner-{i}-Training#45"
            data = dict(
                username=f"tester{i}",
                first_name="Антон",
                last_name="Котов",
                birth="1997-04-04",
                passport=f"000011111{i}",
                address="Учебная 1",
                nationality="русский",
                password1=pwd,
                password2=pwd,
            )
            self.assertContains(
                self.client.post("/owner/new/", data, follow=True), data["passport"]
            )
            self.assertEqual(
                self.client.post(
                    "/cars/new/",
                    dict(plate=f"X00{i}", brand="Kia", model="Rio", color="Белый"),
                ).status_code,
                302,
            )
        self.assertEqual(Owner.objects.count(), 3)
        self.assertEqual(Car.objects.count(), 3)
        self.assertContains(self.client.get("/"), "tester1")
        self.assertContains(self.client.get("/cars/"), "X001")
        self.client.post(
            "/cars/1/edit/",
            dict(plate="X000", brand="Kia", model="Soul", color="Синий"),
        )
        self.assertContains(self.client.get("/cars/1/"), "Soul")
        self.client.post("/cars/1/delete/")
        self.assertEqual(Car.objects.count(), 2)
