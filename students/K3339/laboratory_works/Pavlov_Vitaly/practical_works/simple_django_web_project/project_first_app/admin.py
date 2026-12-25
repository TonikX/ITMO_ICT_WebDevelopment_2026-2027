from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Car, CarOwner, DriverLicense, Ownership


class CarOwnerAdmin(UserAdmin):
    # стандартные блоки полей пользователя + наш блок с данными автовладельца
    fieldsets = list(UserAdmin.fieldsets)
    fieldsets.append(("Автовладелец", {"fields": ["birth_date", "passport", "address", "nationality"]}))


admin.site.register(CarOwner, CarOwnerAdmin)
admin.site.register(Car)
admin.site.register(Ownership)
admin.site.register(DriverLicense)
