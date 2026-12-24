from django.contrib import admin
from .models import RoomType, Floor, Room, Client, Stay, Staff, CleaningSchedule

admin.site.register(RoomType)
admin.site.register(Floor)
admin.site.register(Room)
admin.site.register(Client)
admin.site.register(Stay)
admin.site.register(Staff)
admin.site.register(CleaningSchedule)