import random
import secrets
from datetime import timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from farm.models import (
    Breed,
    BreedSeasonDiet,
    Cage,
    Chicken,
    ChickenCageAssignment,
    ChickenWeightRecord,
    Diet,
    EggProductionRecord,
    Employee,
    EmployeeCageAssignment,
    EmploymentContract,
    FarmUser,
    Season,
    Workshop,
)

BREEDS = [
    ("Леггорн", 26, Decimal("1800")),
    ("Род-Айленд", 21, Decimal("2600")),
    ("Плимутрок", 18, Decimal("3100")),
]
DIETS = [
    ("Д-1", "Зерновая смесь, мел, зелень", Decimal("11.50")),
    ("Д-2", "Комбикорм ПК-1, ракушечник", Decimal("14.20")),
    ("Д-3", "Комбикорм ПК-2, витаминный премикс", Decimal("16.80")),
    ("Д-4", "Зерно, сенная мука, рыбная мука", Decimal("13.10")),
]
EMPLOYEES = [
    ("Иванова Мария Петровна", "worker_ivanova"),
    ("Петров Алексей Сергеевич", "worker_petrov"),
    ("Сидорова Анна Викторовна", "worker_sidorova"),
    ("Кузнецов Дмитрий Олегович", None),
]


class Command(BaseCommand):
    help = "Заполняет пустую базу демонстрационными данными птицефабрики (для ЛР4)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--password",
            help="Пароль демо-пользователей. Если не указан, будет сгенерирован и выведен.",
        )
        parser.add_argument("--days", type=int, default=100, help="Сколько дней истории создать.")

    @transaction.atomic
    def handle(self, *args, password=None, days=100, **options):
        if Breed.objects.exists() or Workshop.objects.exists():
            raise CommandError("В базе уже есть данные. Команда работает только с пустой базой.")
        password = password or secrets.token_urlsafe(9)
        rng = random.Random(7)
        today = timezone.localdate()
        start = today - timedelta(days=days)

        breeds = [
            Breed.objects.create(name=name, average_eggs_per_month=eggs, average_weight_grams=weight)
            for name, eggs, weight in BREEDS
        ]
        diets = [
            Diet.objects.create(diet_number=number, content=content, daily_cost_per_chicken=cost)
            for number, content, cost in DIETS
        ]
        for index, breed in enumerate(breeds):
            for offset, season in enumerate(Season.values):
                BreedSeasonDiet.objects.create(breed=breed, season=season, diet=diets[(index + offset) % len(diets)])

        workshops = [
            Workshop.objects.create(workshop_number=1, name="Северный", capacity_cages=6),
            Workshop.objects.create(workshop_number=2, name="Южный", capacity_cages=6),
        ]
        cages = [
            Cage.objects.create(workshop=workshop, row_number=row, cage_number=number, capacity_chickens=5)
            for workshop in workshops
            for row in (1, 2)
            for number in (1, 2)
        ]

        FarmUser.objects.create_user(
            username="director", email="director@example.test", password=password, role=FarmUser.ROLE_DIRECTOR
        )
        employees = []
        for index, (full_name, username) in enumerate(EMPLOYEES):
            user = None
            if username:
                user = FarmUser.objects.create_user(
                    username=username, email=f"{username}@example.test", password=password
                )
            employee = Employee.objects.create(
                user=user,
                full_name=full_name,
                passport_series=f"40{index}1",
                passport_number=f"55{index}000",
                passport_issued_by="ГУ МВД по г. Санкт-Петербургу",
                passport_issued_at=start - timedelta(days=3000 + index * 200),
            )
            EmploymentContract.objects.create(
                employee=employee,
                contract_number=f"ТД-2026-{index + 1:03d}",
                signed_at=start - timedelta(days=5),
                started_at=start,
                salary=Decimal(52000 + index * 4000),
            )
            employees.append(employee)

        # Каждую клетку обслуживает работник; у первых двух работников по две клетки, у остальных по одной.
        for index, cage in enumerate(cages):
            employee = employees[[0, 0, 1, 1, 2, 2, 3, 3][index]]
            EmployeeCageAssignment.objects.create(employee=employee, cage=cage, assigned_from=start)
        # Вторая работница помогает в первой клетке последний месяц — яйца делятся между двумя.
        EmployeeCageAssignment.objects.create(employee=employees[2], cage=cages[0], assigned_from=today - timedelta(days=30))

        chickens = []
        weights = []
        eggs = []
        for index in range(30):
            cage = cages[index % len(cages)]
            breed = breeds[(index // 2) % len(breeds)]
            birth = start - timedelta(days=rng.randint(200, 900))
            chicken = Chicken.objects.create(breed=breed, birth_date=birth, arrived_at=start)
            ChickenCageAssignment.objects.create(chicken=chicken, cage=cage, valid_from=start)
            chickens.append(chicken)
            weight = float(breed.average_weight_grams) * rng.uniform(0.85, 1.05)
            for week in range(0, days + 1, 14):
                weight += rng.uniform(-40, 60)
                weights.append(
                    ChickenWeightRecord(
                        chicken=chicken, measured_at=start + timedelta(days=week), weight_grams=Decimal(round(weight))
                    )
                )
            chance = breed.average_eggs_per_month / 30
            for day in range(days):
                if rng.random() < chance:
                    eggs.append(
                        EggProductionRecord(chicken=chicken, production_date=start + timedelta(days=day), eggs_count=1)
                    )
        ChickenWeightRecord.objects.bulk_create(weights)
        EggProductionRecord.objects.bulk_create(eggs)

        # Одна курица выбыла: закрываем её назначение датой выбытия.
        removed = chickens[-1]
        removed_at = today - timedelta(days=10)
        removed.removed_at = removed_at
        removed.removal_reason = "sold"
        removed.save(update_fields=("removed_at", "removal_reason"))
        removed.cage_assignments.update(valid_to=removed_at)
        EggProductionRecord.objects.filter(chicken=removed, production_date__gt=removed_at).delete()
        ChickenWeightRecord.objects.filter(chicken=removed, measured_at__gt=removed_at).delete()

        self.stdout.write(self.style.SUCCESS(
            f"Создано: {len(breeds)} породы, {len(workshops)} цеха, {len(cages)} клеток, "
            f"{len(chickens)} кур, {len(employees)} работника, {len(eggs)} записей о яйцах."
        ))
        self.stdout.write("Пользователи: director (директор), worker_ivanova, worker_petrov, worker_sidorova.")
        self.stdout.write(f"Пароль для всех: {password}")
