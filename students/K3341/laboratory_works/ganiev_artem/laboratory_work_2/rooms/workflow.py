from django.db import IntegrityError, connection, transaction

from .models import Booking


SLOT_CONFLICT = "Это время уже занято. Выберите другой час или аудиторию."


def save_request(booking):
    """Save a user's request, resolving a concurrent attempt at the same slot in the DB."""
    booking.status = Booking.Status.PENDING
    try:
        with transaction.atomic():
            booking.save()
    except IntegrityError as error:
        if connection.vendor == "postgresql":
            constraint = getattr(getattr(error.__cause__, "diag", None), "constraint_name", None)
            if constraint == "booking_one_active_per_slot":
                return False
            raise
        occupied = Booking.objects.filter(
            room=booking.room, day=booking.day, slot=booking.slot,
            status__in=[Booking.Status.PENDING, Booking.Status.APPROVED],
        ).exclude(pk=booking.pk).exists()
        if occupied:
            return False
        raise
    return True
