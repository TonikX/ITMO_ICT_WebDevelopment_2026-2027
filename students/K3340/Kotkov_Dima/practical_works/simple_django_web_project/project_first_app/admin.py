from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Owner, Car, License, Ownership


@admin.register(Owner)
class OwnerAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        (
            "Данные владельца",
            {"fields": ("birth", "passport", "address", "nationality")},
        ),
    )
    list_display = (
        "username",
        "first_name",
        "last_name",
        "birth",
        "passport",
        "address",
        "nationality",
    )


admin.site.register([Car, License, Ownership])
