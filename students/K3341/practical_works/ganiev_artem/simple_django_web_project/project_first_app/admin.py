from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .forms import OwnerCreationForm
from .models import Car, DriverLicense, Owner, Ownership


profile_fields = ("birth_date", "passport_number", "home_address", "nationality")


@admin.register(Owner)
class OwnerAdmin(UserAdmin):
    add_form = OwnerCreationForm
    fieldsets = (*UserAdmin.fieldsets, ("Профиль владельца", {"fields": profile_fields}))
    add_fieldsets = (
        (None, {"fields": ("username", "password1", "password2")}),
        ("Профиль владельца", {"fields": ("first_name", "last_name", *profile_fields)}),
    )


admin.site.register([Car, DriverLicense, Ownership])
