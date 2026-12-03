from datetime import date

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import Client, TestCase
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

    def test_home_redirects_to_owner_list(self):
        self.assertRedirects(self.client.get("/"), reverse("owner_list"))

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


class Practice22Tests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.owner = Owner.objects.create(last_name="Смирнов", first_name="Алексей")
        cls.car = Car.objects.create(registration_number="М111ММ178", brand="Lada", model="Vesta", color="Серый")
        cls.other_car = Car.objects.create(registration_number="Р222РР178", brand="Renault", model="Logan")
        cls.ownership = Ownership.objects.create(owner=cls.owner, car=cls.car, start_date="2025-01-01")

    def test_lists_contain_records_and_links_to_details(self):
        for name, obj in (("owner_list", self.owner), ("car_list", self.car)):
            with self.subTest(page=name):
                response = self.client.get(reverse(name))
                self.assertContains(response, str(obj) if name == "owner_list" else "Lada Vesta")
                self.assertContains(response, f'href="{obj.get_absolute_url()}"')

    def test_empty_lists_still_offer_create_actions(self):
        Car.objects.all().delete()
        Owner.objects.all().delete()
        for name, text, create in (
            ("owner_list", "Владельцев пока нет", "owner_create"),
            ("car_list", "Автомобилей пока нет", "car_create"),
        ):
            with self.subTest(page=name):
                response = self.client.get(reverse(name))
                self.assertContains(response, text)
                self.assertContains(response, reverse(create))

    def test_owner_creation_saves_and_redirects_to_details(self):
        response = self.client.post(reverse("owner_create"), {
            "last_name": "Орлова", "first_name": "Мария", "birth_date": "1995-04-20",
        })
        owner = Owner.objects.get(last_name="Орлова")
        self.assertEqual(owner.birth_date, date(1995, 4, 20))
        self.assertRedirects(response, owner.get_absolute_url())

    def test_invalid_owner_does_not_save_and_preserves_input(self):
        response = self.client.post(reverse("owner_create"), {
            "last_name": "", "first_name": "Мария", "birth_date": "invalid",
        })
        self.assertEqual(Owner.objects.count(), 1)
        self.assertIn("last_name", response.context["form"].errors)
        self.assertIn("birth_date", response.context["form"].errors)
        self.assertContains(response, 'value="Мария"')

    def test_car_details_show_owner_history_and_actions(self):
        response = self.client.get(self.car.get_absolute_url())
        for value in ("Lada Vesta", "М111ММ178", "Смирнов Алексей", "01.01.2025"):
            self.assertContains(response, value)
        self.assertContains(response, reverse("car_update", args=[self.car.pk]))
        self.assertContains(response, reverse("car_delete", args=[self.car.pk]))

    def test_car_creation_saves_and_redirects_to_details(self):
        response = self.client.post(reverse("car_create"), {
            "registration_number": "С333СС178", "brand": "Volkswagen", "model": "Polo", "color": "",
        })
        car = Car.objects.get(registration_number="С333СС178")
        self.assertRedirects(response, car.get_absolute_url())
        self.assertContains(self.client.get(car.get_absolute_url()), "Не указан")

    def test_duplicate_registration_is_rejected(self):
        response = self.client.post(reverse("car_create"), {
            "registration_number": self.car.registration_number, "brand": "Lada", "model": "Granta", "color": "",
        })
        self.assertIn("registration_number", response.context["form"].errors)
        self.assertEqual(Car.objects.count(), 2)

    def test_update_form_is_prefilled_and_saves_changes(self):
        url = reverse("car_update", args=[self.car.pk])
        self.assertContains(self.client.get(url), 'value="Vesta"')
        response = self.client.post(url, {
            "registration_number": self.car.registration_number, "brand": "Lada", "model": "Vesta SW", "color": "Белый",
        })
        self.car.refresh_from_db()
        self.assertEqual((self.car.model, self.car.color), ("Vesta SW", "Белый"))
        self.assertRedirects(response, self.car.get_absolute_url())

    def test_invalid_update_does_not_change_saved_car(self):
        response = self.client.post(reverse("car_update", args=[self.car.pk]), {
            "registration_number": self.other_car.registration_number, "brand": "Lada", "model": "Changed", "color": "",
        })
        self.assertIn("registration_number", response.context["form"].errors)
        self.car.refresh_from_db()
        self.assertEqual(self.car.model, "Vesta")

    def test_delete_requires_post_and_preserves_owners(self):
        url = reverse("car_delete", args=[self.car.pk])
        self.assertContains(self.client.get(url), "Удалить автомобиль?")
        self.assertEqual(self.client.delete(url).status_code, 405)
        self.assertTrue(Car.objects.filter(pk=self.car.pk).exists())
        response = self.client.post(url)
        self.assertRedirects(response, reverse("car_list"))
        self.assertFalse(Car.objects.filter(pk=self.car.pk).exists())
        self.assertFalse(Ownership.objects.filter(pk=self.ownership.pk).exists())
        self.assertTrue(Owner.objects.filter(pk=self.owner.pk).exists())

    def test_unknown_car_returns_404_on_each_object_page(self):
        for name in ("car_detail", "car_update", "car_delete"):
            with self.subTest(page=name):
                self.assertEqual(self.client.get(reverse(name, args=[9999])).status_code, 404)

    def test_creation_and_deletion_reject_post_without_csrf(self):
        client = Client(enforce_csrf_checks=True)
        for url in (reverse("owner_create"), reverse("car_create"), reverse("car_delete", args=[self.car.pk])):
            with self.subTest(url=url):
                self.assertEqual(client.post(url, {}).status_code, 403)
        self.assertEqual(Car.objects.count(), 2)
        self.assertEqual(Owner.objects.count(), 1)


class Practice22DemoDataTests(TestCase):
    fixtures = ["practice_22"]

    def test_demo_contains_baseline_and_required_new_records(self):
        self.assertEqual(Owner.objects.count(), 6)
        self.assertEqual(Car.objects.count(), 7)
        self.assertEqual(Ownership.objects.count(), 6)
        self.assertEqual(DriverLicense.objects.count(), 2)
        for pk in (1, 2):
            self.assertEqual(Owner.objects.get(pk=pk).cars.distinct().count(), 3)

    def test_demo_pages_are_accessible_and_periods_are_valid(self):
        for obj in list(Owner.objects.all()) + list(Car.objects.all()):
            with self.subTest(record=str(obj)):
                self.assertEqual(self.client.get(obj.get_absolute_url()).status_code, 200)
        for ownership in Ownership.objects.all():
            ownership.full_clean()
