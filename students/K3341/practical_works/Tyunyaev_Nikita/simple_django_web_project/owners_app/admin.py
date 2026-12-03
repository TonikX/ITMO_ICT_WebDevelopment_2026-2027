from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Car, CarOwner, DriverLicense, Ownership


@admin.register(CarOwner)
class CarOwnerAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        (
            "Данные автовладельца",
            {
                "fields": (
                    "birth_date",
                    "passport_number",
                    "home_address",
                    "nationality",
                )
            },
        ),
    )
    list_display = ("username", "first_name", "last_name", "passport_number", "nationality")


admin.site.register(DriverLicense)
admin.site.register(Car)
admin.site.register(Ownership)
