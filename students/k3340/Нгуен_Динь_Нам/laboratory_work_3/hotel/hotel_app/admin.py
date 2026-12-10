from django.contrib import admin
from .models import (
    RoomType,
    Floor,
    Room,
    Client,
    Stay,
    Employee,
    CleaningSchedule
)

@admin.register(RoomType)
class RoomTypeAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "capacity", "price_per_day")
    search_fields = ("name",)

@admin.register(Floor)
class FloorAdmin(admin.ModelAdmin):
    list_display = ("id", "number")
    ordering = ("number",)

@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ("id", "number", "floor", "room_type", "phone")
    list_filter = ("floor", "room_type")
    search_fields = ("number", "phone")

@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "last_name",
        "first_name",
        "passport_number",
        "city"
    )
    search_fields = (
        "last_name",
        "first_name",
        "passport_number",
        "city"
    )
    list_filter = ("city",)

@admin.register(Stay)
class StayAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "client",
        "room",
        "check_in",
        "check_out"
    )
    list_filter = ("check_in", "check_out", "room")
    search_fields = ("client__last_name", "room__number")

@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "last_name",
        "first_name",
        "hire_date",
        "dismissal_date"
    )
    search_fields = ("last_name", "first_name")

@admin.register(CleaningSchedule)
class CleaningScheduleAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "employee",
        "floor",
        "weekday",
        "valid_from",
        "valid_to"
    )
    list_filter = ("floor", "weekday")
    search_fields = ("employee__last_name",)