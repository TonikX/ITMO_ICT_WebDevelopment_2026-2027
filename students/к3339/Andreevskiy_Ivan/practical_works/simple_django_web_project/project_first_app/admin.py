from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .forms import OwnerForm
from .models import CarOwner, Car, Ownership, DrivingLicense


class OwnershipInline(admin.TabularInline):
    model = Ownership
    extra = 1


class LicenseInline(admin.TabularInline):
    model = DrivingLicense
    extra = 1


@admin.register(CarOwner)
class CarOwnerAdmin(UserAdmin):
    add_form = OwnerForm
    fieldsets = UserAdmin.fieldsets + (('Данные автовладельца', {'fields': ('birth_date', 'passport_number', 'home_address', 'nationality')}),)
    add_fieldsets = UserAdmin.add_fieldsets + (('Данные автовладельца', {'fields': ('first_name', 'last_name', 'email', 'birth_date', 'passport_number', 'home_address', 'nationality')}),)
    list_display = ('username', 'first_name', 'last_name', 'nationality', 'is_staff')
    inlines = [OwnershipInline, LicenseInline]


@admin.register(Car)
class CarAdmin(admin.ModelAdmin):
    list_display = ('registration_number', 'brand', 'model_name', 'color')
    search_fields = ('registration_number', 'brand', 'model_name')
    inlines = [OwnershipInline]


@admin.register(Ownership)
class OwnershipAdmin(admin.ModelAdmin):
    list_display = ('owner', 'car', 'start_date', 'end_date')
    list_filter = ('start_date', 'end_date')


@admin.register(DrivingLicense)
class DrivingLicenseAdmin(admin.ModelAdmin):
    list_display = ('owner', 'number', 'category', 'issued_on')
    list_filter = ('category',)
