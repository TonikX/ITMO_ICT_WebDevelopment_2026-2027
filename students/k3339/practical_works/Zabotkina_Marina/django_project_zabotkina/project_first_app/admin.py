from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CarOwner, Car, Ownership, DriverLicense

EXTRA_FIELDS = ("birth_date", "passport_number", "home_address", "nationality")


class CarOwnerAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ("Дополнительная информация", {"fields": EXTRA_FIELDS}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Дополнительная информация", {"fields": EXTRA_FIELDS}),
    )
    list_display = UserAdmin.list_display + ("passport_number", "nationality")


admin.site.register(CarOwner, CarOwnerAdmin)
admin.site.register(Car)
admin.site.register(Ownership)
admin.site.register(DriverLicense)