from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Car, DrivingLicense, Owner, Ownership, User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    profile = ("passport_number", "home_address", "nationality")
    fieldsets = UserAdmin.fieldsets + (("Дополнительные данные", {"fields": profile}),)
    add_fieldsets = UserAdmin.add_fieldsets + (("Дополнительные данные", {"fields": profile}),)


admin.site.register([Owner, Car, Ownership, DrivingLicense])
