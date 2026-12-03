from datetime import date

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from .models import Car, DriverLicense, Owner, Ownership


class Practice21Tests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.owner = Owner.objects.create(last_name="Иванов", first_name="Иван", birth_date="1990-05-12")
        cls.other_owner = Owner.objects.create(last_name="Петрова", first_name="Анна")
        cls.car = Car.objects.create(registration_number="А123АА178", brand="Toyota", model="Corolla")
        cls.history = Ownership.objects.create(
            owner=cls.owner, car=cls.car, start_date=date(2020, 1, 1), end_date=date(2022, 12, 31)
        )
        cls.admin = get_user_model().objects.create_superuser(username="test_admin", password="test-password-21")

    def test_owner_page_contains_fields_and_related_records(self):
        DriverLicense.objects.create(owner=self.owner, number="7800123456", category="B", issue_date="2010-06-01")
        response = self.client.get(self.owner.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "owner.html")
        for value in ("Иванов", "Иван", "12.05.1990", "Toyota Corolla", "А123АА178", "7800123456"):
            self.assertContains(response, value)

    def test_unknown_owner_returns_404(self):
        self.assertEqual(self.client.get(reverse("owner_detail", args=[9999])).status_code, 404)

    def test_owner_without_related_data_has_empty_states(self):
        response = self.client.get(self.other_owner.get_absolute_url())
        for value in ("Не указана", "Автомобили пока не добавлены", "Водительские удостоверения пока не добавлены"):
            self.assertContains(response, value)

    def test_home_redirects_to_first_owner(self):
        self.assertRedirects(self.client.get("/"), reverse("owner_detail", args=[1]))

    def test_overlap_is_rejected_for_a_different_owner(self):
        ownership = Ownership(owner=self.other_owner, car=self.car, start_date=date(2022, 12, 31))
        with self.assertRaises(ValidationError):
            ownership.full_clean()

    def test_sequential_ownership_and_editing_same_record_are_allowed(self):
        self.history.full_clean()
        ownership = Ownership(owner=self.other_owner, car=self.car, start_date=date(2023, 1, 1))
        ownership.full_clean()
        ownership.save()
        self.assertEqual(self.other_owner.cars.get(), self.car)

    def test_reversed_dates_are_rejected(self):
        self.history.end_date = date(2019, 12, 31)
        with self.assertRaises(ValidationError):
            self.history.full_clean()

    def test_admin_rejects_overlapping_ownership(self):
        self.client.force_login(self.admin)
        response = self.client.post(reverse("admin:project_first_app_ownership_add"), {
            "owner": self.other_owner.pk, "car": self.car.pk,
            "start_date": "2022-12-31", "end_date": "", "_save": "Сохранить",
        })
        self.assertContains(response, "У автомобиля уже есть владелец")
        self.assertEqual(Ownership.objects.count(), 1)

    def test_all_models_are_accessible_in_admin(self):
        self.client.force_login(self.admin)
        for model in ("owner", "car", "ownership", "driverlicense"):
            with self.subTest(model=model):
                response = self.client.get(reverse(f"admin:project_first_app_{model}_changelist"))
                self.assertEqual(response.status_code, 200)


class DemoDataTests(TestCase):
    fixtures = ["practice_21"]

    def test_demo_has_required_owners_and_cars(self):
        self.assertEqual(Owner.objects.count(), 2)
        self.assertEqual(Car.objects.count(), 4)
        self.assertEqual(Ownership.objects.count(), 6)
        self.assertEqual(DriverLicense.objects.count(), 2)
        for owner in Owner.objects.all():
            self.assertEqual(owner.cars.distinct().count(), 3)
            self.assertEqual(self.client.get(owner.get_absolute_url()).status_code, 200)

    def test_demo_ownership_periods_do_not_overlap(self):
        for ownership in Ownership.objects.all():
            ownership.full_clean()
