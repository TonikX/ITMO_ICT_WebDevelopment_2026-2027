from django.contrib import admin

from .models import CleaningLog, CleaningSchedule, Client, Employee, Room, Stay

admin.site.register(Room)
admin.site.register(Client)
admin.site.register(Stay)
admin.site.register(Employee)
admin.site.register(CleaningSchedule)
admin.site.register(CleaningLog)
