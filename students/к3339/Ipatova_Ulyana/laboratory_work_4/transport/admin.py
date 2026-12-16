from django.contrib import admin
from .models import (
    BusType,
    Bus,
    Route,
    PassportDriver,
    DriverClass,
    Driver,
    SalaryTariff,
    DriverAssignment,
    WorkShift
)

admin.site.register(BusType)
admin.site.register(Bus)
admin.site.register(Route)
admin.site.register(PassportDriver)
admin.site.register(DriverClass)
admin.site.register(Driver)
admin.site.register(SalaryTariff)
admin.site.register(DriverAssignment)
admin.site.register(WorkShift)

