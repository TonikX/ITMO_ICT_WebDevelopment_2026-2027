from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import (
    Aircraft,
    AircraftType,
    Airline,
    Crew,
    CrewAdmission,
    CrewMember,
    Employee,
    Flight,
    Route,
    TransitStop,
    User,
)


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ("Дополнительно", {"fields": ("role", "phone", "department")}),
    )
    list_display = ("username", "email", "role", "department", "is_staff")


class TransitStopInline(admin.TabularInline):
    model = TransitStop
    extra = 0


class CrewAdmissionInline(admin.TabularInline):
    model = CrewAdmission
    extra = 0


class CrewMemberInline(admin.TabularInline):
    model = CrewMember
    extra = 0


@admin.register(Airline)
class AirlineAdmin(admin.ModelAdmin):
    list_display = ("name", "iata_code", "is_owner", "country")
    list_filter = ("is_owner", "country")
    search_fields = ("name", "iata_code")


@admin.register(AircraftType)
class AircraftTypeAdmin(admin.ModelAdmin):
    list_display = ("name", "manufacturer", "seats_count", "cruise_speed_kmh", "max_range_km")
    search_fields = ("name", "manufacturer")


@admin.register(Aircraft)
class AircraftAdmin(admin.ModelAdmin):
    list_display = ("tail_number", "aircraft_type", "airline", "seats_count", "status")
    list_filter = ("status", "airline", "aircraft_type")
    search_fields = ("tail_number",)


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ("full_name", "position", "airline", "age", "experience_years", "is_employed")
    list_filter = ("is_employed", "position", "education", "airline")
    search_fields = ("full_name", "passport_data")


@admin.register(Route)
class RouteAdmin(admin.ModelAdmin):
    list_display = ("code", "departure_city", "destination_city", "distance_km")
    search_fields = ("code", "departure_city", "destination_city")
    filter_horizontal = ("allowed_aircraft_types",)


@admin.register(Crew)
class CrewAdmin(admin.ModelAdmin):
    list_display = ("name", "airline", "formed_at")
    list_filter = ("airline",)
    inlines = [CrewMemberInline]


@admin.register(Flight)
class FlightAdmin(admin.ModelAdmin):
    list_display = (
        "flight_number",
        "route",
        "aircraft",
        "crew",
        "departure_datetime",
        "tickets_sold",
    )
    list_filter = ("route", "aircraft__airline")
    search_fields = ("flight_number",)
    inlines = [TransitStopInline, CrewAdmissionInline]


admin.site.register(CrewMember)
admin.site.register(TransitStop)
admin.site.register(CrewAdmission)
