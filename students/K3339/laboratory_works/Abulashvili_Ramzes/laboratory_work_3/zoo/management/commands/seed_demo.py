from datetime import date
from decimal import Decimal

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from zoo.models import (
    Animal, AnimalEmployee, BirdMigration, Building, Department, Diet, DietAssignment,
    DietType, Employee, Enclosure, Habitat, Lease, Placement, Purchase, ReptileProfile,
    WinteringSite, Zoo,
)


class Command(BaseCommand):
    help = "Добавляет учебные данные для демонстрации API зоопарка."

    @transaction.atomic
    def handle(self, *args, **options):
        if Department.objects.exists():
            raise CommandError("Для демонстрационных данных нужна база без отделов.")

        predators = Department.objects.create(name="Хищники")
        birds = Department.objects.create(name="Птицы")
        reptiles = Department.objects.create(name="Рептилии")
        Department.objects.create(name="Грызуны")
        taiga = Habitat.objects.create(name="Тайга", continent="Евразия", country="Россия",
                                      description="Хвойные леса северных широт.")
        wetlands = Habitat.objects.create(name="Речные поймы", continent="Евразия", country="Россия",
                                          description="Влажные луга и мелководья.")
        desert = Habitat.objects.create(name="Полупустыня", continent="Евразия", country="Казахстан",
                                        description="Сухие равнины с редкой растительностью.")
        winter_house = Building.objects.create(department=predators, name="Павильон хищников", season="winter")
        bird_house = Building.objects.create(department=birds, name="Летний птичник", season="summer")
        terrarium = Building.objects.create(department=reptiles, name="Террариум", season="winter")
        shared = Enclosure.objects.create(number="Х-01", department=predators, building=winter_house,
                                          shared=True, indoor_room=True)
        quiet = Enclosure.objects.create(number="Х-02", department=predators, building=winter_house, isolated=True)
        Enclosure.objects.create(number="Х-03", department=predators, building=winter_house)
        aviary = Enclosure.objects.create(number="П-01", department=birds, building=bird_house, shared=True,
                                          pool=True, equipment="Насесты и кормушки")
        reptile_room = Enclosure.objects.create(number="Р-01", department=reptiles, building=terrarium,
                                                equipment="Лампа обогрева")
        Enclosure.objects.create(number="П-02", department=birds)

        def animal(number, name, born, sex, kind, habitat, department, ownership="owned"):
            return Animal.objects.create(number=number, name=name, birth_date=born, sex=sex,
                                         kind=kind, habitat=habitat, department=department,
                                         group_name=department.name, ownership=ownership)

        fog = animal("A-001", "Туман", date(2019, 4, 17), "male", "mammal", taiga, predators)
        lynx = animal("A-002", "Искра", date(2020, 5, 9), "female", "mammal", taiga, predators)
        fox = animal("A-003", "Рыжик", date(2021, 5, 25), "male", "mammal", taiga, predators, "leased")
        crane = animal("A-004", "Рассвет", date(2021, 6, 10), "male", "bird", wetlands, birds)
        heron = animal("A-005", "Серебро", date(2022, 4, 12), "female", "bird", wetlands, birds, "leased")
        tortoise = animal("A-006", "Мята", date(2018, 8, 21), "female", "reptile", desert, reptiles)
        owl = animal("A-007", "Полночь", date(2020, 3, 2), "female", "bird", taiga, birds)
        stag = animal("A-008", "Ветер", date(2019, 6, 9), "male", "mammal", taiga, predators)

        Placement.objects.create(animal=fog, enclosure=quiet, start_date=date(2026, 1, 1), end_date=date(2026, 3, 31))
        for occupant, enclosure in [(fog, shared), (lynx, shared), (fox, quiet), (crane, aviary),
                                    (heron, aviary), (tortoise, reptile_room)]:
            Placement.objects.create(animal=occupant, enclosure=enclosure, start_date=date(2026, 4, 1))

        regular = DietType.objects.create(name="Обычный")
        special = DietType.objects.create(name="Диетический")
        meat = Diet.objects.create(type=regular, number="К-01", name="Для хищников", contents="Мясо, вода.")
        birds_diet = Diet.objects.create(type=regular, number="К-02", name="Для птиц", contents="Рыба, зерно, вода.")
        greens = Diet.objects.create(type=special, number="К-03", name="Растительный", contents="Зелень, овощи.")
        DietAssignment.objects.create(animal=tortoise, diet=greens, start_date=date(2025, 1, 1),
                                      end_date=date(2026, 3, 31))
        for occupant, diet in [(fog, meat), (lynx, meat), (fox, meat), (crane, birds_diet),
                               (heron, birds_diet), (owl, birds_diet), (tortoise, greens), (stag, greens)]:
            DietAssignment.objects.create(animal=occupant, diet=diet, start_date=date(2026, 4, 1))

        wintering = WinteringSite.objects.create(code="IN-01", country="Индия")
        BirdMigration.objects.create(animal=crane, site=wintering, departure_date=date(2025, 11, 10),
                                     arrival_date=date(2026, 4, 1))
        ReptileProfile.objects.create(animal=tortoise, normal_temperature=Decimal("28.5"),
                                      hibernation_start=date(2025, 12, 1), hibernation_end=date(2026, 2, 28))
        staff = [
            Employee.objects.create(personnel_number="З-01", full_name="Лев Соколов", birth_date=date(1993, 6, 17),
                                    role="keeper", phone="+7 000 000-00-01"),
            Employee.objects.create(personnel_number="З-02", full_name="Анна Миронова", birth_date=date(1997, 1, 26),
                                    role="keeper", phone="+7 000 000-00-02", email="anna@example.com"),
            Employee.objects.create(personnel_number="З-03", full_name="Егор Власов", birth_date=date(1991, 8, 3),
                                    role="veterinarian", phone="+7 000 000-00-03", email="egor@example.com"),
            Employee.objects.create(personnel_number="З-04", full_name="Ирина Орлова", birth_date=date(1995, 10, 7),
                                    role="veterinarian", phone="+7 000 000-00-04"),
        ]
        for occupant in (fog, lynx, fox, crane, heron, tortoise, owl, stag):
            assigned = staff if occupant in (fog, fox, tortoise, stag) else staff[:3]
            AnimalEmployee.objects.bulk_create([AnimalEmployee(animal=occupant, employee=member) for member in assigned])

        north = Zoo.objects.create(name="Северный зоопарк", city="Вологда")
        river = Zoo.objects.create(name="Речной зоопарк", city="Тверь")
        for occupant, partner, direction, cost in [
            (fox, north, "incoming", "45000.00"), (heron, north, "incoming", "35000.00"),
            (owl, north, "outgoing", "30000.00"), (stag, river, "outgoing", "60000.00"),
        ]:
            Lease.objects.create(animal=occupant, zoo=partner, direction=direction, total_cost=Decimal(cost),
                                 start_date=date(2026, 4, 1), end_date=date(2028, 3, 31))
        Purchase.objects.create(animal=fog, received_on=date(2021, 4, 25), seller="Питомник «Лесной»")
        self.stdout.write("Учебные данные добавлены.")
