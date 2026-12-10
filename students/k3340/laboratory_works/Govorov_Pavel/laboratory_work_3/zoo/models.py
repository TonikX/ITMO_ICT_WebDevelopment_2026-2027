from django.db import models
from django.db.models import Value

PROTECT = models.PROTECT
CASCADE = models.CASCADE


class Department(models.Model):
    name = models.TextField(unique=True)

    class Meta:
        db_table = '"zoo"."departments"'


class Building(models.Model):
    department = models.ForeignKey(Department, PROTECT, related_name="buildings")
    name = models.TextField()
    season = models.CharField(max_length=6, choices=[("summer", "Летнее"), ("winter", "Зимнее")])

    class Meta:
        db_table = '"zoo"."buildings"'
        unique_together = (("department", "name"),)


class Cage(models.Model):
    department = models.ForeignKey(Department, PROTECT, related_name="cages")
    building = models.ForeignKey(Building, PROTECT, related_name="cages", null=True, blank=True)
    code = models.TextField()
    shared = models.BooleanField(default=False)
    isolated = models.BooleanField(default=False)
    has_pool = models.BooleanField(default=False)
    has_room = models.BooleanField(default=False)
    equipment = models.TextField(null=True, blank=True)

    class Meta:
        db_table = '"zoo"."cages"'
        unique_together = (("department", "code"),)


class Habitat(models.Model):
    name = models.TextField()
    continent = models.TextField()
    country = models.TextField()
    description = models.TextField()

    class Meta:
        db_table = '"zoo"."habitats"'
        unique_together = (("name", "continent", "country"),)


class Seller(models.Model):
    name = models.TextField()

    class Meta:
        db_table = '"zoo"."sellers"'


class WinterPlace(models.Model):
    code = models.CharField(primary_key=True, max_length=50)
    country = models.TextField()

    class Meta:
        db_table = '"zoo"."winter_places"'


class DietType(models.Model):
    name = models.TextField(unique=True)

    class Meta:
        db_table = '"zoo"."diet_types"'


class Diet(models.Model):
    type = models.ForeignKey(DietType, PROTECT, related_name="diets")
    name = models.TextField()
    version = models.PositiveIntegerField(default=1)
    food = models.TextField()

    class Meta:
        db_table = '"zoo"."diets"'
        unique_together = (("type", "name", "version"),)


class Staff(models.Model):
    class Job(models.TextChoices):
        KEEPER = "keeper", "Смотритель"
        VET = "vet", "Ветеринар"

    staff_no = models.PositiveIntegerField(primary_key=True)
    last_name = models.TextField()
    first_name = models.TextField()
    middle_name = models.TextField(null=True, blank=True)
    birth_date = models.DateField()
    job = models.CharField(max_length=6, choices=Job.choices)
    phone = models.TextField()
    email = models.EmailField(null=True, blank=True)

    class Meta:
        db_table = '"zoo"."staff"'


class Zoo(models.Model):
    name = models.TextField()
    city = models.TextField()

    class Meta:
        db_table = '"zoo"."zoos"'
        unique_together = (("name", "city"),)


class Animal(models.Model):
    class Kind(models.TextChoices):
        MAMMAL = "mammal", "Млекопитающее"
        BIRD = "bird", "Птица"
        REPTILE = "reptile", "Рептилия"
        OTHER = "other", "Другое"

    name = models.TextField()
    birth_date = models.DateField()
    sex = models.CharField(
        max_length=7,
        choices=[("female", "Самка"), ("male", "Самец"), ("unknown", "Неизвестен")],
    )
    kind = models.CharField(max_length=7, choices=Kind.choices)
    habitat = models.ForeignKey(Habitat, PROTECT, related_name="animals")
    department = models.ForeignKey(Department, PROTECT, related_name="animals")
    temp_c = models.DecimalField(max_digits=4, decimal_places=1, null=True, blank=True)
    arrival_date = models.DateField()
    owned_since = models.DateField(null=True, blank=True)
    seller = models.ForeignKey(Seller, PROTECT, related_name="animals", null=True, blank=True)
    staff = models.ManyToManyField(Staff, through="AnimalStaff", related_name="animals")

    class Meta:
        db_table = '"zoo"."animals"'


class CageStay(models.Model):
    pk = models.CompositePrimaryKey("animal_id", "start_date")
    animal = models.ForeignKey(Animal, CASCADE, related_name="cage_stays")
    cage = models.ForeignKey(Cage, PROTECT, related_name="stays")
    department = models.ForeignKey(Department, PROTECT, related_name="cage_stays")
    shared = models.BooleanField()
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)

    class Meta:
        db_table = '"zoo"."cage_stays"'
        ordering = ("start_date",)


class AnimalDiet(models.Model):
    pk = models.CompositePrimaryKey("animal_id", "start_date")
    animal = models.ForeignKey(Animal, CASCADE, related_name="diet_history")
    diet = models.ForeignKey(Diet, PROTECT, related_name="assignments")
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)

    class Meta:
        db_table = '"zoo"."animal_diets"'
        ordering = ("start_date",)


class AnimalStaff(models.Model):
    pk = models.CompositePrimaryKey("animal_id", "staff_id")
    animal = models.ForeignKey(Animal, CASCADE)
    staff = models.ForeignKey(Staff, PROTECT, db_column="staff_no")
    job = models.CharField(max_length=6, choices=Staff.Job.choices)

    class Meta:
        db_table = '"zoo"."animal_staff"'


class WinterTrip(models.Model):
    pk = models.CompositePrimaryKey("animal_id", "leave_date")
    animal = models.ForeignKey(Animal, CASCADE, related_name="winter_trips")
    place = models.ForeignKey(WinterPlace, PROTECT, db_column="place_code", related_name="trips")
    leave_date = models.DateField()
    return_date = models.DateField(null=True, blank=True)
    kind = models.GeneratedField(
        expression=Value("bird"), output_field=models.TextField(), db_persist=True
    )

    class Meta:
        db_table = '"zoo"."winter_trips"'
        ordering = ("leave_date",)


class Hibernation(models.Model):
    pk = models.CompositePrimaryKey("animal_id", "start_date")
    animal = models.ForeignKey(Animal, CASCADE, related_name="hibernations")
    start_date = models.DateField()
    end_date = models.DateField()
    kind = models.GeneratedField(
        expression=Value("reptile"), output_field=models.TextField(), db_persist=True
    )

    class Meta:
        db_table = '"zoo"."hibernations"'
        ordering = ("start_date",)


class Rental(models.Model):
    class Direction(models.TextChoices):
        INCOMING = "incoming", "Входящая"
        OUTGOING = "outgoing", "Исходящая"

    animal = models.ForeignKey(Animal, CASCADE, related_name="rentals")
    zoo = models.ForeignKey(Zoo, PROTECT, related_name="rentals")
    direction = models.CharField(max_length=8, choices=Direction.choices)
    start_date = models.DateField()
    end_date = models.DateField()
    cost = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        db_table = '"zoo"."rentals"'
        ordering = ("start_date",)
