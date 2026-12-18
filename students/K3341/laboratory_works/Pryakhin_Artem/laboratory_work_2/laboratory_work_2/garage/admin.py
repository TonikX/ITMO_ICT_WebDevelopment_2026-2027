from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Car, Ownership, User

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ("Данные владельца", {"fields": ("passport_number", "home_address", "nationality")}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Данные владельца", {"fields": ("passport_number", "home_address", "nationality", "first_name", "last_name", "email")}),
    )
    list_display = ("username", "first_name", "last_name", "passport_number", "nationality", "is_staff")
    search_fields = ("username", "first_name", "last_name", "passport_number", "nationality")

class OwnershipInline(admin.TabularInline):
    model = Ownership
    extra = 1

@admin.register(Car)
class CarAdmin(admin.ModelAdmin):
    list_display = ("brand", "model_name", "year", "registration_number", "vin")
    search_fields = ("brand", "model_name", "registration_number", "vin")
    list_filter = ("brand", "year", "color")
    inlines = [OwnershipInline]

@admin.register(Ownership)
class OwnershipAdmin(admin.ModelAdmin):
    list_display = ("car", "owner", "start_date", "end_date")
    list_filter = ("start_date", "end_date")
    search_fields = ("car__brand", "car__model_name", "owner__username", "owner__passport_number")
