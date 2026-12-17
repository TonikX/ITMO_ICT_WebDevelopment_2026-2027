from django.contrib import admin
from django.utils import timezone

from .models import Hotel, Reservation, Review, Room


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ("room", "guest", "start", "end", "status")
    list_filter = ("status", "room__hotel")
    search_fields = ("guest__username", "room__number", "room__hotel__name")
    actions = ("check_in", "check_out")
    readonly_fields = ("status", "checked_in_at", "checked_out_at")

    @admin.action(description="Заселить выбранных гостей")
    def check_in(self, request, queryset):
        count = queryset.filter(status=Reservation.Status.BOOKED).update(
            status=Reservation.Status.CHECKED_IN, checked_in_at=timezone.now(),
        )
        self.message_user(request, f"Заселено гостей: {count}")

    @admin.action(description="Выселить выбранных гостей")
    def check_out(self, request, queryset):
        count = queryset.filter(status=Reservation.Status.CHECKED_IN).update(
            status=Reservation.Status.CHECKED_OUT, checked_out_at=timezone.now(),
        )
        self.message_user(request, f"Выселено гостей: {count}")

    def has_add_permission(self, request):
        return False

    def get_readonly_fields(self, request, obj=None):
        return (*self.readonly_fields, "room", "guest", "start", "end")


admin.site.register([Hotel, Room, Review])
