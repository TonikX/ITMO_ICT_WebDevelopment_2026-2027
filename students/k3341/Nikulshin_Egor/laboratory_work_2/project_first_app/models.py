from django.db import models
from django.conf import settings

class Owner(models.Model):
    id_owner = models.AutoField(primary_key=True)

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='owner'
    )

    cars = models.ManyToManyField(
        'Car',
        through='Ownership',
        related_name='owners'
    )

    def __str__(self):
        return str(self.user)

    class Meta:
        verbose_name = 'Автовладелец'
        verbose_name_plural = 'Автовладельцы'

class Car(models.Model):
    id_auto = models.AutoField(primary_key=True)
    plate = models.CharField(max_length=15)
    make = models.CharField(max_length=20)
    model = models.CharField(max_length=20)
    color = models.CharField(max_length=30, null=True, blank=True)

    def __str__(self):
        return f'{self.make} {self.model} ({self.plate})'

    class Meta:
        verbose_name = 'Автомобиль'
        verbose_name_plural = 'Автомобили'


class DriverLicense(models.Model):
    LICENSE_TYPES = [
        ('A', 'A'),
        ('B', 'B'),
        ('C', 'C'),
        ('D', 'D'),
        ('BE', 'BE'),
        ('CE', 'CE'),
        ('DE', 'DE'),
    ]

    id_license = models.AutoField(primary_key=True)
    owner = models.ForeignKey(
        Owner,
        on_delete=models.CASCADE,
        related_name='licenses'
    )
    license_number = models.CharField(max_length=10)
    license_type = models.CharField(
        max_length=10,
        choices=LICENSE_TYPES
    )
    issue_date = models.DateTimeField()

    def __str__(self):
        return f'{self.license_number} — {self.owner}'

    class Meta:
        verbose_name = 'Водительское удостоверение'
        verbose_name_plural = 'Водительские удостоверения'


class Ownership(models.Model):
    id_owner_auto = models.AutoField(primary_key=True)

    owner = models.ForeignKey(
        Owner,
        on_delete=models.CASCADE,
        null=True,
        related_name='ownerships'
    )

    car = models.ForeignKey(
        Car,
        on_delete=models.CASCADE,
        null=True,
        related_name='ownerships'
    )

    date_start = models.DateTimeField(null=True, blank=True)
    date_end = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f'{self.owner} — {self.car}'

    class Meta:
        verbose_name = 'Владение автомобилем'
        verbose_name_plural = 'Владения автомобилями'
