from django.contrib import admin
from .models import Floor, RoomType, Room, Client, Stay, Employee, CleaningSchedule


# Админка только для чтения: изменения выполняются API с проверками истории.
class ReadOnlyHotelAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


for model in [Floor, RoomType, Room, Client, Stay, Employee, CleaningSchedule]:
    admin.site.register(model, ReadOnlyHotelAdmin)
