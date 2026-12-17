from django.db import models


class AnimalSpecies(models.Model):
    class AnimalClass(models.TextChoices):
        MAMMAL = 'MAMMAL', 'Mammal'
        BIRD = 'BIRD', 'Bird'
        REPTILE = 'REPTILE', 'Reptile'

    id_species = models.BigAutoField(primary_key=True)

    name_species = models.CharField(
        max_length=150,
        unique=True
    )

    animal_class = models.CharField(
        max_length=10,
        choices=AnimalClass.choices
    )

    descr_species = models.CharField(
        max_length=500,
        null=True,
        blank=True
    )

    normal_temp = models.DecimalField(
        max_digits=4,
        decimal_places=1,
        null=True,
        blank=True
    )

    class Meta:
        db_table = 'animal_species'

    def __str__(self):
        return self.name_species


class HabitatZone(models.Model):
    id_habitat_zone = models.BigAutoField(primary_key=True)

    name_habitat_zone = models.CharField(
        max_length=150
    )

    continent = models.CharField(
        max_length=100
    )

    country_habitat = models.CharField(
        max_length=100
    )

    description_habitat_zone = models.CharField(
        max_length=500,
        null=True,
        blank=True
    )

    class Meta:
        db_table = 'habitat_zone'

    def __str__(self):
        return self.name_habitat_zone


class Animal(models.Model):
    class Gender(models.TextChoices):
        MALE = 'M', 'Male'
        FEMALE = 'F', 'Female'

    id_animal = models.BigAutoField(primary_key=True)

    name = models.CharField(
        max_length=100
    )

    birth_date = models.DateField()

    gender = models.CharField(
        max_length=20,
        choices=Gender.choices
    )

    care_notes = models.CharField(
        max_length=500,
        null=True,
        blank=True
    )

    habitat_zone = models.ForeignKey(
        HabitatZone,
        on_delete=models.PROTECT,
        db_column='habitat_zone_id',
        related_name='animals'
    )

    species = models.ForeignKey(
        AnimalSpecies,
        on_delete=models.PROTECT,
        db_column='id_species',
        related_name='animals'
    )

    class Meta:
        db_table = 'animal'

    def __str__(self):
        return self.name


class DietType(models.Model):
    id = models.BigAutoField(primary_key=True)

    name_diet_type = models.CharField(
        max_length=100,
        unique=True
    )

    descr_diet_type = models.CharField(
        max_length=500,
        null=True,
        blank=True
    )

    class Meta:
        db_table = 'diet_type'

    def __str__(self):
        return self.name_diet_type


class Diet(models.Model):
    id_diet = models.BigAutoField(primary_key=True)

    num_diet = models.PositiveIntegerField(
        unique=True
    )

    name_diet = models.CharField(
        max_length=150
    )

    diet_type = models.ForeignKey(
        DietType,
        on_delete=models.PROTECT,
        db_column='id_diet_type',
        related_name='diets'
    )

    descr_diet = models.CharField(
        max_length=500,
        null=True,
        blank=True
    )

    class Meta:
        db_table = 'diet'

    def __str__(self):
        return self.name_diet


class AnimalDiet(models.Model):
    animal = models.ForeignKey(
        Animal,
        on_delete=models.CASCADE,
        db_column='id_animal',
        related_name='animal_diets'
    )

    start_diet = models.DateField()

    diet = models.ForeignKey(
        Diet,
        on_delete=models.PROTECT,
        db_column='id_diet',
        related_name='animal_diets'
    )

    end_diet = models.DateField(
        null=True,
        blank=True
    )

    class Meta:
        db_table = 'animal_diet'

        constraints = [
            models.UniqueConstraint(
                fields=['animal', 'start_diet'],
                name='pk_animal_diet'
            ),
            models.CheckConstraint(
                check=models.Q(end_diet__isnull=True) |
                      models.Q(
                          end_diet__gte=models.F('start_diet')
                      ),
                name='check_animal_diet_dates'
            ),
        ]


class Department(models.Model):
    id_dept = models.BigAutoField(primary_key=True)

    name_dept = models.CharField(
        max_length=150,
        unique=True
    )

    descr_dept = models.CharField(
        max_length=500,
        null=True,
        blank=True
    )

    class Meta:
        db_table = 'department'

    def __str__(self):
        return self.name_dept


class Building(models.Model):
    class BuildingType(models.TextChoices):
        SUMMER = 'SUMMER', 'Summer'
        WINTER = 'WINTER', 'Winter'

    id_building = models.BigAutoField(primary_key=True)

    name_building = models.CharField(
        max_length=150
    )

    building_type = models.CharField(
        max_length=20,
        choices=BuildingType.choices
    )

    department = models.ForeignKey(
        Department,
        on_delete=models.PROTECT,
        db_column='id_dept',
        related_name='buildings'
    )

    class Meta:
        db_table = 'building'

    def __str__(self):
        return self.name_building


class Enclosure(models.Model):
    class EnclosureType(models.TextChoices):
        INDIVIDUAL = 'INDIVIDUAL', 'Individual'
        COMMUNAL = 'COMMUNAL', 'Communal'
    
    id_enclosure = models.BigAutoField(primary_key=True)

    num_enclosure = models.CharField(
        max_length=50
    )

    building = models.ForeignKey(
        Building,
        on_delete=models.PROTECT,
        db_column='id_building',
        related_name='enclosures'
    )

    type_enclosure = models.CharField(
        max_length=20,
        choices=EnclosureType.choices,
        default=EnclosureType.INDIVIDUAL
    )

    is_isolated = models.BooleanField()

    class Meta:
        db_table = 'enclosure'

        constraints = [
            models.UniqueConstraint(
                fields=['building', 'num_enclosure'],
                name='uq_enclosure_num_building'
            ),
        ]

    def __str__(self):
        return self.num_enclosure


class Feature(models.Model):
    id_feature = models.BigAutoField(primary_key=True)

    name_feature = models.CharField(
        max_length=100,
        unique=True
    )

    class Meta:
        db_table = 'feature'

    def __str__(self):
        return self.name_feature


class EnclosureFeature(models.Model):
    enclosure = models.ForeignKey(
        Enclosure,
        on_delete=models.CASCADE,
        db_column='id_enclosure',
        related_name='enclosure_features'
    )

    feature = models.ForeignKey(
        Feature,
        on_delete=models.PROTECT,
        db_column='id_feature',
        related_name='enclosure_features'
    )

    class Meta:
        db_table = 'enclosure_feature'

        constraints = [
            models.UniqueConstraint(
                fields=['enclosure', 'feature'],
                name='pk_enclosure_feature'
            ),
        ]


class AnimalPlacement(models.Model):
    animal = models.ForeignKey(
        Animal,
        on_delete=models.CASCADE,
        db_column='id_animal',
        related_name='placements'
    )

    enclosure = models.ForeignKey(
        Enclosure,
        on_delete=models.PROTECT,
        db_column='id_enclosure',
        related_name='animal_placements'
    )

    start_placement = models.DateField()

    end_placement = models.DateField(
        null=True,
        blank=True
    )

    class Meta:
        db_table = 'animal_placement'

        constraints = [
            models.UniqueConstraint(
                fields=['animal', 'start_placement'],
                name='pk_animal_placement'
            ),
            models.CheckConstraint(
                check=models.Q(end_placement__isnull=True) |
                      models.Q(
                          end_placement__gte=models.F(
                              'start_placement'
                          )
                      ),
                name='check_animal_placement_dates'
            ),
        ]


class Employee(models.Model):
    id_employee = models.BigAutoField(primary_key=True)

    num_employee = models.CharField(
        max_length=30,
        unique=True
    )

    full_name = models.CharField(
        max_length=200
    )

    birth_date_emp = models.DateField()

    phone = models.CharField(
        max_length=30
    )

    email = models.EmailField(
        max_length=254,
        null=True,
        blank=True
    )

    class Meta:
        db_table = 'employee'

    def __str__(self):
        return self.full_name


class Keeper(models.Model):
    employee = models.OneToOneField(
        Employee,
        on_delete=models.CASCADE,
        primary_key=True,
        db_column='id_employee',
        related_name='keeper'
    )

    class Meta:
        db_table = 'keeper'

    def __str__(self):
        return str(self.employee)


class Veterinarian(models.Model):
    employee = models.OneToOneField(
        Employee,
        on_delete=models.CASCADE,
        primary_key=True,
        db_column='id_employee',
        related_name='veterinarian'
    )

    class Meta:
        db_table = 'veterinarian'

    def __str__(self):
        return str(self.employee)


class AnimalKeeper(models.Model):
    animal = models.ForeignKey(
        Animal,
        on_delete=models.CASCADE,
        db_column='id_animal',
        related_name='animal_keepers'
    )

    keeper = models.ForeignKey(
        Keeper,
        on_delete=models.CASCADE,
        db_column='id_employee',
        related_name='animal_keepers'
    )

    keeper_start = models.DateField()

    keeper_end = models.DateField(
        null=True,
        blank=True
    )

    class Meta:
        db_table = 'animal_keeper'

        constraints = [
            models.UniqueConstraint(
                fields=['animal', 'keeper', 'keeper_start'],
                name='pk_animal_keeper'
            ),
            models.CheckConstraint(
                check=models.Q(keeper_end__isnull=True) |
                      models.Q(
                          keeper_end__gte=models.F(
                              'keeper_start'
                          )
                      ),
                name='check_animal_keeper_dates'
            ),
        ]


class AnimalVeterinarian(models.Model):
    animal = models.ForeignKey(
        Animal,
        on_delete=models.CASCADE,
        db_column='id_animal',
        related_name='animal_veterinarians'
    )

    veterinarian = models.ForeignKey(
        Veterinarian,
        on_delete=models.CASCADE,
        db_column='id_employee',
        related_name='animal_veterinarians'
    )

    vet_start = models.DateField()

    vet_end = models.DateField(
        null=True,
        blank=True
    )

    class Meta:
        db_table = 'animal_veterinarian'

        constraints = [
            models.UniqueConstraint(
                fields=['animal', 'veterinarian', 'vet_start'],
                name='pk_animal_veterinarian'
            ),
            models.CheckConstraint(
                check=models.Q(vet_end__isnull=True) |
                      models.Q(
                          vet_end__gte=models.F('vet_start')
                      ),
                name='check_animal_veterinarian_dates'
            ),
        ]


class BirdWintering(models.Model):
    id_wintering = models.BigAutoField(primary_key=True)

    animal = models.ForeignKey(
        Animal,
        on_delete=models.CASCADE,
        db_column='id_animal',
        related_name='winterings'
    )

    code = models.CharField(
        max_length=50
    )

    country_wintering = models.CharField(
        max_length=100
    )

    departure_date = models.DateField()

    arrival_date = models.DateField()

    class Meta:
        db_table = 'bird_wintering'

        constraints = [
            models.CheckConstraint(
                check=models.Q(
                    arrival_date__gte=models.F('departure_date')
                ),
                name='check_wintering_dates'
            ),
        ]

    def __str__(self):
        return f'Wintering of {self.animal.name}'


class AnimalHibernation(models.Model):
    id_hibernation = models.BigAutoField(primary_key=True)

    animal = models.ForeignKey(
        Animal,
        on_delete=models.CASCADE,
        db_column='id_animal',
        related_name='hibernations'
    )

    start_hibernation = models.DateField(
        null=True,
        blank=True
    )

    end_hibernation = models.DateField(
        null=True,
        blank=True
    )
    class Meta:
        db_table = 'animal_hibernation'

        constraints = [
            models.CheckConstraint(
                check=models.Q(start_hibernation__isnull=True) |
                      models.Q(end_hibernation__isnull=True) |
                      models.Q(
                          end_hibernation__gte=models.F(
                              'start_hibernation'
                          )
                      ),
                name='check_hibernation_dates'
            ),
        ]

    def __str__(self):
        return f'Hibernation of {self.animal.name}'


class Organization(models.Model):
    id_org = models.BigAutoField(primary_key=True)

    name_org = models.CharField(
        max_length=200
    )

    address = models.CharField(
        max_length=300
    )

    phone_org = models.CharField(
        max_length=30
    )

    email_org = models.EmailField(
        max_length=254,
        null=True,
        blank=True
    )

    class Meta:
        db_table = 'organization'

    def __str__(self):
        return self.name_org


class AnimalPurchase(models.Model):
    animal = models.OneToOneField(
        Animal,
        on_delete=models.CASCADE,
        primary_key=True,
        db_column='id_animal',
        related_name='purchase'
    )

    seller = models.ForeignKey(
        Organization,
        on_delete=models.PROTECT,
        db_column='id_seller',
        related_name='animal_purchases'
    )

    cost_purchase = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True
    )

    purchase_date = models.DateField(
        null=True,
        blank=True
    )

    class Meta:
        db_table = 'animal_purchase'


class AnimalRental(models.Model):
    class Direction(models.TextChoices):
        IN = 'IN', 'In'
        OUT = 'OUT', 'Out'

    id_rental = models.BigAutoField(primary_key=True)

    animal = models.ForeignKey(
        Animal,
        on_delete=models.CASCADE,
        db_column='id_animal',
        related_name='rentals'
    )

    direction = models.CharField(
        max_length=3,
        choices=Direction.choices
    )

    partner = models.ForeignKey(
        Organization,
        on_delete=models.PROTECT,
        db_column='id_partner',
        related_name='animal_rentals'
    )

    start_rental = models.DateField()

    end_rental = models.DateField()

    cost_rental = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    class Meta:
        db_table = 'animal_rental'

        constraints = [
            models.CheckConstraint(
                check=models.Q(
                    end_rental__gte=models.F('start_rental')
                ),
                name='check_rental_dates'
            ),
        ]

class ZooSystemSettings(models.Model):
    """Единая запись настроек приложения ZooCare."""
    zoo_name = models.CharField(max_length=150, default='ZooCare')
    zoo_address = models.CharField(max_length=500, blank=True, default='')
    contact_email = models.EmailField(blank=True, default='')
    contact_phone = models.CharField(max_length=40, blank=True, default='')
    timezone = models.CharField(
        max_length=64,
        choices=[
            ('America/Los_Angeles', 'UTC-08:00 — Los Angeles (standard)'),
            ('America/Denver', 'UTC-07:00 — Denver (standard)'),
            ('America/Chicago', 'UTC-06:00 — Chicago (standard)'),
            ('America/New_York', 'UTC-05:00 — New York (standard)'),
            ('Europe/London', 'UTC+00:00 — London (standard)'),
            ('UTC', 'UTC+00:00 — UTC'),
            ('Europe/Berlin', 'UTC+01:00 — Berlin (standard)'),
            ('Europe/Moscow', 'UTC+03:00 — Moscow'),
            ('Asia/Dubai', 'UTC+04:00 — Dubai'),
            ('Asia/Kolkata', 'UTC+05:30 — New Delhi'),
            ('Asia/Bangkok', 'UTC+07:00 — Bangkok'),
            ('Asia/Ho_Chi_Minh', 'UTC+07:00 — Ho Chi Minh City'),
            ('Asia/Shanghai', 'UTC+08:00 — Shanghai'),
            ('Asia/Tokyo', 'UTC+09:00 — Tokyo'),
            ('Australia/Sydney', 'UTC+10:00 — Sydney (standard)'),
        ],
        default='Europe/Moscow',
    )
    date_format = models.CharField(
        max_length=20,
        choices=[('DD.MM.YYYY', 'DD.MM.YYYY'), ('YYYY-MM-DD', 'YYYY-MM-DD'), ('MM/DD/YYYY', 'MM/DD/YYYY')],
        default='DD.MM.YYYY',
    )
    currency = models.CharField(
        max_length=3,
        choices=[('RUB', 'RUB'), ('USD', 'USD'), ('EUR', 'EUR')],
        default='RUB',
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'zoo_system_settings'
        verbose_name = 'Настройки системы'
        verbose_name_plural = 'Настройки системы'

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)


    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj
