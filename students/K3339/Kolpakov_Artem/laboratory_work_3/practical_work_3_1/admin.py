from django.contrib import admin

from .models import Car, DrivingLicense, Owner, Ownership


admin.site.register([Owner, DrivingLicense, Car, Ownership])
