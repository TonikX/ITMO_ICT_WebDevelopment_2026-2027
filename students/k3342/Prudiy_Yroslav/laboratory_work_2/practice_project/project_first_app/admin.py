from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin

from .models import Car, DriverLicense, Ownership, User


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    fieldsets = DjangoUserAdmin.fieldsets + (
        (
            "Дополнительная информация",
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

    add_fieldsets = DjangoUserAdmin.add_fieldsets + (
        (
            "Дополнительная информация",
            {
                "fields": (
                    "email",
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

    list_display = (
        "username",
        "first_name",
        "last_name",
        "passport_number",
        "nationality",
        "is_staff",
    )
    search_fields = (
        "username",
        "first_name",
        "last_name",
        "passport_number",
    )


@admin.register(Car)
class CarAdmin(admin.ModelAdmin):
    list_display = (
        "license_plate",
        "brand",
        "model",
        "color",
    )
    search_fields = (
        "license_plate",
        "brand",
        "model",
    )
    list_filter = (
        "brand",
        "color",
    )


@admin.register(Ownership)
class OwnershipAdmin(admin.ModelAdmin):
    list_display = (
        "owner",
        "car",
        "start_date",
        "end_date",
    )
    search_fields = (
        "owner__username",
        "owner__first_name",
        "owner__last_name",
        "car__license_plate",
    )
    list_filter = (
        "start_date",
        "end_date",
    )


@admin.register(DriverLicense)
class DriverLicenseAdmin(admin.ModelAdmin):
    list_display = (
        "license_number",
        "owner",
        "license_type",
        "issue_date",
    )
    search_fields = (
        "license_number",
        "owner__username",
        "owner__first_name",
        "owner__last_name",
    )
    list_filter = (
        "license_type",
        "issue_date",
    )