from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from .models import Booking, Room

def unavailable_bookings(arrival, departure):
    """Reserved intervals and rooms occupied beyond their planned departure."""
    return Booking.objects.filter(
        status__in=[Booking.Status.RESERVED, Booking.Status.IN],
    ).filter(
        Q(arrival__lt=departure, departure__gt=arrival)
        | Q(status=Booking.Status.IN, departure__lte=timezone.localdate())
    )


def conflicts(room, arrival, departure, exclude=None):
    qs = unavailable_bookings(arrival, departure).filter(room=room)
    return qs.exclude(pk=exclude) if exclude else qs

@transaction.atomic
def reserve(user, room, data, booking_id=None):
    # Lock the room even if no overlapping reservations exist yet.
    room = Room.objects.select_for_update().get(pk=room.pk)
    b = Booking.objects.select_for_update().get(pk=booking_id, user=user, room=room) if booking_id else Booking(user=user, room=room, nightly_price=room.price)
    if not b.editable: raise ValidationError('Изменять можно только активное резервирование.')
    a,d,g = data['arrival'],data['departure'],data['guests']
    if (not room.active and not booking_id) or a < timezone.localdate() or d <= a or not 1 <= g <= room.capacity:
        raise ValidationError('Проверьте даты, доступность и вместимость номера.')
    if conflicts(room,a,d,b.pk).exists(): raise ValidationError('Номер уже забронирован на эти даты.')
    b.arrival,b.departure,b.guests = a,d,g
    b.full_clean(); b.save(); return b

@transaction.atomic
def delete_reservation(user, booking_id):
    b = Booking.objects.select_for_update().get(pk=booking_id,user=user)
    if not b.editable: raise ValidationError('Проживание нельзя удалить.')
    b.delete()

@transaction.atomic
def transition(booking_id, target):
    room_id = Booking.objects.values_list('room_id',flat=True).get(pk=booking_id)
    room = Room.objects.select_for_update().get(pk=room_id)
    b = Booking.objects.select_for_update().get(pk=booking_id)
    now = timezone.now()
    if target == Booking.Status.IN and b.status == Booking.Status.RESERVED:
        if not b.arrival <= timezone.localdate() < b.departure: raise ValidationError('Заселение возможно в пределах дат бронирования.')
        if Booking.objects.filter(room=room,status=Booking.Status.IN).exclude(pk=b.pk).exists(): raise ValidationError('В номере еще есть постоялец.')
        b.status,b.checked_in = target,now
    elif target == Booking.Status.OUT and b.status == Booking.Status.IN:
        b.status,b.checked_out = target,now
    else: raise ValidationError('Недопустимый переход статуса.')
    b.full_clean(); b.save(); return b
