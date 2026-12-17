from django.contrib import admin

from .models import Bus, BusType, Driver, DriverClass, PayRate, Route, ServiceAbsence, WorkSchedule

admin.site.site_header = "Диспетчерская автопарка"
admin.site.site_title = "Автопарк"
admin.site.site_url = None


@admin.register(DriverClass)
class DriverClassAdmin(admin.ModelAdmin):
    def get_readonly_fields(self, request, obj=None):
        return ("class_number",) if obj else ()


@admin.register(Driver)
class DriverAdmin(admin.ModelAdmin):
    list_display = ("employee_number", "last_name", "first_name", "driver_class", "bus", "route")
    search_fields = ("last_name", "first_name")


@admin.register(WorkSchedule)
class WorkScheduleAdmin(admin.ModelAdmin):
    list_display = ("date", "shift_number", "route", "planned_driver", "planned_bus", "result", "actual_driver", "actual_bus")
    list_filter = ("date", "result", "route")


admin.site.register([BusType, Bus, PayRate, Route, ServiceAbsence])
