from calendar import monthrange
from datetime import datetime, time

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from .models import Booking, Room


def report_period(now=None):
    now = now or timezone.now()
    today = timezone.localtime(now).date()
    year, month = (today.year - 1, 12) if today.month == 1 else (today.year, today.month - 1)
    start = today.replace(year=year, month=month, day=min(today.day, monthrange(year, month)[1]))
    return timezone.make_aware(datetime.combine(start, time.min)), now


@transaction.atomic
def transition_stay(booking_id, action):
    # All room mutations lock the room first, then the booking.
    room_id = Booking.objects.values_list('room_id', flat=True).get(pk=booking_id)
    Room.objects.select_for_update().get(pk=room_id)
    booking = Booking.objects.select_for_update().get(pk=booking_id)
    now = timezone.now()
    if action == 'check_in':
        if booking.status != Booking.Status.RESERVED:
            raise ValidationError('Заселить можно только забронированного гостя.')
        today = timezone.localdate(now)
        if not booking.check_in <= today < booking.check_out:
            raise ValidationError('Заселение доступно только в период бронирования. Сначала измените даты.')
        if Booking.objects.filter(room_id=room_id, status=Booking.Status.CHECKED_IN).exclude(pk=booking.pk).exists():
            raise ValidationError('В номере ещё проживает другой гость. Сначала оформите выселение.')
        booking.status = Booking.Status.CHECKED_IN
        booking.checked_in_at = now
    elif action == 'check_out':
        if booking.status != Booking.Status.CHECKED_IN:
            raise ValidationError('Выселить можно только проживающего гостя.')
        if now < booking.checked_in_at:
            raise ValidationError('Выселение не может быть раньше заселения.')
        booking.status = Booking.Status.CHECKED_OUT
        booking.checked_out_at = now
    else:
        raise ValidationError('Неизвестное действие.')
    booking.save(update_fields=['status', 'checked_in_at', 'checked_out_at'])
    return booking
