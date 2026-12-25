from django.db.models import Count, Prefetch, Q

from .models import ACTIVE_RESERVATIONS, SEAT_COUNT, Flight, FlightStatus, Reservation


def flights_with_occupancy():
    return Flight.objects.select_related("airline", "origin", "destination").annotate(
        occupied_seats=Count(
            "reservations",
            filter=Q(reservations__status__in=ACTIVE_RESERVATIONS),
        )
    )


def with_active_reservations(queryset):
    return queryset.prefetch_related(
        Prefetch(
            "reservations",
            queryset=Reservation.objects.filter(status__in=ACTIVE_RESERVATIONS)
            .select_related("passenger")
            .order_by("seat_number"),
            to_attr="active_reservations",
        )
    )


def flight_occupancy(flight):
    if flight.status == FlightStatus.CANCELLED:
        return None

    reservations = getattr(flight, "active_reservations", None)
    occupied = flight.occupied_seats if reservations is None else len(reservations)
    return {
        "occupied": occupied,
        "available": SEAT_COUNT - occupied,
        "percentage": round(100 * occupied / SEAT_COUNT, 2),
    }
