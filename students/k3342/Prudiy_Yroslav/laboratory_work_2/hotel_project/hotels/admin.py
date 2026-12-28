from django.contrib import admin, messages
from django.utils import timezone

from .models import (
    Amenity,
    Hotel,
    Reservation,
    Review,
    Room,
    RoomType,
)


@admin.register(Hotel)
class HotelAdmin(admin.ModelAdmin):
    list_display = ("name", "owner", "address")
    search_fields = ("name", "address", "owner__username")


@admin.register(Amenity)
class AmenityAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)


@admin.register(RoomType)
class RoomTypeAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "hotel",
        "price_per_night",
        "capacity",
    )
    list_filter = ("hotel", "capacity")
    filter_horizontal = ("amenities",)


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = (
        "number",
        "hotel",
        "room_type",
        "is_active",
    )
    list_filter = ("hotel", "room_type", "is_active")


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = (
        "guest",
        "room",
        "check_in_date",
        "check_out_date",
        "status",
        "total_price",
    )
    list_filter = ("status", "room__hotel")
    search_fields = (
        "guest__username",
        "guest__first_name",
        "guest__last_name",
        "room__number",
    )
    actions = ("check_in_guests", "check_out_guests")

    def check_in_guests(self, request, queryset):
        updated = queryset.filter(
            status__in=(
                Reservation.Status.PENDING,
                Reservation.Status.CONFIRMED,
            ),
        ).update(
            status=Reservation.Status.CHECKED_IN,
            actual_check_in_at=timezone.now(),
        )

        self.message_user(
            request,
            f"Заселено гостей: {updated}",
            messages.SUCCESS,
        )

    check_in_guests.short_description = "Заселить выбранных гостей"

    def check_out_guests(self, request, queryset):
        updated = queryset.filter(
            status=Reservation.Status.CHECKED_IN,
        ).update(
            status=Reservation.Status.COMPLETED,
            actual_check_out_at=timezone.now(),
        )

        self.message_user(
            request,
            f"Выселено гостей: {updated}",
            messages.SUCCESS,
        )

    check_out_guests.short_description = "Выселить выбранных гостей"


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = (
        "author",
        "room",
        "rating",
        "stay_start",
        "stay_end",
    )
    list_filter = ("rating", "room__hotel")