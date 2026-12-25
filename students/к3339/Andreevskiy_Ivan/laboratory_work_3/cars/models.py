from django.db import models


class CarOwner(models.Model):
    first_name = models.CharField(max_length=30)
    last_name = models.CharField(max_length=30)
    birth_date = models.DateField()
    cars = models.ManyToManyField("Car", through="Ownership", related_name="owners")

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


class Car(models.Model):
    plate = models.CharField(max_length=15, unique=True)
    brand = models.CharField(max_length=20)
    model = models.CharField(max_length=20)
    color = models.CharField(max_length=30, blank=True)

    def __str__(self):
        return f"{self.brand} {self.model} ({self.plate})"


class DrivingLicense(models.Model):
    owner = models.OneToOneField(CarOwner, on_delete=models.CASCADE, related_name="license")
    number = models.CharField(max_length=10, unique=True)
    category = models.CharField(max_length=10, default="B")
    issued_on = models.DateField()

    def __str__(self):
        return self.number


class Ownership(models.Model):
    owner = models.ForeignKey(CarOwner, on_delete=models.CASCADE, related_name="ownerships")
    car = models.ForeignKey(Car, on_delete=models.CASCADE, related_name="ownerships")
    started_on = models.DateField()
    ended_on = models.DateField(null=True, blank=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(ended_on__isnull=True) | models.Q(ended_on__gt=models.F("started_on")),
                name="ownership_dates_valid",
            ),
            models.UniqueConstraint(fields=["owner", "car", "started_on"], name="ownership_unique"),
        ]
