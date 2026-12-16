from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .forms import OwnerForm
from .models import Car, CarOwner, DriverLicense, Ownership


@admin.register(CarOwner)
class OwnerAdmin(UserAdmin):
    add_form = OwnerForm
    extra_fields = ("birth_date", "passport_number", "address", "nationality")
    fieldsets = UserAdmin.fieldsets + (("Данные владельца", {"fields": extra_fields}),)
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Данные владельца", {"fields": ("first_name", "last_name") + extra_fields}),
    )


admin.site.register([Car, Ownership, DriverLicense])
