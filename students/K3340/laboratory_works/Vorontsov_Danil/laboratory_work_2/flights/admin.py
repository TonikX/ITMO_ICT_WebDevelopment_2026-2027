from django.contrib import admin

from .models import Booking, Flight, Review


admin.site.register(Flight)


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("flight", "passenger", "seat", "ticket_number")
    list_filter = ("flight",)


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("flight", "author", "flight_date", "rating")
    readonly_fields = ("flight_date",)
