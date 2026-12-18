from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from .models import Car, Ownership

User = get_user_model()

class GarageTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="owner1",
            password="StrongPass123!",
            passport_number="1234 567890",
            home_address="Москва",
            nationality="Россия",
        )
        self.car = Car.objects.create(
            brand="Toyota",
            model_name="Camry",
            year=2020,
            registration_number="A123AA",
            vin="JTNB11HK303000001",
        )

    def test_car_list_is_available(self):
        response = self.client.get(reverse("car_list"))
        self.assertEqual(response.status_code, 200)

    def test_owner_detail(self):
        response = self.client.get(reverse("owner_detail", args=[self.user.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.user.passport_number)

    def test_ownership_record(self):
        record = Ownership.objects.create(
            owner=self.user,
            car=self.car,
            start_date="2022-01-01",
        )
        self.assertEqual(record.car, self.car)

    def test_regular_user_cannot_open_car_create(self):
        self.client.login(username="owner1", password="StrongPass123!")
        response = self.client.get(reverse("car_create"))
        self.assertRedirects(response, reverse("car_list"))
