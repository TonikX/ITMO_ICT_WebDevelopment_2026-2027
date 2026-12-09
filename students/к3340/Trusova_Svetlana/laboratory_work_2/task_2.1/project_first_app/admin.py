from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Car, CarOwner, DrivingLicense, Ownership


@admin.register(CarOwner)
class CarOwnerAdmin(UserAdmin):
    pass


@admin.register(Car)
class CarAdmin(admin.ModelAdmin):
    list_display = ("license_plate", "brand", "model", "color")
    search_fields = ("license_plate", "brand", "model")


@admin.register(DrivingLicense)
class DrivingLicenseAdmin(admin.ModelAdmin):
    list_display = ("number", "owner", "category", "issued_on")
    list_filter = ("category",)


@admin.register(Ownership)
class OwnershipAdmin(admin.ModelAdmin):
    list_display = ("owner", "car", "started_on", "ended_on")
    list_filter = ("started_on",)


admin.site.site_header = "Реестр автовладельцев · администрирование"
