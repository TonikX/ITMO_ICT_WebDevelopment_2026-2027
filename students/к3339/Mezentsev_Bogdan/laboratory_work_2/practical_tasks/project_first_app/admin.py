from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Car, CarOwner, DriverLicense, Ownership


@admin.register(CarOwner)
class CarOwnerAdmin(UserAdmin):
    list_display = (
        "username",
        "first_name",
        "last_name",
        "passport_number",
        "nationality",
        "is_staff",
    )

    fieldsets = UserAdmin.fieldsets + (
        (
            "Дополнительная информация",
            {
                "fields": (
                    "birth_date",
                    "passport_number",
                    "home_address",
                    "nationality",
                ),
            },
        ),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        (
            "Дополнительная информация",
            {
                "fields": (
                    "first_name",
                    "last_name",
                    "email",
                    "birth_date",
                    "passport_number",
                    "home_address",
                    "nationality",
                ),
            },
        ),
    )


admin.site.register(Car)
admin.site.register(Ownership)
admin.site.register(DriverLicense)
