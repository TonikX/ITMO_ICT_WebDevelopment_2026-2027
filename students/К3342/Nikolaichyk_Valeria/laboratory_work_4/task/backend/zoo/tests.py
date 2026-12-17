from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model

from .models import (
    Animal,
    Species,
    Department,
    HabitatZone,
    Building,
    Enclosure,
    AnimalEnclosure,
    Diet,
    DietType,
    Zoo,
    AnimalLease,
)

from django.utils import timezone
from datetime import timedelta


class ZooAPITests(APITestCase):

    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="testuser",
            password="TestPassword123!"
        )

        self.client.force_authenticate(user=self.user)

        self.today = timezone.localdate()
        self.start = self.today - timedelta(days=10)
        self.end = self.today + timedelta(days=30)

        self.species = Species.objects.create(
            name="Tiger",
            category="Predators"
        )

        self.department = Department.objects.create(
            name="Predators"
        )

        self.habitat = HabitatZone.objects.create(
            name="Forest",
            continent="Asia",
            country="Russia"
        )

        self.animal = Animal.objects.create(
            name="Amur",
            birth_date="2021-05-14",
            gender="male",
            species=self.species,
            department=self.department,
            habitat=self.habitat
        )

        self.building = Building.objects.create(
            name="Main building",
            department=self.department
        )

        self.enclosure = Enclosure.objects.create(
            name="Communal enclosure",
            building=self.building,
            is_communal=True
        )

        self.free_enclosure = Enclosure.objects.create(
            name="Free enclosure",
            building=self.building
        )

        self.placement = AnimalEnclosure.objects.create(
            animal=self.animal,
            enclosure=self.enclosure,
            start_date=self.start
        )

        self.diet_type = DietType.objects.create(
            name="Standard"
        )

        self.diet = Diet.objects.create(
            name="Tiger ration",
            diet_type=self.diet_type,
            contents="Meat"
        )

        self.owner = Zoo.objects.create(
            name="Moscow Zoo",
            location="Moscow"
        )

        self.renter = Zoo.objects.create(
            name="Saint Petersburg Zoo",
            location="Saint Petersburg"
        )

        AnimalLease.objects.create(
            animal=self.animal,
            owner_zoo=self.owner,
            renter_zoo=self.renter,
            start_date=self.start,
            end_date=self.end,
            cost=150000
        )

    # 1. Проверка доступа без авторизации

    def test_unauthorized_access(self):
        self.client.force_authenticate(user=None)

        response = self.client.get("/api/animals/")

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    # 2. Получение списка животных

    def test_animals_list(self):
        response = self.client.get("/api/animals/")

        self.assertEqual(response.status_code, 200)

    # 3. Получение карточки животного

    def test_animal_details(self):
        response = self.client.get(
            f"/api/animals/{self.animal.id}/"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["name"], "Amur")

    # 4. Добавление животного

    def test_create_animal(self):
        response = self.client.post(
            "/api/animals/",
            {
                "name": "Taiga",
                "birth_date": "2022-05-10",
                "gender": "female",
                "species": self.species.id,
                "department": self.department.id,
                "habitat": self.habitat.id
            },
            format="json"
        )

        self.assertEqual(response.status_code, 201)
        self.assertTrue(
            Animal.objects.filter(name="Taiga").exists()
        )

    # 5. Редактирование животного

    def test_update_animal(self):
        response = self.client.patch(
            f"/api/animals/{self.animal.id}/",
            {"name": "Amur updated"},
            format="json"
        )

        self.assertEqual(response.status_code, 200)

        self.animal.refresh_from_db()

        self.assertEqual(
            self.animal.name,
            "Amur updated"
        )

    # 6. Количество животных по отделам

    def test_department_counts(self):
        response = self.client.get(
            "/api/reports/department-counts/"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data[0]["animal_count"], 1
        )

    # 7. Животные в общих вольерах

    def test_communal_animals(self):
        response = self.client.get(
            "/api/reports/communal-animals/"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(
            response.data[0]["id"],
            self.animal.id
        )

    # 8. Животные в одном здании

    def test_same_building(self):
        other = Animal.objects.create(
            name="Taiga",
            birth_date="2022-05-10",
            gender="female",
            species=self.species,
            department=self.department,
            habitat=self.habitat
        )

        AnimalEnclosure.objects.create(
            animal=other,
            enclosure=self.enclosure,
            start_date=self.start
        )

        response = self.client.get(
            f"/api/reports/same-building/{self.animal.id}/"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["id"], other.id)

    # 9. Свободные вольеры

    def test_empty_enclosures(self):
        response = self.client.get(
            "/api/reports/empty-enclosures/"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)

        self.assertEqual(
            response.data[0]["id"],
            self.free_enclosure.id
        )

    # 10. Входящая аренда

    def test_incoming_leases(self):
        response = self.client.get(
            "/api/reports/leasing-zoos/",
            {"renter_zoo": self.renter.id}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(
            response.data[0]["animal_count"], 1
        )

    # 11. Исходящая аренда

    def test_outgoing_leases(self):
        response = self.client.get(
            f"/api/reports/outgoing-leases/{self.owner.id}/"
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.data["total"]["animal_count"], 1
        )

        self.assertEqual(
            response.data["total"]["total_cost"],
            "150000.00"
        )

    # 12. Успешное переселение

    def test_transfer_animal(self):
        response = self.client.post(
            "/api/animal-enclosures/transfer/",
            {
                "animal": self.animal.id,
                "enclosure": self.free_enclosure.id,
                "transfer_date": self.today.isoformat()
            },
            format="json"
        )

        self.assertEqual(response.status_code, 201)

        self.placement.refresh_from_db()

        self.assertEqual(
            self.placement.end_date,
            self.today
        )

        self.assertTrue(
            AnimalEnclosure.objects.filter(
                animal=self.animal,
                enclosure=self.free_enclosure,
                start_date=self.today,
                end_date__isnull=True
            ).exists()
        )

    # 13. Запрет переселения в текущий вольер

    def test_transfer_same_enclosure(self):
        response = self.client.post(
            "/api/animal-enclosures/transfer/",
            {
                "animal": self.animal.id,
                "enclosure": self.enclosure.id,
                "transfer_date": self.today.isoformat()
            },
            format="json"
        )

        self.assertEqual(response.status_code, 400)

        self.placement.refresh_from_db()

        self.assertIsNone(self.placement.end_date)

    # 14. Запрет переселения в занятый вольер

    def test_transfer_occupied_enclosure(self):
        other = Animal.objects.create(
            name="Taiga",
            birth_date="2022-05-10",
            gender="female",
            species=self.species,
            department=self.department,
            habitat=self.habitat
        )

        AnimalEnclosure.objects.create(
            animal=other,
            enclosure=self.free_enclosure,
            start_date=self.start
        )

        response = self.client.post(
            "/api/animal-enclosures/transfer/",
            {
                "animal": self.animal.id,
                "enclosure": self.free_enclosure.id,
                "transfer_date": self.today.isoformat()
            },
            format="json"
        )

        self.assertEqual(response.status_code, 400)

        self.placement.refresh_from_db()

        self.assertIsNone(self.placement.end_date)

        self.assertEqual(
            AnimalEnclosure.objects.filter(
                animal=self.animal
            ).count(),
            1
        )

    # 15. Проверка некорректных дат кормления

    def test_invalid_diet_dates(self):
        response = self.client.post(
            "/api/animal-diets/",
            {
                "animal": self.animal.id,
                "diet": self.diet.id,
                "start_date": self.today.isoformat(),
                "end_date": self.start.isoformat()
            },
            format="json"
        )

        self.assertEqual(response.status_code, 400)