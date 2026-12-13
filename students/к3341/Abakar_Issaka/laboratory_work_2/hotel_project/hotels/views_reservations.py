from datetime import timedelta

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone

from .forms import ReservationForm
from .models import Reservation, Hotel

PER_PAGE = 5


@login_required
def my_reservations(request):
    """Мои бронирования: фильтр по статусу + пагинация."""
    qs = Reservation.objects.filter(user=request.user).select_related('room__hotel', 'room__room_type')
    status = request.GET.get('status', '')
    if status in Reservation.Status.values:
        qs = qs.filter(status=status)
    page_obj = Paginator(qs.order_by('-check_in'), PER_PAGE).get_page(request.GET.get('page'))
    return render(request, 'hotels/my_reservations.html', {
        'page_obj': page_obj, 'statuses': Reservation.Status.choices, 'status': status,
    })


@login_required
def reservation_edit(request, pk):
    res = get_object_or_404(Reservation.objects.select_related('room__hotel'),
                            pk=pk, user=request.user)
    if res.status != Reservation.Status.BOOKED:
        messages.error(request, 'Изменить можно только бронирование со статусом «Забронирован».')
        return redirect('my_reservations')
    form = ReservationForm(request.POST or None, instance=res, room=res.room, user=request.user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Бронирование изменено.')
        return redirect('my_reservations')
    return render(request, 'hotels/reservation_form.html', {'form': form, 'reservation': res})


@login_required
def reservation_delete(request, pk):
    res = get_object_or_404(Reservation.objects.select_related('room__hotel'),
                            pk=pk, user=request.user)
    if res.status != Reservation.Status.BOOKED:
        messages.error(request, 'Удалить можно только бронирование со статусом «Забронирован».')
        return redirect('my_reservations')
    if request.method == 'POST':
        res.delete()
        messages.success(request, 'Бронирование удалено.')
        return redirect('my_reservations')
    return render(request, 'hotels/reservation_confirm_delete.html', {'reservation': res})


@login_required
def guests_table(request):
    """Постояльцы отелей за последний месяц (30 дней)."""
    now = timezone.now()
    month_ago = now - timedelta(days=30)
    qs = Reservation.objects.filter(
        status__in=[Reservation.Status.CHECKED_IN, Reservation.Status.CHECKED_OUT],
        checked_in_at__isnull=False, checked_in_at__lte=now,
    ).filter(
        Q(checked_out_at__isnull=True) | Q(checked_out_at__gte=month_ago)
    ).select_related('user', 'room__hotel')

    hotel_id = request.GET.get('hotel', '')
    if hotel_id.isdigit():
        qs = qs.filter(room__hotel_id=int(hotel_id))
    q = request.GET.get('q', '').strip()
    if q:
        qs = qs.filter(Q(user__first_name__icontains=q) | Q(user__last_name__icontains=q)
                       | Q(user__username__icontains=q))

    page_obj = Paginator(qs.order_by('-checked_in_at'), 10).get_page(request.GET.get('page'))
    return render(request, 'hotels/guests.html', {
        'page_obj': page_obj, 'hotels': Hotel.objects.order_by('name'), 'month_ago': month_ago,
    })


@login_required
def staff_reservations(request):
    """Все бронирования — только для сотрудников (is_staff)."""
    if not request.user.is_staff:
        raise PermissionDenied
    qs = Reservation.objects.select_related('user', 'room__hotel')
    status = request.GET.get('status', '')
    if status in Reservation.Status.values:
        qs = qs.filter(status=status)
    hotel_id = request.GET.get('hotel', '')
    if hotel_id.isdigit():
        qs = qs.filter(room__hotel_id=int(hotel_id))
    q = request.GET.get('q', '').strip()
    if q:
        qs = qs.filter(Q(user__first_name__icontains=q) | Q(user__last_name__icontains=q)
                       | Q(user__username__icontains=q))
    page_obj = Paginator(qs.order_by('-check_in'), 10).get_page(request.GET.get('page'))
    return render(request, 'hotels/staff_reservations.html', {
        'page_obj': page_obj, 'hotels': Hotel.objects.order_by('name'),
        'statuses': Reservation.Status.choices,
    })