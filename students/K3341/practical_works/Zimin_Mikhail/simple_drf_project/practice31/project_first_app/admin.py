from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Car, CarOwner, DriverLicense, Ownership, User

admin.site.register(Car)
admin.site.register(CarOwner)
admin.site.register(DriverLicense)
admin.site.register(Ownership)


@admin.register(User)
class PracticeUserAdmin(UserAdmin):
    owner_fields = ("birth_date", "passport_number", "home_address", "nationality")
    fieldsets = UserAdmin.fieldsets + (
        ("Данные владельца", {"fields": owner_fields}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Данные владельца", {"fields": ("first_name", "last_name") + owner_fields}),
    )
    list_display = UserAdmin.list_display + ("passport_number", "home_address", "nationality")
