from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import F, Q


class Habitat(models.Model):
    name = models.CharField(max_length=120)
    continent = models.CharField(max_length=50)
    country = models.CharField(max_length=80)
    description = models.TextField()

    class Meta:
        db_table = "habitat"

    def __str__(self):
        return self.name


class Department(models.Model):
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        db_table = "department"

    def __str__(self):
        return self.name


class Animal(models.Model):
    class Sex(models.TextChoices):
        MALE = "male", "Самец"
        FEMALE = "female", "Самка"

    class Kind(models.TextChoices):
        MAMMAL = "mammal", "Млекопитающее"
        BIRD = "bird", "Птица"
        REPTILE = "reptile", "Рептилия"
        OTHER = "other", "Другое"

    class Ownership(models.TextChoices):
        OWNED = "owned", "Собственность"
        LEASED = "leased", "Входящая аренда"

    habitat = models.ForeignKey(Habitat, on_delete=models.PROTECT, related_name="animals")
    department = models.ForeignKey(Department, on_delete=models.PROTECT, related_name="animals")
    number = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=100)
    birth_date = models.DateField()
    sex = models.CharField(max_length=10, choices=Sex.choices)
    kind = models.CharField(max_length=15, choices=Kind.choices)
    group_name = models.CharField(max_length=80)
    ownership = models.CharField(max_length=15, choices=Ownership.choices)
    employees = models.ManyToManyField("Employee", through="AnimalEmployee", related_name="animals")

    class Meta:
        db_table = "animal"

    def __str__(self):
        return f"{self.name} ({self.number})"


class Building(models.Model):
    class Season(models.TextChoices):
        SUMMER = "summer", "Летнее"
        WINTER = "winter", "Зимнее"

    department = models.ForeignKey(Department, on_delete=models.PROTECT, related_name="buildings")
    name = models.CharField(max_length=120)
    season = models.CharField(max_length=10, choices=Season.choices)

    class Meta:
        db_table = "building"

    def __str__(self):
        return self.name


class Enclosure(models.Model):
    building = models.ForeignKey(Building, on_delete=models.PROTECT, related_name="enclosures", null=True, blank=True)
    department = models.ForeignKey(Department, on_delete=models.PROTECT, related_name="enclosures")
    number = models.CharField(max_length=20)
    shared = models.BooleanField(default=False)
    isolated = models.BooleanField(default=False)
    pool = models.BooleanField(default=False)
    indoor_room = models.BooleanField(default=False)
    equipment = models.TextField(blank=True, default="")

    class Meta:
        db_table = "enclosure"
        constraints = [
            models.UniqueConstraint(fields=["department", "number"], name="enclosure_department_number"),
        ]

    def __str__(self):
        return self.number


class Placement(models.Model):
    enclosure = models.ForeignKey(Enclosure, on_delete=models.PROTECT, related_name="placements")
    animal = models.ForeignKey(Animal, on_delete=models.CASCADE, related_name="placements")
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)

    class Meta:
        db_table = "placement"
        constraints = [
            models.CheckConstraint(condition=Q(end_date__gte=F("start_date")), name="placement_date_order"),
        ]


class DietType(models.Model):
    name = models.CharField(max_length=80, unique=True)

    class Meta:
        db_table = "diet_type"

    def __str__(self):
        return self.name


class Diet(models.Model):
    type = models.ForeignKey(DietType, on_delete=models.PROTECT, related_name="diets")
    number = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=100)
    contents = models.TextField()

    class Meta:
        db_table = "diet"

    def __str__(self):
        return self.name


class DietAssignment(models.Model):
    diet = models.ForeignKey(Diet, on_delete=models.PROTECT, related_name="assignments")
    animal = models.ForeignKey(Animal, on_delete=models.CASCADE, related_name="diet_assignments")
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)

    class Meta:
        db_table = "diet_assignment"
        constraints = [
            models.CheckConstraint(condition=Q(end_date__gte=F("start_date")), name="diet_assignment_date_order"),
        ]


class WinteringSite(models.Model):
    code = models.CharField(max_length=20, unique=True)
    country = models.CharField(max_length=80)

    class Meta:
        db_table = "wintering_site"

    def __str__(self):
        return f"{self.country} ({self.code})"


class BirdMigration(models.Model):
    site = models.ForeignKey(WinteringSite, on_delete=models.PROTECT, related_name="migrations")
    animal = models.ForeignKey(Animal, on_delete=models.CASCADE, related_name="migrations")
    departure_date = models.DateField()
    arrival_date = models.DateField()

    class Meta:
        db_table = "bird_migration"
        constraints = [
            models.CheckConstraint(condition=Q(arrival_date__gte=F("departure_date")), name="bird_migration_date_order"),
        ]


class ReptileProfile(models.Model):
    animal = models.OneToOneField(Animal, on_delete=models.CASCADE, related_name="reptile_profile")
    normal_temperature = models.DecimalField(max_digits=4, decimal_places=1)
    hibernation_start = models.DateField(null=True, blank=True)
    hibernation_end = models.DateField(null=True, blank=True)

    class Meta:
        db_table = "reptile_profile"
        constraints = [
            models.CheckConstraint(
                condition=(Q(hibernation_start__isnull=True, hibernation_end__isnull=True)
                           | Q(hibernation_start__isnull=False, hibernation_end__isnull=False,
                               hibernation_end__gte=F("hibernation_start"))),
                name="reptile_hibernation_dates",
            ),
        ]


class Employee(models.Model):
    class Role(models.TextChoices):
        KEEPER = "keeper", "Смотритель"
        VETERINARIAN = "veterinarian", "Ветеринар"

    personnel_number = models.CharField(max_length=20, unique=True)
    full_name = models.CharField(max_length=160)
    birth_date = models.DateField()
    role = models.CharField(max_length=20, choices=Role.choices)
    phone = models.CharField(max_length=32)
    email = models.EmailField(max_length=254, null=True, blank=True)

    class Meta:
        db_table = "employee"

    def __str__(self):
        return self.full_name


class AnimalEmployee(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name="assignments")
    animal = models.ForeignKey(Animal, on_delete=models.CASCADE, related_name="staff_assignments")

    class Meta:
        db_table = "animal_employee"
        constraints = [
            models.UniqueConstraint(fields=["animal", "employee"], name="animal_employee_pair"),
        ]


class Zoo(models.Model):
    name = models.CharField(max_length=140)
    city = models.CharField(max_length=100)

    class Meta:
        db_table = "zoo"

    def __str__(self):
        return self.name


class Lease(models.Model):
    class Direction(models.TextChoices):
        INCOMING = "incoming", "Взято в аренду"
        OUTGOING = "outgoing", "Передано в аренду"

    zoo = models.ForeignKey(Zoo, on_delete=models.PROTECT, related_name="leases")
    animal = models.ForeignKey(Animal, on_delete=models.CASCADE, related_name="leases")
    direction = models.CharField(max_length=10, choices=Direction.choices)
    start_date = models.DateField()
    end_date = models.DateField()
    total_cost = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])

    class Meta:
        db_table = "lease"
        constraints = [
            models.CheckConstraint(condition=Q(end_date__gte=F("start_date")), name="lease_date_order"),
            models.CheckConstraint(condition=Q(total_cost__gte=0), name="lease_nonnegative_cost"),
        ]


class Purchase(models.Model):
    animal = models.OneToOneField(Animal, on_delete=models.CASCADE, related_name="purchase")
    received_on = models.DateField()
    seller = models.CharField(max_length=160)

    class Meta:
        db_table = "purchase"
