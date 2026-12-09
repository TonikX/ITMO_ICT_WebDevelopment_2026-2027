from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Car, Ownership, DriverLicense
from .search import UnicodeSearchAdminMixin


@admin.register(User)
class CustomUserAdmin(UnicodeSearchAdminMixin, UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        (
            "Данные автовладельца",
            {
                "fields": (
                    "birth_date",
                    "passport_number",
                    "home_address",
                    "nationality",
                    "is_car_owner",
                )
            },
        ),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        (
            "Данные автовладельца",
            {
                "fields": (
                    "first_name",
                    "last_name",
                    "birth_date",
                    "passport_number",
                    "home_address",
                    "nationality",
                    "is_car_owner",
                )
            },
        ),
    )
    list_display = ("username", "first_name", "last_name", "is_staff", "is_car_owner")
    list_filter = UserAdmin.list_filter + ("is_car_owner",)


@admin.register(Car)
class CarAdmin(UnicodeSearchAdminMixin, admin.ModelAdmin):
    list_display = ("license_plate", "brand", "model_name", "color")
    search_fields = ("license_plate", "brand", "model_name")
    list_filter = ("brand", "color")


@admin.register(Ownership)
class OwnershipAdmin(admin.ModelAdmin):
    list_display = ("owner", "car", "start_date", "end_date")
    list_select_related = ("owner", "car")


@admin.register(DriverLicense)
class DriverLicenseAdmin(UnicodeSearchAdminMixin, admin.ModelAdmin):
    list_display = ("number", "owner", "category", "issued_at")
    list_select_related = ("owner",)
    search_fields = ("number", "owner__last_name")
