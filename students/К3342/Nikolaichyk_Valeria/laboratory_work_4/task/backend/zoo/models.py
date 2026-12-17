from django.db import models


class Species(models.Model):
    name = models.CharField(max_length=120)
    category = models.CharField(max_length=80)

    def __str__(self):
        return self.name


class HabitatZone(models.Model):
    name = models.CharField(max_length=120)
    continent = models.CharField(max_length=80)
    country = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


class Department(models.Model):
    name = models.CharField(max_length=120, unique=True)

    def __str__(self):
        return self.name


class Animal(models.Model):
    name = models.CharField(max_length=120)
    birth_date = models.DateField()
    gender = models.CharField(max_length=20)

    species = models.ForeignKey(
        Species, on_delete=models.PROTECT, related_name="animals"
    )
    habitat = models.ForeignKey(
        HabitatZone, on_delete=models.PROTECT, related_name="animals"
    )
    department = models.ForeignKey(
        Department, on_delete=models.PROTECT, related_name="animals"
    )
    keepers = models.ManyToManyField(
        "Employee",
        through="AnimalKeeper",
        related_name="animals_as_keeper",
        blank=True,
    )
    veterinarians = models.ManyToManyField(
        "Employee",
        through="VeterinarianAssignment",
        related_name="animals_as_veterinarian",
        blank=True,
    )

    def __str__(self):
        return self.name


class Building(models.Model):
    name = models.CharField(max_length=120)
    department = models.ForeignKey(
        Department, on_delete=models.PROTECT, related_name="buildings"
    )

    def __str__(self):
        return self.name


class Enclosure(models.Model):
    name = models.CharField(max_length=120)
    building = models.ForeignKey(
        Building, on_delete=models.PROTECT, related_name="enclosures"
    )
    is_communal = models.BooleanField(default=False)
    is_isolated = models.BooleanField(default=False)
    additional_parameters = models.JSONField(default=dict, blank=True)

    def __str__(self):
        return self.name


class AnimalEnclosure(models.Model):
    animal = models.ForeignKey(
        Animal, on_delete=models.CASCADE, related_name="placements"
    )
    enclosure = models.ForeignKey(
        Enclosure, on_delete=models.PROTECT, related_name="placements"
    )
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                check=(
                    models.Q(end_date__isnull=True)
                    | models.Q(end_date__gt=models.F("start_date"))
                ),
                name="placement_end_after_start",
            ),
        ]
class Bird(models.Model):
    animal = models.OneToOneField(
        Animal, on_delete=models.CASCADE, primary_key=True, related_name="bird"
    )
    wintering_code = models.CharField(max_length=30, blank=True)
    wintering_country = models.CharField(max_length=100, blank=True)
    departure_date = models.DateField(null=True, blank=True)
    arrival_date = models.DateField(null=True, blank=True)


class Reptile(models.Model):
    animal = models.OneToOneField(
        Animal, on_delete=models.CASCADE, primary_key=True, related_name="reptile"
    )
    normal_temperature = models.DecimalField(max_digits=5, decimal_places=2)
    hibernation_start = models.DateField(null=True, blank=True)
    hibernation_end = models.DateField(null=True, blank=True)


class DietType(models.Model):
    name = models.CharField(max_length=80, unique=True)

    def __str__(self):
        return self.name


class Diet(models.Model):
    name = models.CharField(max_length=120)
    diet_type = models.ForeignKey(
        DietType, on_delete=models.PROTECT, related_name="diets"
    )
    contents = models.TextField()

    def __str__(self):
        return self.name


class AnimalDiet(models.Model):
    animal = models.ForeignKey(
        Animal, on_delete=models.CASCADE, related_name="diet_history"
    )
    diet = models.ForeignKey(
        Diet, on_delete=models.PROTECT, related_name="assignments"
    )
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                check=(models.Q(end_date__isnull=True) | models.Q(end_date__gt=models.F("start_date"))), name="diet_end_after_start",),
        ]


class Employee(models.Model):
    personnel_number = models.CharField(max_length=30, unique=True)
    full_name = models.CharField(max_length=200)
    birth_date = models.DateField()
    phone = models.CharField(max_length=30)
    email = models.EmailField(blank=True)

    def __str__(self):
        return f"{self.personnel_number} — {self.full_name}"


class AnimalKeeper(models.Model):
    animal = models.ForeignKey(
        Animal,
        on_delete=models.CASCADE,
        related_name="keeper_assignments",
    )
    employee = models.ForeignKey(
        Employee,
        on_delete=models.PROTECT,
        related_name="keeper_assignments",
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["animal", "employee"],
                name="unique_animal_keeper",
            ),
        ]


class VeterinarianAssignment(models.Model):
    animal = models.ForeignKey(
        Animal,
        on_delete=models.CASCADE,
        related_name="veterinarian_assignments",
    )
    employee = models.ForeignKey(
        Employee,
        on_delete=models.PROTECT,
        related_name="veterinarian_assignments",
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["animal", "employee"],
                name="unique_animal_veterinarian",
            ),
        ]

class Zoo(models.Model):
    name = models.CharField(max_length=150)
    location = models.CharField(max_length=200)

    def __str__(self):
        return self.name


class Organization(models.Model):
    name = models.CharField(max_length=150)

    def __str__(self):
        return self.name


class AnimalPurchase(models.Model):
    animal = models.ForeignKey(
        Animal, on_delete=models.PROTECT, related_name="purchases"
    )
    seller = models.ForeignKey(
        Organization, on_delete=models.PROTECT, related_name="sales"
    )
    acquisition_date = models.DateField()


class AnimalLease(models.Model):
    animal = models.ForeignKey(
        Animal, on_delete=models.PROTECT, related_name="leases"
    )
    owner_zoo = models.ForeignKey(
        Zoo, on_delete=models.PROTECT, related_name="outgoing_leases"
    )
    renter_zoo = models.ForeignKey(
        Zoo, on_delete=models.PROTECT, related_name="incoming_leases"
    )
    start_date = models.DateField()
    end_date = models.DateField()
    cost = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        constraints = [
            models.CheckConstraint(
                check=models.Q(end_date__gt=models.F("start_date")),
                name="lease_end_after_start",
            ),
            models.CheckConstraint(
                check=models.Q(cost__gte=0),
                name="lease_cost_nonnegative",
            ),
            models.CheckConstraint(
                check=~models.Q(owner_zoo=models.F("renter_zoo")),
                name="lease_zoos_differ",
            ),
        ]