from django.contrib import admin, messages
from django.core.exceptions import ValidationError
from .services import transition_stay
from .models import Hotel, Room, Booking, Review


class RoomInline(admin.TabularInline):
    model = Room
    extra = 1


@admin.register(Hotel)
class HotelAdmin(admin.ModelAdmin):
    list_display = ('name', 'owner', 'address')
    search_fields = ('name', 'address')
    inlines = [RoomInline]


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ('hotel', 'room_type', 'price', 'capacity')
    list_filter = ('hotel', 'capacity')
    search_fields = ('room_type', 'hotel__name')


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('user', 'room', 'check_in', 'check_out', 'status', 'checked_in_at', 'checked_out_at')
    readonly_fields = ('status', 'checked_in_at', 'checked_out_at')
    actions = ['check_in_guests', 'check_out_guests']
    list_filter = ('status', 'check_in', 'check_out')
    search_fields = ('user__username', 'room__hotel__name')
    date_hierarchy = 'check_in'

    def _transition(self, request, queryset, action):
        for booking in queryset.order_by('pk'):
            try:
                transition_stay(booking.pk, action)
            except ValidationError as error:
                self.message_user(request, f'{booking}: {"; ".join(error.messages)}', messages.ERROR)
            else:
                self.message_user(request, f'{booking}: статус проживания изменён.', messages.SUCCESS)

    @admin.action(description='Заселить выбранных гостей', permissions=['change'])
    def check_in_guests(self, request, queryset):
        self._transition(request, queryset, 'check_in')

    @admin.action(description='Выселить выбранных гостей', permissions=['change'])
    def check_out_guests(self, request, queryset):
        self._transition(request, queryset, 'check_out')

    def has_delete_permission(self, request, obj=None):
        # Preserve evidence of actual stays for the guest report.
        if obj is None:
            return False
        return obj.status == Booking.Status.RESERVED and super().has_delete_permission(request, obj)


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('user', 'room', 'rating', 'stay_start', 'stay_end')
    list_filter = ('rating',)
    search_fields = ('user__username', 'comment')