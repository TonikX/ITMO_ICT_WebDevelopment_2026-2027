from datetime import timedelta
from django.core.exceptions import ValidationError
from django.test import TestCase, Client
from django.urls import reverse
from django.utils import timezone
from .models import User, Car, Ownership


class PracticeTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.staff = User.objects.create_user("staff", password="StrongTest!2026", is_staff=True)
        cls.user = User.objects.create_user("user", password="StrongTest!2026")
        cls.owner = User.objects.create_user(
            "owner", first_name="Анна", last_name="Примерова", is_car_owner=True
        )
        cls.car = Car.objects.create(
            license_plate="А001", brand="Lada", model_name="Vesta", color="Белый"
        )

    def test_registration_cannot_elevate_privileges(self):
        response = self.client.post(
            reverse("register"),
            {
                "username": "newuser",
                "password1": "MapleGarden!2026",
                "password2": "MapleGarden!2026",
                "is_staff": "on",
                "is_superuser": "on",
            },
        )
        self.assertEqual(response.status_code, 302)
        user = User.objects.get(username="newuser")
        self.assertFalse(user.is_staff or user.is_superuser or user.is_car_owner)
        self.assertTrue(user.check_password("MapleGarden!2026"))

    def test_practice_is_staff_only_including_write_endpoints(self):
        paths = [
            reverse("practice:owner_list"),
            reverse("practice:owner_detail", args=[self.owner.pk]),
            reverse("practice:owner_create"),
            reverse("practice:car_list"),
            reverse("practice:car_create"),
            reverse("practice:car_detail", args=[self.car.pk]),
            reverse("practice:car_update", args=[self.car.pk]),
            reverse("practice:car_delete", args=[self.car.pk]),
        ]
        for path in paths:
            self.assertEqual(self.client.get(path).status_code, 302)
        self.client.force_login(self.user)
        for path in paths:
            self.assertEqual(self.client.get(path).status_code, 403)
            self.assertEqual(self.client.post(path, {}).status_code, 403)
        self.assertTrue(Car.objects.filter(pk=self.car.pk).exists())

    def test_owner_form_saves_custom_user_fields_and_hashed_password(self):
        self.client.force_login(self.staff)
        data = {
            "username": "newowner",
            "first_name": "Иван",
            "last_name": "Учебный",
            "birth_date": "2000-03-10",
            "passport_number": "DEMO-1111",
            "home_address": "Учебный дом",
            "nationality": "Демо",
            "password1": "AnotherOwner!2026",
            "password2": "AnotherOwner!2026",
        }
        response = self.client.post(reverse("practice:owner_create"), data)
        self.assertEqual(response.status_code, 302)
        owner = User.objects.get(username="newowner")
        self.assertTrue(owner.is_car_owner)
        self.assertEqual(owner.passport_number, "DEMO-1111")
        self.assertTrue(owner.check_password(data["password1"]))
        self.assertContains(self.client.get(response.url), "Учебный дом")

    def test_owner_form_rejects_future_birth_date(self):
        self.client.force_login(self.staff)
        data = {
            "username": "future",
            "first_name": "Иван",
            "last_name": "Учебный",
            "birth_date": "2999-03-10",
            "passport_number": "DEMO",
            "home_address": "Дом",
            "nationality": "Демо",
            "password1": "FutureOwner!2026",
            "password2": "FutureOwner!2026",
        }
        self.assertContains(
            self.client.post(reverse("practice:owner_create"), data), "не может быть в будущем"
        )
        self.assertFalse(User.objects.filter(username="future").exists())

    def test_car_cbv_create_update_delete(self):
        self.client.force_login(self.staff)
        data = {
            "license_plate": "test01",
            "brand": "Toyota",
            "model_name": "Corolla",
            "color": "Синий",
        }
        self.assertEqual(self.client.post(reverse("practice:car_create"), data).status_code, 302)
        car = Car.objects.get(license_plate="TEST01")
        data["color"] = "Красный"
        self.assertEqual(
            self.client.post(reverse("practice:car_update", args=[car.pk]), data).status_code, 302
        )
        self.assertContains(
            self.client.get(reverse("practice:car_detail", args=[car.pk])), "Красный"
        )
        delete_url = reverse("practice:car_delete", args=[car.pk])
        self.assertEqual(self.client.get(delete_url).status_code, 200)
        self.assertTrue(Car.objects.filter(pk=car.pk).exists())
        self.assertEqual(self.client.post(delete_url).status_code, 302)
        self.assertFalse(Car.objects.filter(pk=car.pk).exists())

    def test_search_filter_and_pagination(self):
        self.client.force_login(self.staff)
        for i in range(8):
            Car.objects.create(
                license_plate="ТЕСТ{}".format(i), brand="Toyota", model_name="Demo", color="Синий"
            )
        response = self.client.get(
            reverse("practice:car_list"), {"q": "Toyota", "color": "Синий", "page": 2}
        )
        self.assertContains(response, "Toyota")
        self.assertNotContains(response, "Vesta")
        self.assertEqual(len(response.context_data["object_list"]), 2)
        self.assertContains(response, "q=Toyota")
        self.assertContains(
            self.client.get(reverse("practice:owner_list"), {"q": "Анна"}), "Примерова"
        )

    def test_ownership_intersection_rejected_and_adjacent_allowed(self):
        start = timezone.now()
        end = start + timedelta(days=10)
        Ownership.objects.create(owner=self.owner, car=self.car, start_date=start, end_date=end)
        with self.assertRaises(ValidationError):
            Ownership.objects.create(
                owner=self.owner, car=self.car, start_date=start + timedelta(days=1)
            )
        Ownership.objects.create(owner=self.owner, car=self.car, start_date=end)
        self.assertEqual(self.car.ownerships.count(), 2)

    def test_ownership_invalid_dates(self):
        now = timezone.now()
        with self.assertRaises(ValidationError):
            Ownership.objects.create(owner=self.owner, car=self.car, start_date=now, end_date=now)

    def test_csrf_and_post_only_logout(self):
        client = Client(enforce_csrf_checks=True)
        self.assertEqual(client.post(reverse("register"), {}).status_code, 403)
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse("logout")).status_code, 405)
        self.assertEqual(self.client.post(reverse("logout")).status_code, 302)

    def test_admin_custom_user_fields_and_all_models(self):
        admin = User.objects.create_superuser("admin", "demo@example.test", "AdminTest!2026")
        self.client.force_login(admin)
        self.assertContains(
            self.client.get("/admin/project_first_app/user/{}/change/".format(self.owner.pk)),
            "passport_number",
        )
        for model in ["user", "car", "ownership", "driverlicense"]:
            self.assertEqual(
                self.client.get("/admin/project_first_app/{}/".format(model)).status_code, 200
            )
