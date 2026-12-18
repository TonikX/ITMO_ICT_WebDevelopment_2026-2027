from django.db import models


class CarOwner(models.Model):
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    birth_date = models.DateField()
    cars = models.ManyToManyField('Car', through='Ownership', related_name='owners')

    def __str__(self):
        return f'{self.first_name} {self.last_name}'


class Car(models.Model):
    registration_number = models.CharField(max_length=20, unique=True)
    brand = models.CharField(max_length=50)
    model = models.CharField(max_length=50)
    color = models.CharField(max_length=30)

    def __str__(self):
        return f'{self.brand} {self.model} ({self.registration_number})'


class DriverLicense(models.Model):
    owner = models.OneToOneField('CarOwner', on_delete=models.CASCADE, related_name='license')
    number = models.CharField(max_length=30, unique=True)
    issue_date = models.DateField()
    category = models.CharField(max_length=10, default='B')

    def __str__(self):
        return self.number


class Ownership(models.Model):
    owner = models.ForeignKey('CarOwner', on_delete=models.CASCADE, related_name='ownerships')
    car = models.ForeignKey('Car', on_delete=models.CASCADE, related_name='ownerships')
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=['owner', 'car', 'start_date'], name='practice_unique_ownership')]
