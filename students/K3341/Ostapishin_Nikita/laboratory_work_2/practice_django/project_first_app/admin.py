from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import (
    CarOwner,
    Car,
    Ownership,
    DrivingLicense,
)


@admin.register(CarOwner)
class OwnerAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        (
            "Владелец автомобиля",
            {"fields": ("birthday", "passport", "home_address", "nationality")},
        ),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        (
            "Владелец автомобиля",
            {"fields": ("birthday", "passport", "home_address", "nationality")},
        ),
    )


for model in [
    Car,
    Ownership,
    DrivingLicense,
]:
    admin.site.register(model)
