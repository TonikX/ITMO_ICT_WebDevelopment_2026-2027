from django.contrib import admin

from . import models

for m in (models.RoomType, models.Floor, models.Room, models.Guest,
          models.Stay, models.Employee, models.CleaningSchedule):
    admin.site.register(m)
