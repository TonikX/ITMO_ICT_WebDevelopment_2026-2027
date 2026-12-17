from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import CarOwner, Car, Ownership, DriverLicense

EXTRA = ('birth_date', 'passport_number', 'home_address', 'nationality')


@admin.register(CarOwner)
class CarOwnerAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (('Дополнительно', {'fields': EXTRA}),)
    add_fieldsets = UserAdmin.add_fieldsets + (('Дополнительно', {'fields': EXTRA}),)


admin.site.register(Car)
admin.site.register(Ownership)
admin.site.register(DriverLicense)