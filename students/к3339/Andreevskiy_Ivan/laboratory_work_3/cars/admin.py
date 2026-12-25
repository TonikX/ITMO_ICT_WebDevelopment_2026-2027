from django.contrib import admin

from .models import Car, CarOwner, DrivingLicense, Ownership

for model in (CarOwner, Car, DrivingLicense, Ownership):
    admin.site.register(model)
