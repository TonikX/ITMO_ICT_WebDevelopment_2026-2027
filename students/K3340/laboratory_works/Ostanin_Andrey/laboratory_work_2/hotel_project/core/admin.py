from django.contrib import admin
from .models import Amenity, Hotel, Room, Booking, Review


@admin.register(Amenity)
class AmenityAdmin(admin.ModelAdmin):
    list_display = ['name']


@admin.register(Hotel)
class HotelAdmin(admin.ModelAdmin):
    list_display = ['name', 'owner', 'address']
    list_filter = ['owner']
    search_fields = ['name', 'address']


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ['hotel', 'room_type', 'cost_per_night', 'capacity']
    list_filter = ['room_type', 'hotel']


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ['user', 'room', 'check_in', 'check_out', 'status', 'created_at']
    list_filter = ['status', 'room__hotel']
    search_fields = ['user__username', 'room__hotel__name']

    @admin.action(description='Заселить выбранных гостей')
    def check_in_guests(modeladmin, request, queryset):
        queryset.update(status='checked_in')

    @admin.action(description='Выселить выбранных гостей')
    def check_out_guests(modeladmin, request, queryset):
        queryset.update(status='checked_out')

    actions = [check_in_guests, check_out_guests]


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['user', 'room', 'rating', 'stay_check_in', 'stay_check_out']
    list_filter = ['rating', 'room__hotel']