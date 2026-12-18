from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .forms import OwnerAdminCreationForm, OwnerChangeForm
from .models import Owner, Car, Ownership, DriverLicense


@admin.register(Owner)
class OwnerAdmin(UserAdmin):
    add_form = OwnerAdminCreationForm
    form = OwnerChangeForm
    list_display = (
        "username",
        "last_name",
        "first_name",
        "passport_number",
        "home_address",
        "nationality",
        "is_staff",
    )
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
    add_fieldsets = UserAdmin.add_fieldsets + (
        (
            "Данные автовладельца",
            {
                "fields": (
                    "first_name",
                    "last_name",
                    "email",
                    "birth_date",
                    "passport_number",
                    "home_address",
                    "nationality",
                )
            },
        ),
    )


@admin.register(Car)
class CarAdmin(admin.ModelAdmin):
    list_display = ("registration_number", "brand", "model", "color")
    search_fields = ("registration_number", "brand", "model")


@admin.register(Ownership)
class OwnershipAdmin(admin.ModelAdmin):
    list_display = ("owner", "car", "start_date", "end_date")


@admin.register(DriverLicense)
class DriverLicenseAdmin(admin.ModelAdmin):
    list_display = ("owner", "license_number", "license_type", "issue_date")
