from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


@admin.register(User)
class ClinicUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (("Клиника", {"fields": ("phone", "role")}),)
    list_display = (*UserAdmin.list_display, "role")
