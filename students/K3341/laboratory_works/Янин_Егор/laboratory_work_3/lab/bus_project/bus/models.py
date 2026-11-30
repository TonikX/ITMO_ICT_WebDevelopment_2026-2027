from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    class Role(models.TextChoices):
        DISPATCHER = 'dispatcher', 'Dispatcher'
        ADMINISTRATOR = 'administrator', 'Administrator'
        DRIVER = 'driver', 'Driver'

    phone = models.CharField(max_length=20, blank=True)
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.DRIVER)

class Driver(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    routes = models.ManyToManyField('Route', through='WorkSchedule', 
                                    through_fields=('driver', 'route'), 
                                    related_name='drivers')
    name = models.CharField(max_length=100)
    surname = models.CharField(max_length=100)
    patronymic = models.CharField(max_length=100, blank=True)
    birth_date = models.DateField()
    phone = models.CharField(max_length=20, blank=True)
    passport_series = models.CharField(max_length=10)
    passport_number = models.CharField(max_length=20)
    passport_issued_by = models.CharField(max_length=255)
    passport_issue_date = models.DateField()
    hire_date = models.DateField()
    salary = models.DecimalField(max_digits=10, decimal_places=2)
    is_active = models.BooleanField(default=True)
    driver_class = models.ForeignKey('DriverClass', on_delete=models.CASCADE)

class DriverClass(models.Model):
    name = models.CharField(max_length=50)

class SalaryRate(models.Model):
    driver_class = models.ForeignKey(DriverClass, on_delete=models.CASCADE)
    experience_from = models.PositiveIntegerField()
    experience_to = models.PositiveIntegerField()
    salary_amount = models.DecimalField(max_digits=10, decimal_places=2)

class Bus(models.Model):
    registration_number = models.CharField(max_length=20, unique=True)
    bus_type = models.ForeignKey('BusType', on_delete=models.CASCADE)
    is_active = models.BooleanField(default=True)

class BusType(models.Model):
    type_name = models.CharField(max_length=100, unique=True)
    capacity = models.PositiveIntegerField()

class Route(models.Model):
    route_number = models.CharField(max_length=20, unique=True)
    start_point = models.CharField(max_length=255)
    end_point = models.CharField(max_length=255)
    movement_start = models.TimeField()
    movement_end = models.TimeField()
    interval_minutes = models.PositiveIntegerField()
    duration_minutes = models.PositiveIntegerField()    
    is_active = models.BooleanField(default=True)

class BusLineStatus(models.Model):
    route = models.ForeignKey(Route, on_delete=models.CASCADE)
    bus = models.ForeignKey(Bus, on_delete=models.CASCADE)
    service_date = models.DateField()
    status = models.CharField(max_length=20, choices=[
        ('planned', 'Planned'), ('departed', 'Departed'), ('not_departed', 'Not Departed')
        ], default='planned')
    reason = models.CharField(max_length=255, blank=True, null=True, choices=[
        ('technical_failure', 'Technical Failure'), ('driver_absence', 'Driver Absence'), ('other', 'Other')
        ])
    description = models.TextField(blank=True, null=True)
    actual_departure = models.TimeField(blank=True, null=True)

class WorkSchedule(models.Model):
    driver = models.ForeignKey(Driver, on_delete=models.CASCADE)
    route = models.ForeignKey(Route, on_delete=models.CASCADE)
    bus = models.ForeignKey(Bus, on_delete=models.CASCADE)
    work_date = models.DateField()
    shift_start = models.TimeField()
    shift_end = models.TimeField()
    note = models.TextField(blank=True, null=True)