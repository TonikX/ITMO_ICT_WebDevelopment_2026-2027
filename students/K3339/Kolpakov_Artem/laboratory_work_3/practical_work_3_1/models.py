from django.db import models


class Owner(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    birth_date = models.DateField()
    cars = models.ManyToManyField("Car", through="Ownership", related_name="owners")

    def __str__(self):
        return f"{self.last_name} {self.first_name}"


class DrivingLicense(models.Model):
    owner = models.OneToOneField(Owner, on_delete=models.CASCADE, related_name="license")
    number = models.CharField(max_length=20, unique=True)
    issued_at = models.DateField()
    category = models.CharField(max_length=10, default="B")

    def __str__(self):
        return f"{self.number}, {self.owner}"


class Car(models.Model):
    brand = models.CharField(max_length=100)
    model = models.CharField(max_length=100)
    color = models.CharField(max_length=50)
    plate_number = models.CharField(max_length=20, unique=True)

    def __str__(self):
        return f"{self.brand} {self.model}, {self.plate_number}"


class Ownership(models.Model):
    owner = models.ForeignKey(Owner, on_delete=models.CASCADE, related_name="ownerships")
    car = models.ForeignKey(Car, on_delete=models.CASCADE, related_name="ownerships")
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"{self.owner}: {self.car}, с {self.start_date}"
