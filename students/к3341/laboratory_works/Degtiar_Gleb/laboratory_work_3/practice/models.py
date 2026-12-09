from django.db import models


class Car(models.Model):
    plate = models.CharField(max_length=16, unique=True)
    brand = models.CharField(max_length=80)
    model = models.CharField(max_length=80)
    color = models.CharField(max_length=40)


class Owner(models.Model):
    name = models.CharField(max_length=100)
    cars = models.ManyToManyField(Car, through="Ownership", related_name="owners")


class License(models.Model):
    owner = models.OneToOneField(Owner, related_name="license", on_delete=models.CASCADE)
    issued = models.DateField()


class Ownership(models.Model):
    owner = models.ForeignKey(Owner, related_name="ownerships", on_delete=models.CASCADE)
    car = models.ForeignKey(Car, related_name="ownerships", on_delete=models.CASCADE)
    start = models.DateField()
    end = models.DateField(null=True)


class Profession(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)


class Skill(models.Model):
    name = models.CharField(max_length=100)


class Warrior(models.Model):
    name = models.CharField(max_length=100)
    race = models.CharField(max_length=60)
    level = models.PositiveIntegerField()
    profession = models.ForeignKey(Profession, on_delete=models.PROTECT, related_name="warriors")
    skills = models.ManyToManyField(Skill, related_name="warriors", blank=True)
