from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin

from .models import User


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    list_display = (
        "username",
        "email",
        "phone_number",
        "is_staff",
        "is_active",
    )

    fieldsets = DjangoUserAdmin.fieldsets + (
        (
            "Контактные данные",
            {"fields": ("phone_number",)},
        ),
    )

    add_fieldsets = DjangoUserAdmin.add_fieldsets + (
        (
            "Контактные данные",
            {"fields": ("email", "phone_number")},
        ),
    )