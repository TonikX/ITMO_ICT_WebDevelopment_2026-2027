
from django.contrib import admin
from .models import Owner, Car, DriverLicense, Ownership


@admin.register(Owner)
class OwnerAdmin(admin.ModelAdmin):
    list_display = ('id_owner', 'user')
    search_fields = (
        'user__username',
        'user__first_name',
        'user__last_name',
        'user__passport_number',
    )


@admin.register(Car)
class CarAdmin(admin.ModelAdmin):
    list_display = ('id_auto', 'plate', 'make', 'model', 'color')
    search_fields = ('plate', 'make', 'model')


@admin.register(DriverLicense)
class DriverLicenseAdmin(admin.ModelAdmin):
    list_display = (
        'id_license',
        'owner',
        'license_number',
        'license_type',
        'issue_date'
    )
    search_fields = ('license_number', 'owner__user__username')


@admin.register(Ownership)
class OwnershipAdmin(admin.ModelAdmin):
    list_display = (
        'id_owner_auto',
        'owner',
        'car',
        'date_start',
        'date_end'
    )
    list_filter = ('date_start', 'date_end')
