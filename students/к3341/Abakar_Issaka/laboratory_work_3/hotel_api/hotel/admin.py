from django.contrib import admin

from .models import (CleaningSchedule, Client, Employee, Floor, Room,
                     RoomType, Stay)

# Регистрируем все модели, чтобы управлять ими в админ-панели
admin.site.register(RoomType)
admin.site.register(Floor)
admin.site.register(Room)
admin.site.register(Client)
admin.site.register(Stay)
admin.site.register(Employee)
admin.site.register(CleaningSchedule)