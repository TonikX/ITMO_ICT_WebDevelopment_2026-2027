from django.contrib import admin

from .models import CleaningShift, Employee, Floor, Guest, Room, Stay

admin.site.register([CleaningShift, Employee, Floor, Guest, Room])


@admin.register(Stay)
class StayAdmin(admin.ModelAdmin):
    list_display = ("guest", "room", "check_in", "check_out", "daily_rate")
    list_filter = ("check_in", "check_out", "room")
    readonly_fields = list_display

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
