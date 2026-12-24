from django.contrib import admin
from .models import *

# Register your models here.
admin.site.register(Guest)
admin.site.register(Employee)
admin.site.register(Room)
admin.site.register(RoomType)
admin.site.register(Floor)
admin.site.register(Stay)
admin.site.register(Charge)
admin.site.register(CleaningLog)
admin.site.register(CleaningSchedule)