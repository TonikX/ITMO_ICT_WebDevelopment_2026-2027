from django.contrib import admin
from .models import Hotel, Room, Amenity, Booking, Review
from project_first_app.search import UnicodeSearchAdminMixin


@admin.register(Hotel)
class HotelAdmin(UnicodeSearchAdminMixin, admin.ModelAdmin):
    list_display = ["name", "city", "owner_name", "address"]
    search_fields = ["name", "city", "owner_name"]
    list_filter = ["city"]


@admin.register(Room)
class RoomAdmin(UnicodeSearchAdminMixin, admin.ModelAdmin):
    list_display = ["number", "hotel", "room_type", "price", "capacity"]
    list_filter = ["hotel", "room_type", "amenities"]
    search_fields = ["number", "hotel__name"]
    filter_horizontal = ["amenities"]
    list_select_related = ["hotel"]


@admin.register(Booking)
class BookingAdmin(UnicodeSearchAdminMixin, admin.ModelAdmin):
    list_display = ["id", "user", "room", "check_in", "check_out", "status"]
    list_filter = ["status", "room__hotel", "check_in"]
    search_fields = ["user__username", "user__first_name", "user__last_name", "room__hotel__name"]
    readonly_fields = ["price_per_night", "checked_in_at", "checked_out_at", "created_at"]
    list_select_related = ["user", "room__hotel"]

    def has_delete_permission(self, request, obj=None):
        # Историю фактического проживания сохраняем для отчёта.
        return False


@admin.register(Review)
class ReviewAdmin(UnicodeSearchAdminMixin, admin.ModelAdmin):
    list_display = ["room", "user", "rating", "stay_start", "stay_end"]
    list_filter = ["rating", "room__hotel"]
    search_fields = ["text", "user__username"]
    list_select_related = ["room__hotel", "user"]


admin.site.register(Amenity)
admin.site.site_header = "ЛР2 · Управление отелями и практиками"
admin.site.site_title = "Прель Александр · К3441"
admin.site.index_title = "Управление учебными данными"
