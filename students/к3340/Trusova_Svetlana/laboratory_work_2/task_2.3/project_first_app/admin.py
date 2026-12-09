from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .forms import OwnerChangeForm, OwnerForm
from .models import Car, CarOwner, DrivingLicense, Ownership


@admin.register(CarOwner)
class CarOwnerAdmin(UserAdmin):
    form = OwnerChangeForm
    add_form = OwnerForm
    details = ("birth_date", "passport_number", "home_address", "nationality")
    fieldsets = UserAdmin.fieldsets + (("Данные автовладельца", {"fields": details}),)
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Данные автовладельца", {"fields": ("first_name", "last_name") + details}),
    )
    list_display = UserAdmin.list_display + ("passport_number", "nationality")
    search_fields = UserAdmin.search_fields + ("passport_number",)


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
