from django.contrib import admin

from .forms import ReservationAdminForm
from .models import Flight, Reservation, Review


@admin.register(Flight)
class FlightAdmin(admin.ModelAdmin):
    list_display = ("number", "airline", "origin", "destination", "departure_at", "arrival_at", "direction", "gate")
    list_filter = ("direction", "airline")
    search_fields = ("number", "airline", "origin", "destination")


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    form = ReservationAdminForm
    list_display = ("flight", "passenger", "seat", "ticket_number", "checked_in")
    list_filter = ("checked_in", "flight")
    search_fields = ("flight__number", "passenger__username", "passenger__last_name", "ticket_number")
    list_select_related = ("flight", "passenger")


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("flight", "author", "flight_date", "rating", "created_at")
    list_filter = ("rating", "flight")
    list_select_related = ("flight", "author")
