from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .forms import CarOwnerForm, CarOwnerChangeForm
from .models import CarOwner, Car, Ownership, DriverLicense

@admin.register(CarOwner)
class CarOwnerAdmin(UserAdmin):
    add_form = CarOwnerForm
    form = CarOwnerChangeForm

    list_display = (
        "id",
        "username",
        "last_name",
        "first_name",
        "passport_number",
        "home_address",
        "nationality",
    )

    search_fields = (
        "username",
        "last_name",
        "first_name",
        "passport_number",
    )

    ordering = ("id",)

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
            "Данные владельца",
            {
                "fields": (
                    "last_name",
                    "first_name",
                    "birth_date",
                    "passport_number",
                    "home_address",
                    "nationality",
                ),
            },
        ),
    )

admin.site.register(Car)
admin.site.register(DriverLicense)

@admin.register(Ownership)
class OwnershipAdmin(admin.ModelAdmin):
    list_display = ("owner", "car", "start_date", "end_date")