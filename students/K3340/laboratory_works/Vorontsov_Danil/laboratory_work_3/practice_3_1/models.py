from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models import F, Q


class CarOwner(AbstractUser):
    birth_date = models.DateField(null=True, blank=True)
    passport_number = models.CharField(max_length=20, blank=True)
    address = models.CharField(max_length=200, blank=True)
    nationality = models.CharField(max_length=50, blank=True)

    def __str__(self):
        return self.get_full_name() or self.username


class Car(models.Model):
    plate = models.CharField(max_length=15, unique=True)
    brand = models.CharField(max_length=20)
    model = models.CharField(max_length=20)
    color = models.CharField(max_length=30)
    owners = models.ManyToManyField(settings.AUTH_USER_MODEL, through="Ownership", related_name="cars")

    def __str__(self):
        return f"{self.brand} {self.model}, {self.plate}"


class Ownership(models.Model):
    car = models.ForeignKey(Car, on_delete=models.CASCADE, related_name="ownerships")
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="ownerships")
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["car", "owner", "start_date"], name="unique_ownership_period"),
            models.CheckConstraint(
                condition=Q(end_date__isnull=True) | Q(end_date__gte=F("start_date")),
                name="ownership_dates_in_order",
            ),
        ]


class DriverLicense(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="licenses")
    number = models.CharField(max_length=10, unique=True)
    category = models.CharField(max_length=10)
    issue_date = models.DateField()

    def __str__(self):
        return f"{self.number}, категория {self.category}, выдано {self.issue_date}"
