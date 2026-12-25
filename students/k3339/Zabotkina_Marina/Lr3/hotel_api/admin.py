from django.contrib import admin
from .models import (
    City,
    CleaningSchedule,
    Client,
    Country,
    DocumentType,
    Employee,
    Employment,
    HotelFloor,
    Room,
    RoomType,
    Stay,
)

admin.site.register(Country)
admin.site.register(DocumentType)
admin.site.register(City)
admin.site.register(RoomType)
admin.site.register(HotelFloor)
admin.site.register(Room)
admin.site.register(Client)
admin.site.register(Stay)
admin.site.register(Employee)
admin.site.register(Employment)
admin.site.register(CleaningSchedule)