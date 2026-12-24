from django.contrib import admin
from .models import Flight, Reservation, FlightReview

@admin.register(Flight)
class FlightAdmin(admin.ModelAdmin):
    list_display = (
        'flight_number',
        'airline',
        'departure',
        'arrival',
        'flight_type',
        'gate',
    )

    list_filter = ('flight_type', 'airline')
    search_fields = ('flight_number', 'airline', 'gate')
    ordering = ('departure',)


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = (
        'booking_code',
        'user',
        'flight',
        'seat_number',
        'ticket_number',
        'created_at',
    )

    list_filter = ('flight', 'created_at')
    search_fields = (
        'booking_code',
        'ticket_number',
        'user__username',
        'flight__flight_number',
    )

    readonly_fields = ('booking_code', 'created_at')


@admin.register(FlightReview)
class FlightReviewAdmin(admin.ModelAdmin):
    list_display = (
        'user',
        'flight',
        'flight_date',
        'rating',
        'created_at',
    )

    list_filter = ('rating', 'flight')
    search_fields = ('user__username', 'flight__flight_number')
    readonly_fields = ('created_at',)