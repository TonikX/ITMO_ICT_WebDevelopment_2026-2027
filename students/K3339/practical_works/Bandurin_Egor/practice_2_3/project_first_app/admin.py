from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .forms import OwnerChangeForm, OwnerForm
from .models import Car, DriverLicense, Owner, Ownership


@admin.register(Owner)
class OwnerAdmin(UserAdmin):
    form = OwnerChangeForm
    add_form = OwnerForm
    list_display = ("username", "last_name", "first_name", "birth_date", "passport_number", "home_address", "nationality", "is_staff")
    search_fields = ("username", "last_name", "first_name", "passport_number")
    ordering = ("last_name", "first_name", "username")
    fieldsets = UserAdmin.fieldsets + (
        ("Данные владельца", {"fields": ("birth_date", "passport_number", "home_address", "nationality")}),
    )
    add_fieldsets = (
        (None, {"classes": ("wide",), "fields": (
            "username", "password1", "password2", "last_name", "first_name", "birth_date", "passport_number", "home_address", "nationality",
        )}),
    )
    view_on_site = True


@admin.register(Car)
class CarAdmin(admin.ModelAdmin):
    list_display = ("brand", "model", "registration_number", "color")
    search_fields = ("brand", "model", "registration_number")
    list_filter = ("brand",)


@admin.register(Ownership)
class OwnershipAdmin(admin.ModelAdmin):
    list_display = ("owner", "car", "start_date", "end_date")
    list_select_related = ("owner", "car")
    search_fields = ("owner__last_name", "car__registration_number")
    list_filter = ("start_date",)


@admin.register(DriverLicense)
class DriverLicenseAdmin(admin.ModelAdmin):
    list_display = ("number", "owner", "category", "issue_date")
    list_select_related = ("owner",)
    search_fields = ("number", "owner__last_name")
    list_filter = ("category",)


admin.site.site_header = "Автомобили и владельцы"
admin.site.site_title = "Автомобили и владельцы"
admin.site.index_title = "Управление записями"
