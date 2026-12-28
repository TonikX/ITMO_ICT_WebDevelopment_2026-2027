from django.contrib import admin

from .models import Car, DriverLicense, Owner, Ownership


@admin.register(Owner)
class OwnerAdmin(admin.ModelAdmin):
    list_display = ("last_name", "first_name", "birth_date")
    search_fields = ("last_name", "first_name")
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
