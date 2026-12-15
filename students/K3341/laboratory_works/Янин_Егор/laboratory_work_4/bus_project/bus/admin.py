from django.contrib import admin
from .models import User, Driver, DriverClass, SalaryRate, Bus, BusType, Route, BusLineStatus

# Register your models here.
admin.site.register(User)
admin.site.register(Driver)
admin.site.register(DriverClass)
admin.site.register(SalaryRate)
admin.site.register(Bus)
admin.site.register(BusType)
admin.site.register(Route)
admin.site.register(BusLineStatus)