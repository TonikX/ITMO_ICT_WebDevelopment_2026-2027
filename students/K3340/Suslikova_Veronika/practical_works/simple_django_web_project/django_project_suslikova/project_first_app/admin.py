from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from accounts.models import User
from .models import Car, DriverLicense, Ownership


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        (
            "Владелец автомобиля",
            {"fields": ("birth_date", "passport_number", "home_address", "nationality")},
        ),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        (
            "Владелец автомобиля",
            {
                "fields": (
                    "first_name",
                    "last_name",
                    "birth_date",
                    "passport_number",
                    "home_address",
                    "nationality",
                )
            },
        ),
    )
    list_display = UserAdmin.list_display + ("passport_number", "nationality")


admin.site.register([Car, Ownership, DriverLicense])
